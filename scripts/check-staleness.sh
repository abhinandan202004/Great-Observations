#!/usr/bin/env bash
# G6.10 against the running stack: a service with no recent telemetry, change event or approved
# runbook is flagged, its team is emailed once when something it had goes stale (never about what
# it never had), and the flag goes when the service reports again. The worker runs the job as it
# starts and then hourly, so each pass here is a restart.
set -euo pipefail

api=http://localhost:8000
password=$(grep '^DEMO_USER_PASSWORD=' .env | cut -d= -f2-)
json=(-H 'Content-Type: application/json')
name="stale-$(date +%s)"

fail() { echo "::error::$1"; exit 1; }
sql() { docker compose exec -T db psql -U postgres -d infrawatch -qtAc "$1"; }
code() { curl -s -o /dev/null -w '%{http_code}' "$@"; }
token() {
  curl -fsS "${json[@]}" -d "{\"email\":\"$1@infrawatch.local\",\"password\":\"${password}\"}" \
    "${api}/auth/login" | sed -E 's/.*"access_token":"([^"]+)".*/\1/'
}
cleanup() {
  sql "DELETE FROM metric_samples WHERE time > now() - interval '3 hours' AND service_id IN (SELECT id FROM services WHERE name LIKE '${name}%');
    DELETE FROM services WHERE name LIKE '${name}%'" > /dev/null || true
}
trap cleanup EXIT

new_service() { # <name> <team>
  sql "INSERT INTO services (name, description, team_id) SELECT '$1', 'Staleness check', id FROM teams WHERE name = '$2'"
}
sample() { # <service> <how long ago>
  sql "INSERT INTO metric_samples (time, service_id, metric, value)
    SELECT now() - interval '$2', id, 'cpu_percent', 1 FROM services WHERE name = '$1'"
}
flags() { # <service>: its reasons, and whether each was ever recorded
  sql "SELECT string_agg(f.reason || CASE WHEN f.last_seen IS NULL THEN ':never' ELSE ':stale' END,
    ' ' ORDER BY f.reason) FROM service_flags f JOIN services s ON s.id = f.service_id
    WHERE s.name = '$1'"
}
emails() { sql "SELECT count(*) FROM outbox WHERE kind = 'service.stale' AND subject LIKE '%$1:%'"; }
passes=0
run_job() { # restart the worker; the pass is over once it has flagged a service made just before
  passes=$((passes + 1))
  new_service "${name}-pass${passes}" Unassigned
  docker compose restart worker > /dev/null 2>&1
  for _ in $(seq 60); do
    [ -n "$(flags "${name}-pass${passes}")" ] && return
    sleep 1
  done
  fail "the staleness job did not run within 60 s of the worker starting"
}

team=$(sql "SELECT name FROM teams WHERE name <> 'Unassigned' ORDER BY name LIMIT 1")
new_service "${name}-owned" "${team}"
new_service "${name}-orphan" Unassigned
sample "${name}-owned" '2 hours'
sample "${name}-orphan" '2 hours'

echo "G6.10: quiet services are flagged, and the owning team is emailed about what went stale"
run_job
[ "$(flags "${name}-owned")" = "change:never runbook:never telemetry:stale" ] \
  || fail "wrong flags: $(flags "${name}-owned")"
[ "$(emails "${name}-owned")" = 1 ] || fail "expected one email, for the telemetry alone"
[ "$(sql "SELECT o.to_addresses = ARRAY[t.group_email] FROM outbox o, teams t
  WHERE t.name = '${team}' AND o.kind = 'service.stale' AND o.subject LIKE '%${name}-owned:%'")" = t ] \
  || fail "the email was not addressed to ${team}"
[ "$(emails "${name}-orphan")" = 0 ] || fail "a service nobody owns was emailed about"
for _ in $(seq 30); do
  curl -fsS "http://localhost:8025/api/v1/search?query=${name}-owned" | grep -q '"messages_count":1' && break
  sleep 1
done
curl -fsS "http://localhost:8025/api/v1/search?query=${name}-owned" | grep -q "${name}-owned: no telemetry" \
  || fail "the email did not arrive"

echo "A second pass sends nothing more"
run_job
[ "$(emails "${name}-owned")" = 1 ] || fail "a standing flag was emailed about again"

echo "Fresh telemetry clears the flag"
sample "${name}-owned" '1 minute'
run_job
[ "$(flags "${name}-owned")" = "change:never runbook:never" ] || fail "the telemetry flag stayed"

echo "People who see telemetry see the flags; stakeholders do not"
seen=$(curl -fsS -H "Authorization: Bearer $(token viewer)" "${api}/service-flags")
case "${seen}" in *"\"service\":\"${name}-owned\",\"team\":\"${team}\",\"reason\":\"change\",\"last_seen\":null"*) ;;
  *) fail "a viewer does not see the flag" ;; esac
[ "$(code -H "Authorization: Bearer $(token stakeholder)" "${api}/service-flags")" = 403 ] \
  || fail "a stakeholder saw service flags"

echo "Staleness: OK"
