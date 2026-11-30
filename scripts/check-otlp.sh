#!/usr/bin/env bash
# O1 against the running stack: OpenTelemetry senders can write metrics, logs and traces over
# OTLP/HTTP (JSON here; protobuf is unit-tested), an unknown service is registered under
# Unassigned, host.name labels the series and records the host, a resend stores nothing twice,
# a host's series fire their own alert drafts, and the minute rollup serves the samples.
set -euo pipefail

api=http://localhost:8000
key=$(docker compose exec -T agent printenv INGEST_API_KEY)
run=$(date +%s)
service="otel-check-${run}"
sql() { docker compose exec -T db psql -U postgres -d infrawatch -tAc "$1"; }
fail() { echo "::error::$1"; exit 1; }
nanos() { echo "$(( $(date +%s) - ${1:-0} ))000000000"; }
post() { # <path> <json>; prints the HTTP status
  curl -s -o /dev/null -w '%{http_code}' -X POST "${api}$1" -H "Authorization: Bearer ${key}" \
    -H 'Content-Type: application/json' -d "$2"
}
resource() { # <host>
  echo "{\"attributes\":[{\"key\":\"service.name\",\"value\":{\"stringValue\":\"${service}\"}},
    {\"key\":\"host.name\",\"value\":{\"stringValue\":\"$1\"}},
    {\"key\":\"os.type\",\"value\":{\"stringValue\":\"linux\"}}]}"
}
gauge() { # <host> <value> <seconds ago>
  echo "{\"resourceMetrics\":[{\"resource\":$(resource "$1"),\"scopeMetrics\":[{\"metrics\":[
    {\"name\":\"queue_depth\",\"gauge\":{\"dataPoints\":[{\"timeUnixNano\":\"$(nanos "$3")\",\"asDouble\":$2}]}}]}]}]}"
}

echo "O1: metrics from two hosts of a new service are stored as two series"
for host in a b; do
  [ "$(post /v1/metrics "$(gauge "otel-${run}-${host}" 5 0)")" = 200 ] || fail "OTLP metrics were refused"
done
[ "$(sql "SELECT t.name FROM services s JOIN teams t ON t.id = s.team_id WHERE s.name = '${service}'")" = Unassigned ] \
  || fail "the new service was not registered under Unassigned"
[ "$(sql "SELECT count(DISTINCT m.attrs) FROM metric_samples m JOIN services s ON s.id = m.service_id
          WHERE s.name = '${service}' AND m.attrs ? 'host.name' AND NOT m.attrs ? 'os.type'")" = 2 ] \
  || fail "the two hosts' samples are not two series labelled by host.name only"
[ "$(sql "SELECT attrs->>'os.type' FROM hosts WHERE name = 'otel-${run}-a'")" = linux ] \
  || fail "the host's inventory was not recorded"

echo "O1: a resent batch is stored once"
batch=$(gauge "otel-${run}-a" 6 30)
post /v1/metrics "${batch}" >/dev/null
post /v1/metrics "${batch}" >/dev/null
[ "$(sql "SELECT count(*) FROM metric_samples WHERE value = 6 AND attrs->>'host.name' = 'otel-${run}-a'")" = 1 ] \
  || fail "a resent batch was stored twice"

echo "O1: logs carry their trace id, and traces are stored as spans"
trace=$(printf '%032x' "${run}")
[ "$(post /v1/logs "{\"resourceLogs\":[{\"resource\":$(resource "otel-${run}-a"),\"scopeLogs\":[{\"logRecords\":[
  {\"timeUnixNano\":\"$(nanos)\",\"severityNumber\":17,\"body\":{\"stringValue\":\"payment declined ${run}\"},
   \"traceId\":\"${trace}\",\"spanId\":\"00000000000000a1\"}]}]}]}")" = 200 ] || fail "OTLP logs were refused"
[ "$(sql "SELECT level || ' ' || trace_id FROM log_entries WHERE message = 'payment declined ${run}'")" = "error ${trace}" ] \
  || fail "the log was not stored as an error with its trace id"
[ "$(post /v1/traces "{\"resourceSpans\":[{\"resource\":$(resource "otel-${run}-a"),\"scopeSpans\":[{\"spans\":[
  {\"traceId\":\"${trace}\",\"spanId\":\"00000000000000a1\",\"name\":\"POST /pay\",\"kind\":2,
   \"startTimeUnixNano\":\"$(nanos 1)\",\"endTimeUnixNano\":\"$(nanos)\",\"status\":{\"code\":2}},
  {\"traceId\":\"${trace}\",\"spanId\":\"00000000000000b2\",\"parentSpanId\":\"00000000000000a1\",
   \"name\":\"SELECT cards\",\"kind\":3,\"startTimeUnixNano\":\"$(nanos 1)\",\"endTimeUnixNano\":\"$(nanos)\"}]}]}]}")" = 200 ] \
  || fail "OTLP traces were refused"
[ "$(sql "SELECT string_agg(kind || ':' || status || ':' || (duration_ns > 0), ',' ORDER BY span_id) FROM spans WHERE trace_id = '${trace}'")" = "server:error:true,client:unset:true" ] \
  || fail "the spans were not stored with their kind, status and duration"

echo "O1: a rule fires once per breaching host"
sid=$(sql "SELECT id FROM services WHERE name = '${service}'")
sql "INSERT INTO alert_rules (name, service_id, metric, comparator, threshold, duration_seconds, severity)
     VALUES ('OTel check ${run}', '${sid}', 'queue_depth', 'above', 100, 0, 'P4')" >/dev/null
for host in a b; do post /v1/metrics "$(gauge "otel-${run}-${host}" 500 0)" >/dev/null; done
deadline=$(( $(date +%s) + 60 ))
until [ "$(sql "SELECT count(*) FROM alerts a JOIN alert_rules r ON r.id = a.rule_id WHERE r.name = 'OTel check ${run}'")" = 2 ]; do
  [ "$(date +%s)" -lt "${deadline}" ] || fail "two breaching hosts did not fire two drafts within 60 s"
  post /v1/metrics "$(gauge "otel-${run}-a" 500 0)" >/dev/null
  post /v1/metrics "$(gauge "otel-${run}-b" 500 0)" >/dev/null
  sleep 3
done
sql "UPDATE alert_rules SET enabled = false WHERE name = 'OTel check ${run}'" >/dev/null

echo "O1: the minute rollup serves the samples (real-time aggregation)"
[ "$(sql "SELECT count(*) > 0 FROM metrics_1m WHERE service_id = '${sid}' AND metric = 'queue_depth'")" = t ] \
  || fail "metrics_1m has no rows for the new series"

echo "O1: OTLP checks passed"
