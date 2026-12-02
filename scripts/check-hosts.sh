#!/usr/bin/env bash
# O2 against the running stack: every agent host is in the fleet with its inventory, health and
# readings; a host that stops reporting turns "down" within its 60 s limit and fires its own
# "Host stopped reporting" draft, and is back to health once it reports again; the health
# limits are read by everyone with telemetry access and changed only by the admin.
set -euo pipefail

api=http://localhost:8000
password=$(grep '^DEMO_USER_PASSWORD=' .env | cut -d= -f2-)
json=(-H 'Content-Type: application/json')

fail() { echo "::error::$1"; exit 1; }
sql() { docker compose exec -T db psql -U postgres -d infrawatch -tAc "$1"; }
token() {
  curl -fsS "${json[@]}" -d "{\"email\":\"$1@infrawatch.local\",\"password\":\"${password}\"}" \
    "${api}/auth/login" | sed -E 's/.*"access_token":"([^"]+)".*/\1/'
}
admin=$(token admin)
developer=$(token developer)
hosts() { curl -fsS -H "Authorization: Bearer ${developer}" "${api}/hosts"; }
status_of() { # <host>: its health in the fleet list
  hosts | python3 -c "import json,sys; print(next((h['status'] for h in json.load(sys.stdin) if h['name'] == '$1'), 'missing'))"
}
wait_for() { # <seconds> <description> <command that succeeds when done>
  local deadline=$(( $(date +%s) + $1 ))
  until eval "$3"; do
    [ "$(date +%s)" -lt "${deadline}" ] || fail "Timed out after $1 s waiting for: $2"
    sleep 3
  done
}

echo "O2: the three agent hosts are in the fleet with inventory, health and readings"
wait_for 60 "three healthy agent hosts" \
  '[ "$(hosts | grep -o "\"name\":\"demo-host-[123]\",\"status\":\"\(ok\|warning\|critical\)\"" | wc -l)" = 3 ]'
detail=$(curl -fsS -H "Authorization: Bearer ${developer}" \
  "${api}/hosts/demo-host-1?since=$(date -u -d '1 minute ago' +%Y-%m-%dT%H:%M:%SZ)")
for field in '"host.cpu.count":"' '"os.type":"linux"' '"cpu_percent":' '"metric":"filesystem_used_percent","attrs":{"mountpoint":"/"}' '"alerts":[' '"logs":['; do
  echo "${detail}" | grep -qF "${field}" || fail "the host detail has no ${field}"
done
echo "${detail}" | grep -q '"mountpoint":"/etc/hosts"' && fail "a single-file bind mount was reported as a disk"

echo "O2: a stopped host turns down within its limit and fires its own draft"
docker compose stop agent-3 >/dev/null
trap 'docker compose start agent-3 >/dev/null' EXIT
stopped=$(date +%s)
wait_for 90 "demo-host-3 to be down" '[ "$(status_of demo-host-3)" = down ]'
echo "demo-host-3 was down after $(( $(date +%s) - stopped )) s (limit 60 s plus one reading)"
[ "$(status_of demo-host-1)" != down ] || fail "a host still reporting was marked down"
wait_for 120 "a host-down draft for demo-host-3" \
  '[ "$(sql "SELECT count(*) FROM alerts a JOIN alert_rules r ON r.id = a.rule_id
            WHERE r.name = '\''Host stopped reporting'\'' AND a.state = '\''draft'\''
            AND a.attrs->>'\''host.name'\'' = '\''demo-host-3'\''")" = 1 ]'
[ "$(sql "SELECT count(*) FROM alerts a JOIN alert_rules r ON r.id = a.rule_id
          WHERE r.name = 'Host stopped reporting' AND a.attrs->>'host.name' IN ('demo-host-1', 'demo-host-2')
          AND a.fired_at >= to_timestamp($stopped)")" = 0 ] \
  || fail "a host that kept reporting fired a host-down draft"

echo "O2: the host recovers once it reports again"
docker compose start agent-3 >/dev/null
wait_for 60 "demo-host-3 to report again" '[ "$(status_of demo-host-3)" != down ]'

echo "O2: health limits are validated, and only the admin changes them"
limits=$(curl -fsS -H "Authorization: Bearer ${developer}" "${api}/host-health")
echo "${limits}" | grep -q '"down_after_seconds":60' || fail "the default down limit is not 60 s"
code() { curl -s -o /dev/null -w '%{http_code}' -X PUT "${json[@]}" "$@" "${api}/host-health"; }
tighter=${limits/\"cpu_percent\":\{\"warning\":80.0/\"cpu_percent\":\{\"warning\":1.0}
[ "$(code -H "Authorization: Bearer ${developer}" -d "${tighter}")" = 403 ] || fail "a developer changed the health limits"
backwards=${limits/\"warning\":80.0,\"critical\":95.0/\"warning\":95.0,\"critical\":80.0}
[ "$(code -H "Authorization: Bearer ${admin}" -d "${backwards}")" = 422 ] || fail "a warning above its critical limit was accepted"
[ "$(code -H "Authorization: Bearer ${admin}" -d "${tighter}")" = 200 ] || fail "the admin could not change the health limits"
[ "$(status_of demo-host-1)" = warning ] || [ "$(status_of demo-host-1)" = critical ] \
  || fail "a CPU warning limit of 1% did not turn a busy host's health to warning"
[ "$(sql "SELECT count(*) FROM audit_log WHERE action = 'host_health.update'")" -ge 1 ] || fail "the change was not audited"
[ "$(code -H "Authorization: Bearer ${admin}" -d "${limits}")" = 200 ] || fail "the limits could not be restored"

echo "O2: server health checks passed"
