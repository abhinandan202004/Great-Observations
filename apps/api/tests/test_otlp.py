import gzip
import json

import pytest
from fastapi.testclient import TestClient
from google.protobuf import json_format
from opentelemetry.proto.collector.trace.v1.trace_service_pb2 import ExportTraceServiceRequest
from opentelemetry.proto.metrics.v1.metrics_pb2 import Metric

from infrawatch_api.main import create_app
from infrawatch_api.otlp import MAX_BODY, _hex_to_base64, bucket_quantile, log_level, metric_points
from infrawatch_api.telemetry import MAX_ATTRS, bounded, series_attrs

KEY = {"Authorization": "Bearer otel-key"}


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("INGEST_API_KEYS", "otel-key")
    return TestClient(create_app())


@pytest.mark.parametrize("path", ["/v1/metrics", "/v1/logs", "/v1/traces"])
def test_otlp_routes_need_the_ingest_key(client: TestClient, path: str) -> None:
    assert client.post(path, json={}).status_code == 401


def test_otlp_refuses_other_media_types_and_garbage(client: TestClient) -> None:
    text = {**KEY, "Content-Type": "text/plain"}
    garbage = {**KEY, "Content-Type": "application/x-protobuf"}

    assert client.post("/v1/metrics", content=b"x", headers=text).status_code == 415
    assert client.post("/v1/metrics", content=b"\xff\xff", headers=garbage).status_code == 400
    assert (
        client.post(
            "/v1/traces", content=b"{nope", headers={**KEY, **{"Content-Type": "application/json"}}
        ).status_code
        == 400
    )


def test_otlp_refuses_a_body_that_inflates_past_the_limit(client: TestClient) -> None:
    bomb = gzip.compress(b"\0" * (MAX_BODY + 1))
    headers = {**KEY, "Content-Type": "application/x-protobuf", "Content-Encoding": "gzip"}

    assert client.post("/v1/logs", content=bomb, headers=headers).status_code == 413


def test_json_trace_ids_are_read_as_hex_as_the_otlp_spec_says() -> None:
    body = {
        "resourceSpans": [
            {
                "scopeSpans": [
                    {
                        "spans": [
                            {
                                "traceId": "5b8efff798038103d269b633813fc60c",
                                "spanId": "eee19b7ec3c1b174",
                                "name": "checkout",
                                "kind": 2,
                            }
                        ]
                    }
                ]
            }
        ]
    }
    message = json_format.ParseDict(_hex_to_base64(body), ExportTraceServiceRequest())
    span = message.resource_spans[0].scope_spans[0].spans[0]

    assert span.trace_id.hex() == "5b8efff798038103d269b633813fc60c"
    assert span.span_id.hex() == "eee19b7ec3c1b174"


def test_histograms_become_count_sum_and_an_interpolated_p95() -> None:
    metric = json_format.ParseDict(
        {
            "name": "http.server.duration",
            "histogram": {
                "dataPoints": [
                    {
                        "timeUnixNano": "1700000000000000000",
                        "count": "100",
                        "sum": 4200,
                        "explicitBounds": [10, 50, 100],
                        "bucketCounts": ["50", "40", "10", "0"],
                    }
                ]
            },
        },
        Metric(),
    )
    points = {name: value for name, _, value, _ in metric_points(metric)}

    assert points["http.server.duration_count"] == 100
    assert points["http.server.duration_sum"] == 4200
    # rank 95 falls in the 50-100 bucket, 5 of its 10 values in: halfway.
    assert points["http.server.duration_p95"] == pytest.approx(75)


def test_bucket_quantile_edges() -> None:
    assert bucket_quantile([], [], 0.95) is None
    assert bucket_quantile([10.0], [0, 0], 0.95) is None
    assert bucket_quantile([10.0], [0, 5], 0.95) == 10.0  # all in the overflow bucket
    assert bucket_quantile([10.0, 20.0], [10, 0, 0], 0.5) == pytest.approx(5.0)


def test_gauge_and_sum_points_keep_their_value() -> None:
    gauge = json_format.ParseDict(
        {"name": "cpu", "gauge": {"dataPoints": [{"timeUnixNano": "1", "asInt": "7"}]}}, Metric()
    )
    assert [(n, v) for n, _, v, _ in metric_points(gauge)] == [("cpu", 7.0)]


@pytest.mark.parametrize(
    ("number", "word", "level"),
    [
        (5, "", "debug"),
        (9, "", "info"),
        (13, "", "warning"),
        (21, "", "error"),
        (0, "WARN", "warning"),
        (0, "Fatal", "error"),
        (0, "trace", "debug"),
        (0, "", "info"),
    ],
)
def test_log_level_from_severity(number: int, word: str, level: str) -> None:
    assert log_level(number, word) == level


def test_attributes_are_bounded_before_storage() -> None:
    many = {f"k{i:02}": i for i in range(MAX_ATTRS + 5)}
    kept = bounded({**many, "long": "x" * 900, "nested": [1, 2], "nan": float("nan"), "": "e"})

    assert len(kept) == MAX_ATTRS
    assert "nan" not in kept and "" not in kept
    assert len(bounded({"long": "x" * 900})["long"]) == 500
    assert bounded({"nested": [1, 2]}) == {"nested": "[1, 2]"}


def test_a_series_is_labelled_with_its_host_but_not_the_rest_of_the_resource() -> None:
    resource = {"host.name": "web-1", "os.type": "linux", "service.name": "checkout"}

    assert json.loads(series_attrs(resource, {"device": "sda"})) == {
        "device": "sda",
        "host.name": "web-1",
    }
    assert json.loads(series_attrs({}, {})) == {}
