#!/usr/bin/env bash
# G2.4 against the running stack: an anomaly rule with no threshold flags an injected fault, and
# with automatic anomalies switched on, a metric no rule watches is flagged too (a P4 auto rule).
# Also the threshold recommender: its proposals change a rule only once an Admin approves them.
set -euo pipefail

api=http://localhost:8000
password=$(grep '^DEMO_USER_PASSWORD=' .env | cut -d= -f2-)
json=(-H 'Content-Type: application/json')

fail() { echo "::error::$1"; exit 1; }
sql() { docker compose exec -T db psql -U postgres -d infrawatch -qtAc "$1"; }
fault() { docker compose exec -T demo-app python -m infrawatch_demo_app.fault "$@" >/dev/null; }
code() { curl -s -o /dev/null -w '%{http_code}' "$@"; }
token() {
  curl -fsS "${json[@]}" -d "{\"email\":\"$1@infrawatch.local\",\"password\":\"${password}\"}" \
    "${api}/auth/login" | sed -E 's/.*"access_token":"([^"]+)".*/\1/'
}
wait_for() { # <seconds> <what> <SQL that answers t once it holds>
  for _ in $(seq "$1"); do
    [ "$(sql "$3")" = t ] && return 0
    sleep 1
  done
  fail "timed out after $1 s waiting for $2"
}
auto() { # <true|false> <token>: switch automatic anomalies, answering the HTTP status
  code -X PUT -H "Authorization: Bearer $2" "${json[@]}" -d "{\"auto_anomaly\":$1}" \
    "${api}/alerting-settings"
}

developer=$(token developer)
admin=$(token admin)
run=$(date +%s)

# Rules of this run's own, so earlier runs' drafts and incidents cannot absorb their firings.
anomaly=$(sql "INSERT INTO alert_rules (name, service_id, metric, comparator, duration_seconds,
  severity, kind) SELECT 'check-anomaly ${run}', id, 'latency_p95_ms', 'above', 0, 'P3', 'anomaly'
  FROM services WHERE name = 'checkout' RETURNING id")
static=$(sql "INSERT INTO alert_rules (name, service_id, metric, comparator, threshold,
  duration_seconds, severity, enabled) SELECT 'check-anomaly static ${run}', id,
  'error_rate_percent', 'above', 999, 60, 'P4', false FROM services WHERE name = 'checkout'
  RETURNING id")
cleanup() {
  fault stop || true
  auto false "${admin}" >/dev/null || true
  sql "UPDATE alert_rules SET enabled = false WHERE id IN ('${anomaly}', '${static}')" || true
}
trap cleanup EXIT

echo "G2.4: the anomaly rule has no threshold, and setting one is refused"
[ "$(sql "SELECT threshold IS NULL FROM alert_rules WHERE id = '${anomaly}'")" = t ] \
  || fail "the anomaly rule has a threshold"
update='{"threshold":500,"duration_seconds":0,"severity":"P3","enabled":true}'
[ "$(code -X PUT -H "Authorization: Bearer ${admin}" "${json[@]}" -d "${update}" "${api}/alert-rules/${anomaly}")" = 422 ] \
  || fail "an anomaly rule accepted a threshold"

echo "G2.4: an injected latency fault is flagged from the metric's own history"
fault stop
# Each point is judged against the 30 minutes before it, of which 20 points are needed (100 s).
wait_for 150 "enough normal history" "SELECT count(*) >= 20 FROM metric_samples m
  JOIN services s ON s.id = m.service_id WHERE s.name = 'checkout' AND metric = 'latency_p95_ms'
  AND time > now() - interval '30 minutes'"
since=$(sql "SELECT now()")
fault dependency-latency --minutes 3
wait_for 150 "the anomaly rule to flag the latency" "SELECT EXISTS (SELECT 1 FROM alerts
  WHERE rule_id = '${anomaly}' AND state = 'draft')"
[ "$(sql "SELECT breach_started_at >= '${since}' AND jsonb_array_length(snapshot) >= 6
  FROM alerts WHERE rule_id = '${anomaly}'")" = t ] \
  || fail "the anomaly began before the fault, or its snapshot is missing the run"
curl -fsS -H "Authorization: Bearer $(token support)" "${api}/drafts" \
  | grep -q "\"rule\":\"check-anomaly ${run}\",\"kind\":\"anomaly\"" \
  || fail "the draft does not say it came from an anomaly rule"
fault stop

echo "G2.4: automatic anomalies are off by default and only the admin switches them"
[ "$(curl -fsS -H "Authorization: Bearer ${developer}" "${api}/alerting-settings")" = '{"auto_anomaly":false}' ] \
  || fail "automatic anomalies are not off by default"
[ "$(auto true "${developer}")" = 403 ] || fail "a developer switched automatic anomalies"

echo "G2.4: with them on, a metric that no rule watches is flagged by a P4 auto rule"
# A metric of this run's own, so nothing else watches it and the demo's noise cannot blur it:
# 30 steady points over the last few minutes, then a sustained jump ending now.
metric="check_auto_${run}"
now=$(date -u +%s)
samples=""
for i in $(seq 37 -1 0); do
  value=$(( i > 7 ? 10 + i % 3 : 500 ))
  samples="${samples}{\"time\":\"$(date -u -d "@$((now - i * 5))" +%Y-%m-%dT%H:%M:%SZ)\",\"metric\":\"${metric}\",\"value\":${value}},"
done
key=$(docker compose exec -T agent printenv INGEST_API_KEY)
[ "$(auto true "${admin}")" = 200 ] || fail "the admin could not switch automatic anomalies on"
curl -fsS -X POST "${api}/ingest/metrics" -H "Authorization: Bearer ${key}" "${json[@]}" \
  -d "{\"service\":\"checkout\",\"samples\":[${samples%,}]}" >/dev/null
wait_for 60 "an auto rule to flag ${metric}" "SELECT EXISTS (SELECT 1 FROM alerts a
  JOIN alert_rules r ON r.id = a.rule_id WHERE r.auto AND r.metric = '${metric}'
  AND r.severity = 'P4' AND r.comparator = 'either' AND a.state = 'draft')"
[ "$(sql "SELECT name FROM alert_rules WHERE metric = '${metric}'")" = "Auto anomaly: checkout ${metric}" ] \
  || fail "the auto rule is not named for its service and metric"

echo "Recommender: a proposal waits for the admin and leaves the rule unchanged until approved"
propose() { curl -fsS -X POST -H "Authorization: Bearer ${admin}" "${api}/alert-rules/${static}/proposals"; }
[ "$(code -X POST -H "Authorization: Bearer ${developer}" "${api}/alert-rules/${static}/proposals")" = 403 ] \
  || fail "a developer asked for a proposal"
[ "$(code -X POST -H "Authorization: Bearer ${admin}" "${api}/alert-rules/${anomaly}/proposals")" = 409 ] \
  || fail "an anomaly rule was given a threshold proposal"
proposal=$(propose)
id=$(echo "${proposal}" | sed -E 's/^\{"id":"([^"]+)".*/\1/')
proposed=$(echo "${proposal}" | sed -E 's/.*"threshold":([0-9.eE+-]+).*/\1/')
[ "$(sql "SELECT threshold FROM alert_rules WHERE id = '${static}'")" = 999 ] \
  || fail "a proposal changed the rule before approval"
curl -fsS -H "Authorization: Bearer ${admin}" "${api}/threshold-proposals" | grep -q "${id}" \
  || fail "the proposal is not listed as waiting"
[ "$(code -X POST -H "Authorization: Bearer ${developer}" "${api}/threshold-proposals/${id}/approve")" = 403 ] \
  || fail "a developer approved a proposal"
[ "$(code -X POST -H "Authorization: Bearer ${admin}" "${api}/threshold-proposals/${id}/approve")" = 200 ] \
  || fail "the admin could not approve the proposal"
[ "$(sql "SELECT threshold = ${proposed} FROM alert_rules WHERE id = '${static}'")" = t ] \
  || fail "approving did not apply the proposed threshold ${proposed}"
[ "$(code -X POST -H "Authorization: Bearer ${admin}" "${api}/threshold-proposals/${id}/approve")" = 404 ] \
  || fail "a proposal was decided twice"
rejected=$(propose | sed -E 's/^\{"id":"([^"]+)".*/\1/')
[ "$(code -X POST -H "Authorization: Bearer ${admin}" "${api}/threshold-proposals/${rejected}/reject")" = 200 ] \
  || fail "the admin could not reject a proposal"
[ "$(sql "SELECT threshold = ${proposed} FROM alert_rules WHERE id = '${static}'")" = t ] \
  || fail "rejecting a proposal changed the rule"

audit=$(sql "SELECT string_agg(action, ',') FROM audit_log WHERE time > now() - interval '30 minutes'
  AND (target_id IN ('${static}', 'auto_anomaly'))")
for action in alerting_settings.update threshold_proposal.create threshold_proposal.approve threshold_proposal.reject; do
  case ",${audit}," in *",${action},"*) ;; *) fail "no audit row for ${action}: ${audit}" ;; esac
done

echo "anomaly: flagged with no threshold, automatic mode covers unwatched metrics, proposals need approval"
