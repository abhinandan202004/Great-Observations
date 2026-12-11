#!/usr/bin/env bash
# O6b against the running stack: an Admin makes a log rule through the API, matching error lines
# fire it, a generic webhook gets a post signed with its secret, a silence keeps the next alert
# from paging while still making its draft, and only the right roles manage rules and silences.
# Needs the api and worker started with WEBHOOK_ALLOW_HOSTS=hook-sink.
set -euo pipefail

api=http://localhost:8000
key=$(grep "^AGENT_INGEST_KEY=" .env | cut -d= -f2-)
password=$(grep '^DEMO_USER_PASSWORD=' .env | cut -d= -f2-)
json=(-H 'Content-Type: application/json')
run=$(date +%s)
service=demo-host # has a team, so its alerts page that team's channels

fail() { echo "::error::$1"; exit 1; }
sql() { docker compose exec -T db psql -U postgres -d infrawatch -qtAc "$1"; }
code() { curl -s -o /dev/null -w '%{http_code}' "$@"; }
token() {
  curl -fsS "${json[@]}" -d "{\"email\":\"$1@infrawatch.local\",\"password\":\"${password}\"}" \
    "${api}/auth/login" | sed -E 's/.*"access_token":"([^"]+)".*/\1/'
}
field() { sed -E "s/.*\"$1\":\"?([^\",}]*)\"?.*/\1/"; }
as_admin=(-H "Authorization: Bearer $(token admin)" "${json[@]}")
as_developer=(-H "Authorization: Bearer $(token developer)" "${json[@]}")
as_stakeholder=(-H "Authorization: Bearer $(token stakeholder)" "${json[@]}")
as_support=(-H "Authorization: Bearer $(token support)" "${json[@]}") # raises incidents, sees drafts
as_sre=(-H "Authorization: Bearer $(token sre)" "${json[@]}") # silences, without raising

# A throwaway sink that prints each post's signature headers and raw body on one line.
docker rm -f hook-sink >/dev/null 2>&1 || true
docker run -d --name hook-sink --network infrawatch_default python:3.12-slim python -u -c '
from http.server import BaseHTTPRequestHandler, HTTPServer
class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"])).decode()
        print("POST", self.path, self.headers.get("X-InfraWatch-Timestamp"),
              self.headers.get("X-InfraWatch-Signature"), body, flush=True)
        self.send_response(200); self.send_header("Content-Length", "0"); self.end_headers()
HTTPServer(("", 9000), H).serve_forever()' >/dev/null

rule="" channel=""
cleanup() {
  [ -n "${rule}" ] && curl -s "${as_admin[@]}" -X DELETE "${api}/alert-rules/${rule}" >/dev/null
  [ -n "${channel}" ] && curl -s "${as_admin[@]}" -X DELETE "${api}/notification-channels/${channel}" >/dev/null
  sql "UPDATE silences SET ends_at = now(), starts_at = least(starts_at, now() - INTERVAL '1 second')
    WHERE reason = 'check-alerting ${run}' AND ends_at > now()" >/dev/null || true
  docker rm -f hook-sink >/dev/null 2>&1 || true
}
trap cleanup EXIT

posts() { docker logs hook-sink 2>/dev/null | grep "^POST /hook" | grep -c "check-alerting ${run}" || true; }
error_lines() { # <count>: error lines carrying the run's token, sent now
  local records="" i
  for i in $(seq "$1"); do
    records+="${records:+,}{\"timeUnixNano\":\"$(date +%s)000000000\",\"severityNumber\":17,
      \"body\":{\"stringValue\":\"payment refused ${run} #${i}\"}}"
  done
  [ "$(code -X POST "${api}/v1/logs" -H "Authorization: Bearer ${key}" "${json[@]}" \
    -d "{\"resourceLogs\":[{\"resource\":{\"attributes\":[
      {\"key\":\"service.name\",\"value\":{\"stringValue\":\"${service}\"}}]},
      \"scopeLogs\":[{\"logRecords\":[${records}]}]}]}")" = 200 ] || fail "OTLP logs were refused"
}
alerts() { sql "SELECT count(*) FROM alerts WHERE rule_id = '${rule}' $1"; }

echo "Only an Admin makes rules; a stakeholder may not silence"
body="{\"name\":\"check-alerting ${run}\",\"service\":\"${service}\",\"kind\":\"log\",\"threshold\":2,
  \"duration_seconds\":300,\"severity\":\"P1\",\"log_levels\":[\"error\"],\"log_query\":\"${run}\"}"
[ "$(code "${as_developer[@]}" -d "${body}" "${api}/alert-rules")" = 403 ] \
  || fail "a developer made a rule"
[ "$(code "${as_stakeholder[@]}" -d "{\"service\":\"${service}\",\"ends_at\":\"2099-01-01T00:00:00Z\",
  \"reason\":\"x\"}" "${api}/silences")" = 403 ] || fail "a stakeholder made a silence"
[ "$(code "${as_admin[@]}" -d "{\"name\":\"x ${run}\",\"service\":\"${service}\",\"kind\":\"log\",
  \"threshold\":2,\"duration_seconds\":300,\"severity\":\"P1\"}" "${api}/alert-rules")" = 422 ] \
  || fail "a log rule with nothing to match was accepted"

echo "A webhook channel gets a secret once, and refuses a private address"
team=$(sql "SELECT team_id FROM services WHERE name = '${service}'")
[ "$(code "${as_admin[@]}" -d "{\"team_id\":\"${team}\",\"name\":\"x\",\"kind\":\"webhook\",
  \"url\":\"https://10.0.0.5/hook\"}" "${api}/notification-channels")" = 422 ] \
  || fail "a webhook to a private address was accepted"
made=$(curl -fsS "${as_admin[@]}" -d "{\"team_id\":\"${team}\",\"name\":\"check-alerting ${run}\",
  \"kind\":\"webhook\",\"url\":\"http://hook-sink:9000/hook\",\"min_severity\":\"P1\"}" \
  "${api}/notification-channels")
channel=$(echo "${made}" | field id)
secret=$(echo "${made}" | field secret)
[ "${#secret}" -ge 32 ] || fail "the webhook was made without a secret"
curl -fsS "${as_admin[@]}" "${api}/notification-channels" | grep -q "${secret}" \
  && fail "the channel list shows the secret"

echo "Three matching error lines fire the log rule, and the webhook gets a signed post"
rule=$(curl -fsS "${as_admin[@]}" -d "${body}" "${api}/alert-rules" | field id)
error_lines 3
for _ in $(seq 60); do [ "$(posts)" -ge 1 ] && break; sleep 1; done
[ "$(posts)" -ge 1 ] || fail "no webhook post arrived within 60 s"
read -r _ _ stamp signature payload < <(docker logs hook-sink 2>/dev/null | grep "check-alerting ${run}" | head -1)
expected="sha256=$(printf '%s.%s' "${stamp}" "${payload}" | openssl dgst -sha256 -hmac "${secret}" | sed 's/.* //')"
[ "${signature}" = "${expected}" ] || fail "the webhook signature does not match its body"
echo "${payload}" | grep -q '"event": "alert.fired"' || fail "the post is not an alert.fired event"
[ "$(alerts "AND state = 'draft' AND silence_id IS NULL")" = 1 ] || fail "the log rule made no draft"

echo "A silence keeps the next alert from paging, but its draft is still made"
curl -fsS "${as_sre[@]}" -d "{\"service\":\"${service}\",\"rule_id\":\"${rule}\",
  \"ends_at\":\"$(date -u -d '+1 hour' +%Y-%m-%dT%H:%M:%SZ)\",\"reason\":\"check-alerting ${run}\"}" \
  "${api}/silences" >/dev/null
sql "UPDATE alerts SET state = 'dismissed' WHERE rule_id = '${rule}'" >/dev/null # the next breach is a new alert
for _ in $(seq 60); do [ "$(alerts "AND silence_id IS NOT NULL")" -ge 1 ] && break; sleep 1; done
[ "$(alerts "AND silence_id IS NOT NULL")" -ge 1 ] || fail "no silenced alert was made within 60 s"
sleep 5 # a delivery pass after it fired
[ "$(posts)" = 1 ] || fail "a silenced alert paged the webhook"
curl -fsS "${as_support[@]}" "${api}/drafts" | grep -q '"silenced":true' \
  || fail "the drafts list does not mark the alert silenced"
curl -fsS "${as_developer[@]}" "${api}/silences" | grep -q '"muted":1' \
  || fail "the silence does not count the alert it muted"

echo "Deleting the rule stops it and hides it; its alerts keep its name"
curl -fsS "${as_admin[@]}" -X DELETE "${api}/alert-rules/${rule}" >/dev/null
curl -fsS "${as_developer[@]}" "${api}/alert-rules" | grep -q "check-alerting ${run}" \
  && fail "a deleted rule is still listed"
[ "$(alerts "")" -ge 2 ] || fail "the deleted rule's alerts are gone"
rule=""

echo "Alerting: OK"
