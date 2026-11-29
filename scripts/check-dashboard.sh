#!/usr/bin/env bash
# G2.1 (data part) against the running stack: one request serves a service's prebuilt dashboard,
# with every metric, its change markers and recent logs, well inside the page's 2 s budget.
# Logs are left out for a role that may not read them. The browser timing comes with the page.
# G2.2 (data part): each user's own panels are added, removed and rearranged, and persist.
set -euo pipefail

api=http://localhost:8000
password=$(grep '^DEMO_USER_PASSWORD=' .env | cut -d= -f2-)
json=(-H 'Content-Type: application/json')
budget_ms=500 # of the page's 2000 ms, leaving the rest for the browser to draw the charts

fail() { echo "::error::$1"; exit 1; }
code() { curl -s -o /dev/null -w '%{http_code}' "$@"; }
token() {
  curl -fsS "${json[@]}" -d "{\"email\":\"$1@infrawatch.local\",\"password\":\"${password}\"}" \
    "${api}/auth/login" | sed -E 's/.*"access_token":"([^"]+)".*/\1/'
}
ago() { date -u -d "$1 ago" +%Y-%m-%dT%H:%M:%SZ; }

developer=$(token developer)
viewer=$(token viewer)
url="${api}/services/checkout/dashboard?since=$(ago '15 minutes')"

echo "G2.1: the checkout dashboard holds its traffic metrics, change markers and recent logs"
body=$(curl -fsS -H "Authorization: Bearer ${developer}" "${url}")
for metric in request_rate_per_s error_rate_percent latency_p95_ms; do
  echo "${body}" | grep -q "\"${metric}\":\[{\"time\"" || fail "the dashboard has no ${metric} points"
done
echo "${body}" | grep -q '"changes":\[' || fail "the dashboard has no change markers list"
echo "${body}" | grep -q '"logs":\[{"id"' || fail "the dashboard has no recent logs for a developer"

echo "G2.1: logs are left out for a viewer, and the range and service are checked"
curl -fsS -H "Authorization: Bearer ${viewer}" "${url}" | grep -q '"logs":null' \
  || fail "a viewer, who may not read logs, was sent them"
[ "$(code -H "Authorization: Bearer $(token stakeholder)" "${url}")" = 403 ] \
  || fail "a stakeholder opened a dashboard"
[ "$(code -H "Authorization: Bearer ${developer}" "${api}/services/checkout/dashboard?since=$(ago '2 days')")" = 422 ] \
  || fail "a dashboard over more than 24 hours was served"
[ "$(code -H "Authorization: Bearer ${developer}" "${api}/services/no-such-service/dashboard?since=$(ago '15 minutes')")" = 404 ] \
  || fail "an unknown service was served"

echo "G2.1: the slowest of five requests for the last hour stays under ${budget_ms} ms"
hour="${api}/services/checkout/dashboard?since=$(ago '1 hour')"
slowest=0
for _ in 1 2 3 4 5; do
  ms=$(curl -fsS -o /dev/null -w '%{time_total}' -H "Authorization: Bearer ${developer}" "${hour}" \
    | awk '{printf "%d", $1 * 1000}')
  [ "${ms}" -gt "${slowest}" ] && slowest=${ms}
done
echo "slowest dashboard response: ${slowest} ms"
[ "${slowest}" -lt "${budget_ms}" ] || fail "the dashboard took ${slowest} ms, over ${budget_ms} ms"

layout() { # <token> [<panels JSON>]: answer the HTTP status, keeping the body in ${reply}
  if [ $# -eq 1 ]; then
    reply=$(curl -s -H "Authorization: Bearer $1" "${api}/dashboard-layout")
    return
  fi
  status=$(curl -s -o /tmp/layout.$$ -w '%{http_code}' -X PUT -H "Authorization: Bearer $1"     "${json[@]}" -d "{\"panels\":$2}" "${api}/dashboard-layout")
  reply=$(cat /tmp/layout.$$); rm -f /tmp/layout.$$
  echo "${status}"
}
p() { echo "{\"service\":\"$1\",\"metric\":\"$2\"}"; }
latency=$(p checkout latency_p95_ms)
errors=$(p checkout error_rate_percent)
cpu=$(p demo-host cpu_percent)

echo "G2.2: a user adds panels from any service, rearranges and removes them, and the layout persists"
[ "$(layout "${developer}" "[${latency},${cpu}]")" = 200 ] || fail "the panels were not saved: ${reply}"
[ "$(layout "${developer}" "[${cpu},${errors},${latency}]")" = 200 ] || fail "the panels were not rearranged: ${reply}"
layout "${developer}"
[ "${reply}" = "{\"panels\":[${cpu},${errors},${latency}]}" ] || fail "the saved layout came back as ${reply}"
[ "$(layout "${developer}" "[${errors}]")" = 200 ] || fail "a panel could not be removed"
layout "${developer}"
[ "${reply}" = "{\"panels\":[${errors}]}" ] || fail "removing a panel left ${reply}"

echo "G2.2: layouts are per user, and bad panels are refused"
layout "${viewer}"
case "${reply}" in *latency_p95_ms*|*error_rate_percent*) fail "another user's layout leaked: ${reply}" ;; esac
[ "$(layout "${developer}" "[${errors},${errors}]")" = 422 ] || fail "a duplicate panel was saved"
[ "$(layout "${developer}" "[$(p no-such-service cpu_percent)]")" = 422 ] || fail "a panel of an unknown service was saved"
[ "$(code -H "Authorization: Bearer $(token stakeholder)" "${api}/dashboard-layout")" = 403 ]   || fail "a stakeholder opened a dashboard layout"
layout "${developer}"
[ "${reply}" = "{\"panels\":[${errors}]}" ] || fail "a refused save changed the layout to ${reply}"

echo "dashboard: one request serves metrics, markers and logs within budget, logs only to roles that may read them; layouts persist per user"
