"""OTLP/HTTP receiver: ``/v1/metrics``, ``/v1/logs`` and ``/v1/traces``, protobuf or JSON.

Any OpenTelemetry SDK or Collector can send here with ``Authorization: Bearer <ingest key>``.
``service.name`` picks the service (registered under Unassigned if new); ``host.name`` joins
each point's own attributes as its series label; the rest of the resource is host inventory.
"""

import base64
import json
import math
import uuid
import zlib
from collections.abc import Iterable, Iterator
from datetime import UTC, datetime, timedelta
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from google.protobuf import json_format
from google.protobuf.message import DecodeError, Message
from opentelemetry.proto.collector.logs.v1.logs_service_pb2 import (
    ExportLogsServiceRequest,
    ExportLogsServiceResponse,
)
from opentelemetry.proto.collector.metrics.v1.metrics_service_pb2 import (
    ExportMetricsServiceRequest,
    ExportMetricsServiceResponse,
)
from opentelemetry.proto.collector.trace.v1.trace_service_pb2 import (
    ExportTraceServiceRequest,
    ExportTraceServiceResponse,
)
from opentelemetry.proto.common.v1.common_pb2 import AnyValue, KeyValue
from opentelemetry.proto.metrics.v1.metrics_pb2 import Metric
from opentelemetry.proto.resource.v1.resource_pb2 import Resource
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

from infrawatch_api.telemetry import (
    bounded,
    require_ingest_key,
    series_attrs,
    service_id,
    store_logs,
    store_samples,
    touch_host,
)

router = APIRouter(tags=["otlp"], dependencies=[Depends(require_ingest_key)])

MAX_BODY = 10 * 1024 * 1024  # after decompression, so a small gzip bomb is refused too
PROTOBUF = "application/x-protobuf"
EPOCH = datetime(1970, 1, 1, tzinfo=UTC)
LOG_IDS = uuid.UUID("6b1f3c1e-2f0a-4d7e-9a43-1d0f6c9e8b21")  # namespace for resend-safe log ids
HEX_IDS = {"traceId", "spanId", "parentSpanId"}  # hex in OTLP JSON, base64 in proto3 JSON
SPAN_KINDS = ("unspecified", "internal", "server", "client", "producer", "consumer")
SPAN_STATUS = ("unset", "ok", "error")
MAX_NAME = 200
MAX_MESSAGE = 2000
MAX_EVENTS = 32


async def _body(request: Request) -> bytes:
    raw = bytearray()
    async for chunk in request.stream():
        raw += chunk
        if len(raw) > MAX_BODY:
            raise HTTPException(status.HTTP_413_CONTENT_TOO_LARGE, "Body over 10 MB")
    if request.headers.get("content-encoding", "").lower() == "gzip":
        try:
            inflater = zlib.decompressobj(16 + zlib.MAX_WBITS)
            data = inflater.decompress(bytes(raw), MAX_BODY + 1)
        except zlib.error as error:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "Bad gzip body") from error
        if len(data) > MAX_BODY or inflater.unconsumed_tail:
            raise HTTPException(status.HTTP_413_CONTENT_TOO_LARGE, "Body over 10 MB")
        return data
    return bytes(raw)


def _hex_to_base64(node: Any) -> Any:
    if isinstance(node, dict):
        return {
            k: base64.b64encode(bytes.fromhex(v)).decode()
            if k in HEX_IDS and isinstance(v, str)
            else _hex_to_base64(v)
            for k, v in node.items()
        }
    if isinstance(node, list):
        return [_hex_to_base64(v) for v in node]
    return node


async def _decode[M: Message](request: Request, message: M) -> tuple[M, bool]:
    """The request parsed into ``message``, and whether it came as JSON."""
    kind = request.headers.get("content-type", "").split(";")[0].strip().lower()
    if kind not in (PROTOBUF, "application/json"):
        raise HTTPException(
            status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, f"Send {PROTOBUF} or application/json"
        )
    body = await _body(request)
    try:
        if kind == PROTOBUF:
            message.ParseFromString(body)
        else:
            json_format.ParseDict(
                _hex_to_base64(json.loads(body)), message, ignore_unknown_fields=True
            )
    except (DecodeError, json_format.ParseError, ValueError) as error:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Not valid OTLP: {error}") from error
    return message, kind != PROTOBUF


def _reply(response: Message, as_json: bool) -> Response:
    if as_json:
        return Response(json_format.MessageToJson(response), media_type="application/json")
    return Response(response.SerializeToString(), media_type=PROTOBUF)


def _native(value: AnyValue) -> Any:
    kind = value.WhichOneof("value")
    if kind == "array_value":
        return [_native(v) for v in value.array_value.values]
    if kind == "kvlist_value":
        return {kv.key: _native(kv.value) for kv in value.kvlist_value.values}
    if kind == "bytes_value":
        return base64.b64encode(value.bytes_value).decode()
    return getattr(value, kind) if kind else None


def _attrs(pairs: Iterable[KeyValue]) -> dict[str, Any]:
    return bounded({kv.key: _native(kv.value) for kv in pairs})


def _time(nanos: int) -> datetime:
    return EPOCH + timedelta(microseconds=nanos // 1000)


async def _resource(conn: AsyncConnection, resource: Resource) -> tuple[object, dict[str, Any]]:
    """The resource's service id (registered if new) and its attributes; the host is touched."""
    attrs = _attrs(resource.attributes)
    name = str(attrs.get("service.name") or "unknown_service")[:100]
    await touch_host(conn, attrs)
    return await service_id(conn, name, register=True), attrs


def bucket_quantile(bounds: list[float], counts: list[int], q: float) -> float | None:
    """Estimate a quantile from explicit histogram buckets by linear interpolation in its bucket.

    shortcut: assumes values in the first bucket start at 0 and reports the highest bound for the
    overflow bucket, as Prometheus' histogram_quantile does; good enough for a p95 line.
    """
    total = sum(counts)
    if total == 0 or len(counts) != len(bounds) + 1:
        return None
    rank, seen = q * total, 0
    for i, count in enumerate(counts):
        if count and seen + count >= rank:
            if i == len(bounds):
                return bounds[-1] if bounds else None
            upper = bounds[i]
            lower = bounds[i - 1] if i else min(0.0, upper)
            return lower + (upper - lower) * (rank - seen) / count
        seen += count
    return None


def metric_points(metric: Metric) -> Iterator[tuple[str, int, float, Any]]:
    """(name, time in ns, value, attributes) for each stored point of an OTLP metric.

    Gauges and sums keep their value (a cumulative sum is turned into a rate at query time);
    histograms and summaries become ``_count``, ``_sum`` and, where the buckets allow, ``_p95``.
    """
    kind = metric.WhichOneof("data")
    if kind in ("gauge", "sum"):
        for dp in getattr(metric, kind).data_points:
            value = dp.as_double if dp.WhichOneof("value") == "as_double" else dp.as_int
            yield metric.name, dp.time_unix_nano, float(value), dp.attributes
    elif kind in ("histogram", "exponential_histogram", "summary"):
        for dp in getattr(metric, kind).data_points:
            yield f"{metric.name}_count", dp.time_unix_nano, float(dp.count), dp.attributes
            if kind == "summary" or dp.HasField("sum"):
                yield f"{metric.name}_sum", dp.time_unix_nano, dp.sum, dp.attributes
            p95 = None
            if kind == "histogram":
                p95 = bucket_quantile(list(dp.explicit_bounds), list(dp.bucket_counts), 0.95)
            elif kind == "summary":
                p95 = next((v.value for v in dp.quantile_values if v.quantile == 0.95), None)
            if p95 is not None:
                yield f"{metric.name}_p95", dp.time_unix_nano, p95, dp.attributes


def log_level(number: int, text_: str) -> str:
    """OTel severity number (1-24), or the text when the number is unset, as a stored level."""
    if number:
        return (
            "debug"
            if number <= 8
            else "info"
            if number <= 12
            else ("warning" if number <= 16 else "error")
        )
    word = text_.lower()
    if word.startswith(("warn",)):
        return "warning"
    if word.startswith(("err", "fatal", "crit", "alert", "emerg")):
        return "error"
    return "debug" if word.startswith(("debug", "trace")) else "info"


@router.post("/v1/metrics")
async def otlp_metrics(request: Request) -> Response:
    body, as_json = await _decode(request, ExportMetricsServiceRequest())
    async with request.app.state.engine.begin() as conn:
        for rm in body.resource_metrics:
            sid, resource = await _resource(conn, rm.resource)
            rows = [
                {
                    "time": _time(nanos),
                    "service_id": sid,
                    "metric": name,
                    "value": value,
                    "attrs": series_attrs(resource, _attrs(attrs)),
                }
                for sm in rm.scope_metrics
                for metric in sm.metrics
                for name, nanos, value, attrs in metric_points(metric)
                if nanos and 0 < len(name) <= 100 and math.isfinite(value)
            ]
            await store_samples(conn, rows)
    return _reply(ExportMetricsServiceResponse(), as_json)


@router.post("/v1/logs")
async def otlp_logs(request: Request) -> Response:
    body, as_json = await _decode(request, ExportLogsServiceRequest())
    async with request.app.state.engine.begin() as conn:
        for rl in body.resource_logs:
            sid, resource = await _resource(conn, rl.resource)
            rows = []
            for sl in rl.scope_logs:
                for record in sl.log_records:
                    nanos = record.time_unix_nano or record.observed_time_unix_nano
                    message = _native(record.body)
                    if not nanos or message in (None, ""):
                        continue
                    if not isinstance(message, str):
                        message = json.dumps(message)
                    trace = record.trace_id.hex() or None
                    span = record.span_id.hex() or None
                    rows.append(
                        {
                            # Derived from the content, so a resent batch stores nothing twice.
                            "id": uuid.uuid5(LOG_IDS, f"{sid}|{nanos}|{trace}|{span}|{message}"),
                            "time": _time(nanos),
                            "service_id": sid,
                            "level": log_level(record.severity_number, record.severity_text),
                            "message": message[:MAX_MESSAGE],
                            "correlation_id": trace,
                            "attrs": series_attrs(resource, _attrs(record.attributes)),
                            "trace_id": trace,
                            "span_id": span,
                        }
                    )
            await store_logs(conn, rows)
    return _reply(ExportLogsServiceResponse(), as_json)


@router.post("/v1/traces")
async def otlp_traces(request: Request) -> Response:
    body, as_json = await _decode(request, ExportTraceServiceRequest())
    async with request.app.state.engine.begin() as conn:
        for rs in body.resource_spans:
            sid, resource = await _resource(conn, rs.resource)
            rows = [
                {
                    "trace_id": span.trace_id.hex(),
                    "span_id": span.span_id.hex(),
                    "parent_span_id": span.parent_span_id.hex() or None,
                    "service_id": sid,
                    "name": span.name[:MAX_NAME] or "(unnamed)",
                    "kind": SPAN_KINDS[span.kind] if span.kind < len(SPAN_KINDS) else "unspecified",
                    "start_time": _time(span.start_time_unix_nano),
                    "duration_ns": max(span.end_time_unix_nano - span.start_time_unix_nano, 0),
                    "status": SPAN_STATUS[span.status.code] if span.status.code < 3 else "unset",
                    "status_message": span.status.message[:MAX_MESSAGE] or None,
                    "attrs": series_attrs(resource, _attrs(span.attributes)),
                    "events": json.dumps(
                        [
                            {
                                "name": event.name[:MAX_NAME],
                                "time": _time(event.time_unix_nano).isoformat(),
                                "attrs": _attrs(event.attributes),
                            }
                            for event in span.events[:MAX_EVENTS]
                        ]
                    ),
                }
                for ss in rs.scope_spans
                for span in ss.spans
                if len(span.trace_id) == 16 and len(span.span_id) == 8 and span.start_time_unix_nano
            ]
            if rows:
                await conn.execute(
                    text(
                        "INSERT INTO spans (trace_id, span_id, parent_span_id, service_id, name, "
                        "kind, start_time, duration_ns, status, status_message, attrs, events) "
                        "VALUES (:trace_id, :span_id, :parent_span_id, :service_id, :name, :kind, "
                        ":start_time, :duration_ns, :status, :status_message, "
                        "CAST(:attrs AS jsonb), CAST(:events AS jsonb)) ON CONFLICT DO NOTHING"
                    ),
                    rows,
                )
    return _reply(ExportTraceServiceResponse(), as_json)
