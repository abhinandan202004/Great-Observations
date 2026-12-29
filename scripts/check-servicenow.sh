#!/usr/bin/env bash
# G7.1 to G7.3 against the running stack: incidents and their status synchronise with ServiceNow
# both ways, a retry never duplicates a record, a record closed there never closes the incident
# here, and an outage changes nothing for the people working on it.
#
#   bash scripts/check-servicenow.sh        # against scripts/servicenow_stub.py, as CI does
#   bash scripts/check-servicenow.sh real   # against the instance in .env, then removes its records
set -euo pipefail

mode=${1:-stub}
api=http://localhost:8000
setting() { grep "^$1=" .env | cut -d= -f2- | tr -d '"\r' || true; }
password=$(setting DEMO_USER_PASSWORD)
json=(-H 'Content-Type: application/json')

fail() { echo "::error::$1"; exit 1; }
sql() { docker compose exec -T db psql -U postgres -d infrawatch -qtAc "$1"; }
code() { curl -s -o /dev/null -w '%{http_code}' "$@"; }
token() {
  curl -fsS "${json[@]}" -d "{\"email\":\"$1@infrawatch.local\",\"password\":\"${password}\"}" \
    "${api}/auth/login" | sed -E 's/.*"access_token":"([^"]+)".*/\1/'
}
until_true() { # <seconds> <what> <command...>
  local limit=$1 what=$2
  shift 2
  for _ in $(seq "${limit}"); do
    "$@" >/dev/null 2>&1 && return 0
    sleep 1
  done
  fail "timed out after ${limit} s: ${what}"
}

if [ "${mode}" = real ]; then
  export SERVICENOW_SECONDS=5
  there=$(setting SERVICENOW_URL)
  user=$(setting SERVICENOW_USER)
  secret=$(setting SERVICENOW_PASSWORD)
  close_code=$(setting SERVICENOW_CLOSE_CODE)
  [ -n "${there}" ] && [ -n "${user}" ] && [ -n "${secret}" ] \
    || fail "set SERVICENOW_URL, SERVICENOW_USER and SERVICENOW_PASSWORD in .env"
  wait=60
else
  there=http://localhost:9100
  user=stub secret=stub close_code='Solution provided'
  export SERVICENOW_URL=http://servicenow-stub:9100 SERVICENOW_USER=stub SERVICENOW_PASSWORD=stub \
    SERVICENOW_SECONDS=1 WEBHOOK_ALLOW_HOSTS=servicenow-stub
  wait=30
  docker rm -f servicenow-stub >/dev/null 2>&1 || true
  docker run -d -i --name servicenow-stub --network infrawatch_default -p 127.0.0.1:9100:9100 \
    python:3.12-slim python -c "$(cat scripts/servicenow_stub.py)" >/dev/null
fi

table=${there}/api/now/table/incident
now() { # <method> <path and query> [body]: one Table API call as someone working in ServiceNow
  curl -fsS -u "${user}:${secret}" -H 'Accept: application/json' "${json[@]}" -X "$1" \
    ${3:+-d "$3"} "${table}$2"
}
stub_mode() { curl -fsS -d "$1" "${there}/_mode" >/dev/null; }

ids=()
before=$(sql "SELECT enabled FROM servicenow_settings")
cleanup() {
  sql "UPDATE servicenow_settings SET enabled = '${before}', last_error = NULL" || true
  for incident in "${ids[@]}"; do
    record=$(sql "SELECT record_id FROM servicenow_links WHERE incident_id = '${incident}'" || true)
    if [ "${mode}" = real ] && [ -n "${record}" ]; then now DELETE "/${record}" >/dev/null || true; fi
    sql "DELETE FROM servicenow_links WHERE incident_id = '${incident}'" || true
  done
  docker rm -f servicenow-stub >/dev/null 2>&1 || true
  unset SERVICENOW_URL SERVICENOW_USER SERVICENOW_PASSWORD SERVICENOW_SECONDS WEBHOOK_ALLOW_HOSTS
  docker compose up -d --no-deps --wait api worker >/dev/null 2>&1 || true
}
trap cleanup EXIT
docker compose up -d --no-deps --wait api worker >/dev/null 2>&1 || fail "the stack did not restart"

as_admin=(-H "Authorization: Bearer $(token admin)" "${json[@]}")
as_support=(-H "Authorization: Bearer $(token support)" "${json[@]}")
as_commander=(-H "Authorization: Bearer $(token commander)" "${json[@]}")

raise() { # <title>: sets id
  id=$(curl -fsS "${as_support[@]}" "${api}/incidents" -d "{\"title\":\"$1\",\"severity\":\"P2\",
    \"impact\":\"Some orders fail\",\"description\":\"ServiceNow check\",\"service\":\"checkout\"}" \
    | sed -E 's/^\{"id":"([^"]+)".*/\1/')
  ids+=("${id}")
}
move() { # <status>...
  for next in "$@"; do
    curl -fsS "${as_commander[@]}" -d "{\"status\":\"${next}\"}" \
      "${api}/incidents/${id}/status" >/dev/null || fail "could not move to ${next}"
  done
}
switch() { curl -fsS "${as_admin[@]}" -X PUT -d "{\"enabled\":$1}" "${api}/servicenow" >/dev/null; }
link() { sql "SELECT $1 FROM servicenow_links WHERE incident_id = '${id}'"; }
linked() { [ -n "$(link record_id)" ]; }
record() { now GET "/$(link record_id)?sysparm_fields=number,state,short_description,impact,urgency"; }
state_there() { record | grep -q "\"state\": *\"$1\""; }
status_here() { [ "$(sql "SELECT status FROM incidents WHERE id = '${id}'")" = "$1" ]; }
copies() {
  now GET "?sysparm_query=correlation_id%3D${id}&sysparm_fields=sys_id" | grep -o '"sys_id"' | wc -l
}
admin_sees() { # the page data names this incident and the text
  curl -fsS "${as_admin[@]}" "${api}/servicenow" | grep -o "\"incident_id\":\"${id}\"[^}]*" | grep -q "$1"
}
run=$(date +%s)

echo "G7.3: while the synchronisation is off, nothing is queued"
switch false
raise "ServiceNow off ${run}"
[ -z "$(link incident_id)" ] || fail "an incident was queued while the synchronisation is off"
[ "$(code -H "Authorization: Bearer $(token developer)" "${api}/servicenow")" = 403 ] \
  || fail "a developer saw the ServiceNow page"

echo "G7.1: a raised incident creates its record"
switch true
raise "ServiceNow check ${run}"
until_true "${wait}" "the record was not created" linked
found=$(record)
for part in "ServiceNow check ${run}" '"impact": *"1"' '"urgency": *"2"' '"state": *"1"'; do
  grep -q "${part}" <<<"${found}" || fail "the record lacks ${part}: ${found}"
done
echo "Created $(link record_number)"

echo "G7.2: status changes travel both ways"
now PATCH "/$(link record_id)" '{"state":"2"}' >/dev/null
until_true "${wait}" "work started there did not acknowledge here" status_here acknowledged
[ "$(sql "SELECT u.display_name FROM status_events e JOIN users u ON u.id = e.actor_id
  WHERE e.incident_id = '${id}' ORDER BY e.id DESC LIMIT 1")" = ServiceNow ] \
  || fail "the change does not name ServiceNow"
move investigating mitigating monitoring resolved
until_true "${wait}" "the resolution did not arrive there" state_there 6
now PATCH "/$(link record_id)" '{"state":"2"}' >/dev/null
until_true "${wait}" "the reopen there did not arrive here" status_here investigating
now PATCH "/$(link record_id)" \
  "{\"state\":\"6\",\"close_code\":\"${close_code}\",\"close_notes\":\"Done\"}" >/dev/null
until_true "${wait}" "the resolution there did not arrive here" status_here resolved
[ "$(sql "SELECT count(*) FROM outbox WHERE incident_id = '${id}' AND kind = 'incident.resolved'")" = 2 ] \
  || fail "each resolution should email the team once"
[ "$(copies)" = 1 ] || fail "there is more than one record"

echo "Closed there without an approved runbook: still open here, and Admins see it"
now PATCH "/$(link record_id)" '{"state":"7"}' >/dev/null
until_true "${wait}" "Admins do not see the mismatch" admin_sees ended_there
status_here resolved || fail "ServiceNow closed an incident without a runbook"

if [ "${mode}" = stub ]; then
  echo "G7.2: a create whose reply is lost is not repeated"
  stub_mode lose
  raise "ServiceNow lost reply ${run}"
  until_true "${wait}" "the lost create was not reported" admin_sees failing
  curl -fsS "${as_admin[@]}" -X POST "${api}/servicenow/${id}/retry" >/dev/null
  until_true "${wait}" "the record was not adopted" linked
  [ "$(copies)" = 1 ] || fail "the retry created a duplicate"

  echo "G7.3: with ServiceNow down the incident carries on, Admins see it, and it catches up"
  stub_mode down
  raise "ServiceNow outage ${run}"
  move acknowledged investigating
  until_true "${wait}" "Admins do not see the failure" admin_sees 'The stand-in is down'
  stub_mode ok
  curl -fsS "${as_admin[@]}" -X POST "${api}/servicenow/${id}/retry" >/dev/null
  until_true "${wait}" "it did not catch up" linked
  state_there 2 || fail "the record does not have the latest status"
  [ "$(copies)" = 1 ] || fail "the outage left a duplicate"
fi

echo "ServiceNow (${mode}): OK"
