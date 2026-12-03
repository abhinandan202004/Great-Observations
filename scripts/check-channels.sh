#!/usr/bin/env bash
# O6a against the running stack: a P1 alert posts to its team's Slack and Teams channels as it
# fires, a P3 alert posts nothing, a failing webhook is retried with its error shown, and only an
# Admin manages channels. Needs the api started with WEBHOOK_ALLOW_HOSTS=hook-sink.
set -euo pipefail

api=http://localhost:8000
password=$(grep '^DEMO_USER_PASSWORD=' .env | cut -d= -f2-)
json=(-H 'Content-Type: application/json')

fail() { echo "::error::$1"; exit 1; }
sql() { docker compose exec -T db psql -U postgres -d infrawatch -qtAc "$1"; }
code() { curl -s -o /dev/null -w '%{http_code}' "$@"; }
token() {
  curl -fsS "${json[@]}" -d "{\"email\":\"$1@infrawatch.local\",\"password\":\"${password}\"}" \
    "${api}/auth/login" | sed -E 's/.*"access_token":"([^"]+)".*/\1/'
}
received() { docker logs hook-sink 2>/dev/null | grep -c "$1" || true; }
wait_for_post() { # <seconds> <path> <count>
  for _ in $(seq "$1"); do
    [ "$(received "$2")" -ge "$3" ] && return 0
    sleep 1
  done
  fail "timed out after $1 s waiting for ${3} post(s) to $2"
}

admin=$(token admin)
developer=$(token developer)
as_admin=(-H "Authorization: Bearer ${admin}" "${json[@]}")
run=$(date +%s)

# A throwaway sink on the compose network: it prints each path and body, and answers 500 on /down.
docker rm -f hook-sink >/dev/null 2>&1 || true
docker run -d --name hook-sink --network infrawatch_default python:3.12-slim python -u -c '
from http.server import BaseHTTPRequestHandler, HTTPServer
class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"])).decode()
        print(self.path, body, flush=True)
        self.send_response(500 if self.path == "/down" else 200)
        self.send_header("Content-Length", "0"); self.end_headers()
HTTPServer(("", 9000), H).serve_forever()' >/dev/null

team=$(sql "SELECT team_id FROM services WHERE name = 'demo-host'")
rules=()
cleanup() {
  for rule in "${rules[@]}"; do sql "UPDATE alert_rules SET enabled = false WHERE id = '${rule}'" || true; done
  sql "DELETE FROM notification_channels WHERE name LIKE 'check-channels %'" >/dev/null || true
  docker rm -f hook-sink >/dev/null 2>&1 || true
}
trap cleanup EXIT

add() { # <name> <kind> <url>
  curl -fsS "${as_admin[@]}" -d "{\"team_id\":\"${team}\",\"name\":\"check-channels $1 ${run}\",\"kind\":\"$2\",\"url\":\"$3\"}" \
    "${api}/notification-channels" | sed -E 's/^\{"id":"([^"]+)".*/\1/'
}

echo "Only an Admin manages channels, and only the chat services' own URLs are accepted"
[ "$(code -H "Authorization: Bearer ${developer}" "${api}/notification-channels")" = 403 ] \
  || fail "a developer listed channels"
[ "$(code "${as_admin[@]}" -d "{\"team_id\":\"${team}\",\"name\":\"x\",\"kind\":\"slack\",\"url\":\"http://169.254.169.254/\"}" \
  "${api}/notification-channels")" = 422 ] || fail "an internal URL was accepted"

slack=$(add slack slack "http://hook-sink:9000/slack")
add teams teams "http://hook-sink:9000/teams" >/dev/null
curl -fsS "${as_admin[@]}" "${api}/notification-channels" | grep -q '"url":"http://hook-sink/…lack"' \
  || fail "the channel list does not mask the URL"
curl -fsS "${as_admin[@]}" "${api}/notification-channels" | grep -q '9000/slack' \
  && fail "the channel list shows the full URL"

echo "Send test reaches the channel"
curl -fsS "${as_admin[@]}" -X POST "${api}/notification-channels/${slack}/test" >/dev/null
wait_for_post 30 "/slack.*Test from InfraWatch" 1

echo "A P1 alert posts to both channels as it fires"
rule() { # <severity>
  sql "INSERT INTO alert_rules (name, service_id, metric, comparator, threshold, duration_seconds,
    severity) SELECT 'check-channels $1 ${run}', id, 'cpu_percent', 'above', -1, 0, '$1'
    FROM services WHERE name = 'demo-host' RETURNING id"
}
rules+=("$(rule P1)")
wait_for_post 60 "/slack.*P1 alert: check-channels P1 ${run}" 1
wait_for_post 30 "/teams.*P1 alert: check-channels P1 ${run}" 1
# Postgres jsonb reorders keys, so the card's type is checked apart from its title.
teams=$(docker logs hook-sink 2>/dev/null | grep "/teams.*P1 alert: check-channels P1 ${run}")
echo "${teams}" | grep -q '"type": "AdaptiveCard"' || fail "the Teams post is not an Adaptive Card"

echo "A P3 alert posts nothing"
rules+=("$(rule P3)")
for _ in $(seq 60); do
  [ "$(sql "SELECT count(*) FROM alerts WHERE rule_id = '${rules[1]}'")" -gt 0 ] && break
  sleep 1
done
sleep 10 # a delivery pass after the P3 alert fired
[ "$(received "P3 alert")" = 0 ] || fail "a P3 alert was posted"

echo "A failing webhook is retried, and its error shown"
down=$(add down slack "http://hook-sink:9000/down")
curl -fsS "${as_admin[@]}" -X POST "${api}/notification-channels/${down}/test" >/dev/null
wait_for_post 30 "/down" 1
sleep 3
[ "$(sql "SELECT next_attempt_at > now() AND attempts = 1 AND sent_at IS NULL FROM outbox
  WHERE channel_id = '${down}'")" = t ] || fail "the failed post was not scheduled for a retry"
curl -fsS "${as_admin[@]}" "${api}/notification-channels" | grep -q '"last_error":"HTTP Error 500' \
  || fail "the channel list does not show the failure"

echo "Channels: OK"
