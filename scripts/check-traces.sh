#!/usr/bin/env bash
# O5 against the running stack: the demo app's checkouts arrive as four-span traces across
# checkout and payments, their log lines name the trace, an error burst is found by errors=true,
# and a stakeholder may not read traces.
set -euo pipefail

api=http://localhost:8000
password=$(grep '^DEMO_USER_PASSWORD=' .env | cut -d= -f2-)

fail() { echo "::error::$1"; exit 1; }
fault() { docker compose exec -T demo-app python -m infrawatch_demo_app.fault "$@" >/dev/null; }
token() {
  curl -fsS -H 'Content-Type: application/json' \
    -d "{\"email\":\"$1@infrawatch.local\",\"password\":\"${password}\"}" \
    "${api}/auth/login" | sed -E 's/.*"access_token":"([^"]+)".*/\1/'
}
developer=$(token developer)
since() { date -u -d "$1 ago" +%Y-%m-%dT%H:%M:%SZ; }
get() { # <path> [curl args]: GET as the developer
  curl -fsS -G -H "Authorization: Bearer ${developer}" "${api}$1" "${@:2}"
}
first_trace() { sed -nE 's/^\[\{"trace_id":"([0-9a-f]{32})".*/\1/p'; }

echo "O5: a checkout is one trace of four spans across checkout and payments"
for _ in $(seq 30); do
  id=$(get /traces --data-urlencode "since=$(since '2 minutes')" --data-urlencode service=checkout \
    --data-urlencode operation='POST /checkout' --data-urlencode limit=1 | first_trace)
  [ -n "${id}" ] && break
  sleep 2
done
[ -n "${id:-}" ] || fail "no checkout trace arrived within a minute"
trace=$(get "/traces/${id}")
for span in '"service":"checkout","name":"POST /checkout","kind":"server"' \
  '"service":"checkout","name":"POST /pay","kind":"client"' \
  '"service":"payments","name":"POST /pay","kind":"server"' \
  '"service":"payments","name":"SELECT cards","kind":"client"'; do
  echo "${trace}" | grep -q "${span}" || fail "trace ${id} has no span ${span}"
done
echo "${trace}" | grep -q "\"logs\":\[{[^]]*\"trace_id\":\"${id}\"" \
  || fail "the checkout's log line does not name trace ${id}"

echo "O5: an error burst is found with errors=true"
fault stop || true
fault error-burst --minutes 1
burst=$(since '5 seconds')
for _ in $(seq 30); do
  found=$(get /traces --data-urlencode "since=${burst}" --data-urlencode errors=true \
    --data-urlencode service=payments --data-urlencode limit=1 | first_trace)
  [ -n "${found}" ] && break
  sleep 2
done
fault stop
[ -n "${found:-}" ] || fail "no error trace was found during the error burst"
get "/traces/${found}" | grep -q '"status":"error","status_message":"payment-gateway returned an error"' \
  || fail "the error trace's spans do not carry the error"

echo "O5: the services answer with their figures, and the map draws who calls whom"
recent=$(since '5 minutes')
apm=$(get /apm/services --data-urlencode "since=${recent}")
for service in checkout payments; do
  echo "${apm}" | grep -qE "\"name\":\"${service}\",\"requests\":[1-9][0-9]*,.*\"p95_ms\":[1-9]" \
    || fail "/apm/services has no requests or p95 for ${service}: ${apm}"
done
get /apm/services/payments --data-urlencode "since=${recent}" | grep -q '"operations":\[{"name":"POST /pay"' \
  || fail "payments does not list its POST /pay operation"
map=$(get /apm/map --data-urlencode "since=${recent}")
echo "${map}" | grep -q '"source":"checkout","target":"payments"' || fail "the map has no checkout to payments edge: ${map}"
echo "${map}" | grep -q '"source":"payments","target":"postgresql"' || fail "the map has no payments to postgresql edge: ${map}"
echo "${map}" | grep -q '"name":"postgresql","kind":"database"' || fail "the map has no postgresql database node"

echo "O5: a stakeholder may not read traces or service figures"
stakeholder=$(token stakeholder)
for path in /traces /apm/services /apm/map; do
  [ "$(curl -s -o /dev/null -w '%{http_code}' -H "Authorization: Bearer ${stakeholder}" \
    "${api}${path}?since=${recent}")" = 403 ] || fail "a stakeholder read ${path}"
done

echo "traces: checkouts are traced across services, linked to their logs, errors found, and mapped"
