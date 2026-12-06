#!/usr/bin/env bash
# O3 against the running stack: /query/metrics groups the agent fleet by host, filters by a
# label, works out per-second rates from counters, reads long ranges from the rollups in about
# 300 points, and refuses what it cannot serve; /query/labels lists the hosts.
set -euo pipefail

api=http://localhost:8000
password=$(grep '^DEMO_USER_PASSWORD=' .env | cut -d= -f2-)

fail() { echo "::error::$1"; exit 1; }
token=$(curl -fsS -H 'Content-Type: application/json' \
  -d "{\"email\":\"developer@infrawatch.local\",\"password\":\"${password}\"}" \
  "${api}/auth/login" | sed -E 's/.*"access_token":"([^"]+)".*/\1/')
ago() { date -u -d "$1 ago" +%Y-%m-%dT%H:%M:%SZ; }
query() { curl -sS -G -H "Authorization: Bearer ${token}" "${api}/query/$1" "${@:2}"; }
code() { curl -sS -G -o /dev/null -w '%{http_code}' -H "Authorization: Bearer ${token}" "${api}/query/$1" "${@:2}"; }
py() { python3 -c "import json, sys; d = json.load(sys.stdin); $1"; }

echo "O3: labels list the agent hosts"
query labels -d service=demo-host -d metric=cpu_percent \
  | py 'assert {"demo-host-1", "demo-host-2", "demo-host-3"} <= set(d["host.name"]), d' \
  || fail "the cpu_percent labels do not list the three agent hosts"

echo "O3: grouped by host there is one series per host, filtered there is one"
query metrics -d service=demo-host -d metric=cpu_percent -d "from=$(ago '15 minutes')" \
  -d group_by=host.name \
  | py 'names = sorted(s["labels"]["host.name"] for s in d); assert {"demo-host-1", "demo-host-2", "demo-host-3"} <= set(names), names; assert all(len(s["points"]) > 20 for s in d), d' \
  || fail "grouping by host.name did not give a series per host"
query metrics -d service=demo-host -d metric=cpu_percent -d "from=$(ago '15 minutes')" \
  -d agg=p95 -d match=host.name=demo-host-2 \
  | py 'assert len(d) == 1 and d[0]["points"] and all(0 <= p["value"] <= 100 for p in d[0]["points"]), d' \
  || fail "a p95 filtered to one host did not give one series of percentages"

echo "O3: a counter's rate is per second (uptime grows one second a second)"
query metrics -d service=demo-host -d metric=uptime_seconds -d "from=$(ago '10 minutes')" \
  -d rate=true -d match=host.name=demo-host-1 -d step=60 \
  | py 'v = d[0]["points"][-1]["value"]; assert 0.9 <= v <= 1.1, v' \
  || fail "the rate of uptime_seconds is not about 1 per second"

echo "O3: long ranges come from the rollups in about 300 points"
for range in '7 days' '30 days'; do
  query metrics -d service=demo-host -d metric=memory_percent -d "from=$(ago "${range}")" -d agg=max \
    | py 'assert d and all(len(s["points"]) <= 300 for s in d), [len(s["points"]) for s in d]' \
    || fail "a ${range} query did not come back in at most 300 points"
done

echo "O3: what it cannot serve is refused with a reason"
[ "$(code metrics -d service=demo-host -d metric=cpu_percent -d "from=$(ago '2 days')" -d agg=p95)" = 422 ] \
  || fail "a p95 over two days was not refused"
[ "$(code metrics -d service=demo-host -d metric=cpu_percent -d "from=$(ago '7 days')" -d step=5)" = 422 ] \
  || fail "a 5 s step over a week was not refused"
[ "$(code metrics -d service=demo-host -d metric=cpu_percent -d "from=$(ago '1 hour')" -d match=nokey)" = 422 ] \
  || fail "a filter without = was not refused"
[ "$(code metrics -d service=no-such-service -d metric=cpu_percent -d "from=$(ago '1 hour')")" = 404 ] \
  || fail "an unknown service was not a 404"
[ "$(curl -sS -G -o /dev/null -w '%{http_code}' "${api}/query/labels" -d service=demo-host -d metric=cpu_percent)" = 401 ] \
  || fail "the query API answered without a sign-in"

echo "O3: metric queries passed"
