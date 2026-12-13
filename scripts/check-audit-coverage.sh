#!/usr/bin/env bash
# G8.3 against the running stack, after the other check scripts have changed every listed entity:
# each incident, status, assignment, rule, on-call and runbook change wrote an audit entry with who
# (the signed-in user), what, when, and before and after. The newest entry of each action is judged,
# so the check speaks for the code now running.
set -euo pipefail

fail() { echo "::error::$1"; exit 1; }
sql() { docker compose exec -T db psql -U postgres -d infrawatch -qtAc "$1"; }

# What G8.3 lists, as the actions that record it. A status change is one of the four moves.
required=(
  incident.raise incident.forward incident.assign incident.severity incident.team_add
  alert_rule.create alert_rule.update alert_rule.delete
  slo.create slo.update slo.delete
  uptime_check.create uptime_check.update uptime_check.delete
  oncall.update
  runbook.submit runbook.approve
)
# Changes to something that existed carry both sides; deletions carry what was removed.
changes='update|forward|regression|reopen|close|assign|severity|escalate'

# The newest entry of each action in G8.3's families (others, such as an access request made
# before sign-in, have no user by design).
newest="SELECT DISTINCT ON (action) action, actor_id, time, detail FROM audit_log
  WHERE action ~ '^(incident|alert_rule|slo|uptime_check|oncall|runbook)\\.'
  ORDER BY action, time DESC"

echo "Every listed change is audited"
missing=""
for action in "${required[@]}"; do
  [ -n "$(sql "SELECT 1 FROM audit_log WHERE action = '${action}' LIMIT 1")" ] || missing+=" ${action}"
done
[ -z "${missing}" ] || fail "no audit entry for:${missing}"

echo "Each names who did it and when"
# Escalation is the worker's, so it alone has no user.
anonymous=$(sql "SELECT string_agg(action, ' ') FROM (${newest}) n
  WHERE (actor_id IS NULL AND action <> 'incident.escalate') OR time IS NULL")
[ -z "${anonymous}" ] || fail "audit entries without a user or a time: ${anonymous}"

echo "Each change records before and after; each deletion what was removed"
unpaired=$(sql "SELECT string_agg(action, ' ') FROM (${newest}) n
  WHERE ((action ~ '\.(${changes})$' AND NOT (detail ? 'from' AND detail ? 'to'))
    OR (action ~ '\.delete$' AND NOT detail ? 'from')
    OR detail = '{}'::jsonb)")
[ -z "${unpaired}" ] || fail "audit entries missing before or after: ${unpaired}"

echo "Audit coverage: OK"
