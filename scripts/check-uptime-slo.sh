#!/usr/bin/env bash
# O7 against the running stack: uptime checks are probed and judged, metadata addresses are
# refused, probes become metrics, and only an Admin manages checks. Then an SLO over failing
# spans spends its budget and fires a burn draft, and its rule changes only through the SLO.
set -euo pipefail

api=http://localhost:8000
password=$(grep '^DEMO_USER_PASSWORD=' .env | cut -d= -f2-)
json=(-H 'Content-Type: application/json')
run=$(date +%s)

fail() { echo "::error::$1"; exit 1; }
sql() { docker compose exec -T db psql -U postgres -d infrawatch -qtAc "$1"; }
code() { curl -s -o /dev/null -w '%{http_code}' "$@"; }
token() {
  curl -fsS "${json[@]}" -d "{\"email\":\"$1@infrawatch.local\",\"password\":\"${password}\"}" \
    "${api}/auth/login" | sed -E 's/.*"access_token":"([^"]+)".*/\1/'
}
field() { sed -E "s/.*\"$1\":\"?([^\",}]*)\"?.*/\1/"; }
as_admin=(-H "Authorization: Bearer $(token admin)" "${json[@]}")
as_viewer=(-H "Authorization: Bearer $(token viewer)" "${json[@]}")

checks=()
slo=""
cleanup() {
  [ -z "${slo}" ] || curl -s "${as_admin[@]}" -X DELETE "${api}/slos/${slo}" >/dev/null || true
  for check in "${checks[@]}"; do
    curl -s "${as_admin[@]}" -X DELETE "${api}/uptime-checks/${check}" >/dev/null || true
  done
}
trap cleanup EXIT

check_body() { # <name suffix> <url>
  echo "{\"name\":\"check-uptime $1 ${run}\",\"service\":\"demo-host\",\"url\":\"$2\",
    \"interval_seconds\":30,\"timeout_seconds\":5}"
}
add() { curl -fsS "${as_admin[@]}" -d "$(check_body "$1" "$2")" "${api}/uptime-checks" | field id; }
last() { sql "SELECT last_up, last_status FROM uptime_checks WHERE id = '$1'"; }
wait_probed() { # <check id>
  for _ in $(seq 60); do [ -n "$(sql "SELECT 1 FROM uptime_checks WHERE id = '$1'
    AND last_checked_at IS NOT NULL")" ] && return 0; sleep 1; done
  fail "check $1 was not probed within 60 s"
}

echo "Only an Admin adds checks, and metadata addresses are refused"
[ "$(code "${as_viewer[@]}" -d "$(check_body viewer http://api:8000/health)" \
  "${api}/uptime-checks")" = 403 ] || fail "a viewer added a check"
[ "$(code "${as_admin[@]}" -d "$(check_body metadata http://169.254.169.254/latest/meta-data)" \
  "${api}/uptime-checks")" = 422 ] || fail "a metadata address was accepted"

echo "A healthy URL is up, a missing one is down with its status"
checks+=("$(add up http://api:8000/health)")
checks+=("$(add missing http://api:8000/nope)")
wait_probed "${checks[0]}"
wait_probed "${checks[1]}"
[ "$(last "${checks[0]}")" = "t|200" ] || fail "the health check is not up: $(last "${checks[0]}")"
[ "$(last "${checks[1]}")" = "f|404" ] || fail "the missing URL is not down with 404"
curl -fsS "${as_viewer[@]}" "${api}/uptime-checks" | grep -q '"last_error":"HTTP 404, expected 2xx"' \
  || fail "the list does not say why the check is down"

echo "Each probe is a metric labelled with its check"
[ "$(sql "SELECT count(*) FROM metric_samples WHERE metric = 'uptime_up'
  AND attrs = jsonb_build_object('check.name', 'check-uptime up ${run}') AND value = 1")" -ge 1 ] \
  || fail "no uptime_up sample for the healthy check"

echo "An edit is audited with what it changed"
curl -fsS "${as_admin[@]}" -X PUT -d "$(check_body up http://api:8000/health | sed 's/"interval_seconds":30/"interval_seconds":60/')" \
  "${api}/uptime-checks/${checks[0]}" >/dev/null
[ "$(sql "SELECT detail->>'from' || ' ' || (detail->>'to') FROM audit_log
  WHERE action = 'uptime_check.update' AND target_id = '${checks[0]}'")" \
  = '{"interval_seconds": 30} {"interval_seconds": 60}' ] || fail "the check's edit was not audited with before and after"

echo "Uptime: OK"

echo "An SLO over failing spans spends its budget and fires a burn draft"
service="slo-check-${run}"
key=$(docker compose exec -T agent printenv INGEST_API_KEY)
nanos() { echo "$(( $(date +%s) - $1 ))000000000"; }
spans=""
for i in $(seq 10 29); do # 20 failed requests, two minutes ago: a finished minute
  spans+="${spans:+,}{\"traceId\":\"$(printf '%032d' "${run}${i}")\",\"spanId\":\"00000000000000${i}\",
    \"name\":\"POST /pay\",\"kind\":2,\"startTimeUnixNano\":\"$(nanos 120)\",
    \"endTimeUnixNano\":\"$(nanos 119)\",\"status\":{\"code\":2}}"
done
[ "$(code -X POST "${api}/v1/traces" -H "Authorization: Bearer ${key}" "${json[@]}" -d "{\"resourceSpans\":[{
  \"resource\":{\"attributes\":[{\"key\":\"service.name\",\"value\":{\"stringValue\":\"${service}\"}}]},
  \"scopeSpans\":[{\"spans\":[${spans}]}]}]}")" = 200 ] || fail "OTLP spans were refused"
slo_body="{\"name\":\"check-slo ${run}\",\"service\":\"${service}\",\"kind\":\"availability\",
  \"target\":99.9,\"window_days\":7}"
[ "$(code "${as_viewer[@]}" -d "${slo_body}" "${api}/slos")" = 403 ] || fail "a viewer added an SLO"
slo=$(curl -fsS "${as_admin[@]}" -d "${slo_body}" "${api}/slos" | field id)
for _ in $(seq 90); do
  curl -fsS "${as_viewer[@]}" "${api}/slos/${slo}" | grep -q '"state":"Budget spent"' && break
  sleep 1
done
curl -fsS "${as_viewer[@]}" "${api}/slos/${slo}" | grep -q '"state":"Budget spent"'   || fail "the SLO does not show its budget spent: $(curl -s "${as_viewer[@]}" "${api}/slos/${slo}")"
drafts() { sql "SELECT count(*) FROM alerts a JOIN alert_rules r ON r.id = a.rule_id
  WHERE r.name = 'check-slo ${run} budget burn'"; }
for _ in $(seq 60); do [ "$(drafts)" -ge 1 ] && break; sleep 1; done
[ "$(drafts)" = 1 ] || fail "the burn did not fire one draft within 60 s: $(drafts)"

echo "Changing the SLO changes its rule, audited with before and after"
curl -fsS "${as_admin[@]}" -X PUT -d "$(echo "${slo_body}" | sed 's/"target":99.9/"target":99.5/')" \
  "${api}/slos/${slo}" >/dev/null
[ "$(sql "SELECT detail->>'from' || ' ' || (detail->>'to') FROM audit_log
  WHERE action = 'slo.update' AND target_id = '${slo}'")" = '{"target": 99.9} {"target": 99.5}' ] \
  || fail "the SLO's edit was not audited with before and after"

echo "The burn rule changes only through its SLO"
rule=$(sql "SELECT id FROM alert_rules WHERE slo_id = '${slo}' AND deleted_at IS NULL")
[ "$(code "${as_admin[@]}" -X PUT -d '{"severity":"P4"}' "${api}/alert-rules/${rule}")" = 409 ]   || fail "the burn rule was changed directly"
[ "$(code "${as_admin[@]}" -X DELETE "${api}/alert-rules/${rule}")" = 409 ]   || fail "the burn rule was deleted directly"
[ "$(code "${as_admin[@]}" -X DELETE "${api}/slos/${slo}")" = 204 ] || fail "the SLO was not deleted"
[ -n "$(sql "SELECT 1 FROM alert_rules WHERE id = '${rule}' AND deleted_at IS NOT NULL")" ]   || fail "deleting the SLO did not retire its rule"
slo=""

echo "SLOs: OK"
