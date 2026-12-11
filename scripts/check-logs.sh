#!/usr/bin/env bash
# O4 against the running stack: OTLP log lines are found by attribute, trace id and text, the
# volume histogram and the facets count them, paging back repeats no line, tailing returns only
# newer lines, and a viewer may not read logs.
set -euo pipefail

api=http://localhost:8000
key=$(grep "^AGENT_INGEST_KEY=" .env | cut -d= -f2-)
password=$(grep '^DEMO_USER_PASSWORD=' .env | cut -d= -f2-)
run=$(date +%s)
service="logs-check-${run}"
trace=$(printf '%032x' "${run}")
since=$(date -u -d '10 minutes ago' +%Y-%m-%dT%H:%M:%SZ)

fail() { echo "::error::$1"; exit 1; }
token() {
  curl -fsS -H 'Content-Type: application/json' \
    -d "{\"email\":\"$1@infrawatch.local\",\"password\":\"${password}\"}" \
    "${api}/auth/login" | sed -E 's/.*"access_token":"([^"]+)".*/\1/'
}
developer=$(token developer)
get() { # <path and query>
  curl -fsS -G -H "Authorization: Bearer ${developer}" "${api}$1" --data-urlencode "since=${since}" \
    --data-urlencode "service=${service}" "${@:2}"
}
nanos() { echo "$(( $(date +%s) - $1 ))000000000"; }
record() { # <seconds ago> <message> <region> [severity number, 9 info by default]
  echo "{\"timeUnixNano\":\"$(nanos "$1")\",\"severityNumber\":${4:-9},\"body\":{\"stringValue\":\"$2\"},
    \"traceId\":\"${trace}\",\"spanId\":\"00000000000000a1\",
    \"attributes\":[{\"key\":\"region\",\"value\":{\"stringValue\":\"$3\"}}]}"
}
send() { # <records, comma separated>
  [ "$(curl -s -o /dev/null -w '%{http_code}' -X POST "${api}/v1/logs" \
    -H "Authorization: Bearer ${key}" -H 'Content-Type: application/json' \
    -d "{\"resourceLogs\":[{\"resource\":{\"attributes\":[
      {\"key\":\"service.name\",\"value\":{\"stringValue\":\"${service}\"}},
      {\"key\":\"host.name\",\"value\":{\"stringValue\":\"logs-${run}\"}}]},
      \"scopeLogs\":[{\"logRecords\":[$1]}]}]}")" = 200 ] || fail "OTLP logs were refused"
}
ids() { grep -o '"id":"[^"]*"' | cut -d'"' -f4; }

echo "O4: five lines are found by attribute, trace id and text"
send "$(record 50 "first ${run}" eu),$(record 40 "second ${run}" eu),$(record 30 "third ${run}" us),$(record 20 "fourth ${run}" eu 17),$(record 10 "fifth ${run}" eu)"
[ "$(get /logs --data-urlencode match=region=eu | ids | wc -l)" = 4 ] || fail "match=region=eu did not find the four eu lines"
[ "$(get /logs --data-urlencode "q=${trace}" | ids | wc -l)" = 5 ] || fail "the trace id did not find its lines"
get /logs --data-urlencode "q=fourth" | grep -q '"level":"error".*"attrs":{[^}]*"region":"eu"' \
  || fail "the text search did not return the line with its level and attributes"

echo "O4: the histogram and the facets count the same lines"
get /logs/histogram | grep -q '"labels":{"level":"error"}' || fail "the histogram has no error series"
facets=$(get /logs/facets)
echo "${facets}" | grep -q '"sampled":5' || fail "the facets did not count the five lines: ${facets}"
echo "${facets}" | grep -q '"region":\[{"value":"eu","count":4},{"value":"us","count":1}\]' \
  || fail "the region facet is wrong: ${facets}"

echo "O4: paging back repeats no line, and tailing returns only newer ones"
first=$(get /logs --data-urlencode limit=2)
cursor() { echo "$1" | sed -E "s/.*\"id\":\"([^\"]+)\",\"time\":\"([^\"]+)\".*/\2,\1/"; }
older=$(get /logs --data-urlencode limit=10 --data-urlencode "before=$(cursor "${first}")")
[ "$( (echo "${first}"; echo "${older}") | ids | sort | uniq | wc -l)" = 5 ] \
  || fail "the pages do not hold the five lines exactly once"
newest=$(echo "${first}" | sed -E 's/^\[\{"id":"([^"]+)","time":"([^"]+)".*/\2,\1/')
[ "$(get /logs --data-urlencode "after=${newest}" | ids | wc -l)" = 0 ] || fail "after the newest line, lines came back"
send "$(record 0 "sixth ${run}" eu)"
get /logs --data-urlencode "after=${newest}" | grep -q "\"message\":\"sixth ${run}\"" \
  || fail "tailing did not return the new line"

echo "O4: a viewer may not read logs, their histogram or their facets"
viewer=$(token viewer)
for path in /logs /logs/histogram /logs/facets; do
  [ "$(curl -s -o /dev/null -w '%{http_code}' -H "Authorization: Bearer ${viewer}" "${api}${path}?since=${since}")" = 403 ] \
    || fail "a viewer read ${path}"
done

echo "logs: lines are found, counted, paged and tailed"
