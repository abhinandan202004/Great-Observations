#!/usr/bin/env bash
# G2.1 and O3b against the running stack: the prebuilt Host overview's queries answer for a real
# host well inside the page's 2 s budget, and shared dashboards are created, rearranged and kept.
# G2.2: anyone who views telemetry may build a dashboard; only its owner or an Admin changes it,
# and only an Admin changes a prebuilt one. The browser timing is e2e/dashboard.spec.ts.
set -euo pipefail

api=http://localhost:8000
password=$(grep '^DEMO_USER_PASSWORD=' .env | cut -d= -f2-)
json=(-H 'Content-Type: application/json')
budget_ms=1000 # every panel's query one after another; the page asks them all at once

fail() { echo "::error::$1"; exit 1; }
code() { curl -s -o /dev/null -w '%{http_code}' "$@"; }
token() {
  curl -fsS "${json[@]}" -d "{\"email\":\"$1@infrawatch.local\",\"password\":\"${password}\"}" \
    "${api}/auth/login" | sed -E 's/.*"access_token":"([^"]+)".*/\1/'
}
ago() { date -u -d "$1 ago" +%Y-%m-%dT%H:%M:%SZ; }

developer=$(token developer)
viewer=$(token viewer)
admin=$(token admin)
as() { local who=$1; shift; curl -s -H "Authorization: Bearer ${who}" "$@"; }
run=$(date +%s)
made=()
cleanup() {
  for id in "${made[@]}"; do as "${admin}" -X DELETE "${api}/dashboards/${id}" >/dev/null || true; done
  rm -f "${answer:-}"
}
trap cleanup EXIT

echo "G2.1: the prebuilt dashboards are listed, and Host overview's queries answer for demo-host-1"
list=$(as "${developer}" "${api}/dashboards")
for title in "Host overview" "Fleet" "Service overview"; do
  echo "${list}" | grep -q "\"title\":\"${title}\",\"owner\":null,\"can_edit\":false" \
    || fail "${title} is not listed as a prebuilt dashboard a developer may not edit"
done
host=$(echo "${list}" | sed -E 's/.*"id":"([^"]+)","title":"Host overview".*/\1/')
as "${developer}" "${api}/dashboards/${host}" | grep -q '"f":"host.name=$host"' \
  || fail "Host overview does not filter on \$host"

started=$(date +%s%N)
for metric in cpu_percent memory_percent disk_percent cpu_percent memory_percent load1 \
  net_recv_bytes_per_s net_sent_bytes_per_s; do
  as "${developer}" -G "${api}/query/metrics" --data-urlencode service=demo-host \
    --data-urlencode "metric=${metric}" --data-urlencode "from=$(ago '1 hour')" \
    --data-urlencode "to=$(ago '0 seconds')" --data-urlencode match=host.name=demo-host-1 \
    | grep -q '"points":\[{"time"' || fail "Host overview's ${metric} has no points for demo-host-1"
done
took=$(( ($(date +%s%N) - started) / 1000000 ))
echo "Host overview's eight queries, one after another: ${took} ms"
[ "${took}" -lt "${budget_ms}" ] || fail "Host overview's queries took ${took} ms, over ${budget_ms} ms"

panel() { echo "{\"title\":\"$1\",\"kind\":\"line\",\"queries\":[{\"s\":\"demo-host\",\"m\":\"$1\"}]}"; }
body() { echo "{\"title\":\"$1\",\"panels\":[$2]}"; }
# save runs inside $(...), a subshell, so the body goes to a file the script itself can read.
answer=$(mktemp)
reply() { cat "${answer}"; }
save() { # <token> <method> <path> <body>: answer the status; reply prints the body
  curl -s -o "${answer}" -w '%{http_code}' -X "$2" -H "Authorization: Bearer $1" \
    "${json[@]}" -d "$4" "${api}$3"
}
mine="check-dashboard ${run}"
cpu=$(panel cpu_percent)
memory=$(panel memory_percent)

echo "G2.2: a developer builds a dashboard, rearranges it, and the order is kept"
[ "$(save "${developer}" POST /dashboards "$(body "${mine}" "${cpu},${memory}")")" = 201 ] \
  || fail "the dashboard was not created: $(reply)"
id=$(reply | sed -E 's/^\{"id":"([^"]+)".*/\1/')
made+=("${id}")
[ "$(save "${developer}" PUT "/dashboards/${id}" "$(body "${mine}" "${memory},${cpu}")")" = 200 ] \
  || fail "the panels were not rearranged: $(reply)"
as "${viewer}" "${api}/dashboards/${id}" \
  | grep -q '"can_edit":false,.*"panels":\[{"title":"memory_percent".*{"title":"cpu_percent"' \
  || fail "the rearranged order was not kept, or a viewer was offered to edit it"

echo "G2.2: only the owner or an Admin changes it, and bad dashboards are refused"
[ "$(save "${viewer}" PUT "/dashboards/${id}" "$(body "${mine}" "${cpu}")")" = 403 ] \
  || fail "a viewer changed someone else's dashboard"
[ "$(save "${developer}" PUT "/dashboards/${host}" "$(body "Host overview" "${cpu}")")" = 403 ] \
  || fail "a developer changed a prebuilt dashboard"
[ "$(save "${admin}" PUT "/dashboards/${id}" "$(body "${mine}" "${cpu}")")" = 200 ] \
  || fail "an Admin could not change a dashboard: $(reply)"
[ "$(save "${developer}" POST /dashboards "$(body "${mine}" "${cpu}")")" = 409 ] \
  || fail "a second dashboard took the same title"
[ "$(save "${developer}" POST /dashboards "$(body "bad ${run}" '{"title":"x","kind":"pie","queries":[]}')")" = 422 ] \
  || fail "a malformed panel was saved"
[ "$(code -H "Authorization: Bearer $(token stakeholder)" "${api}/dashboards")" = 403 ] \
  || fail "a stakeholder listed dashboards"
[ "$(code -X DELETE -H "Authorization: Bearer ${viewer}" "${api}/dashboards/${id}")" = 403 ] \
  || fail "a viewer deleted someone else's dashboard"
[ "$(code -X DELETE -H "Authorization: Bearer ${developer}" "${api}/dashboards/${id}")" = 204 ] \
  || fail "the owner could not delete their dashboard"

echo "dashboard: prebuilt dashboards answer within budget; shared dashboards keep their order and their owner's say"
