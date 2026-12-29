#!/usr/bin/env bash
# The AI layer against the running stack. M11: past incidents import with a per-row report and
# no duplicates (G6.9); approved runbooks are embedded within 30 s (G5.6); a new incident lists
# similar earlier ones with a score and their root cause (G6.1), to detail roles only. M12: ranked
# causes whose evidence resolves (G6.2), shadow mode and its gate (G6.4), feedback (G6.5), and an
# unreachable model leaving the workflow untouched (G6.8, with the claude provider forced on). M13:
# runbook and update drafts are personal and never saved or sent by themselves, an update is sent by
# Comms to the stakeholders (G6.6), and an AI threshold waits for an Admin (G2.5).
set -euo pipefail

api=http://localhost:8000
password=$(grep '^DEMO_USER_PASSWORD=' .env | cut -d= -f2-)
json=(-H 'Content-Type: application/json')
run=$(date +%s)

fail() { echo "::error::$1"; exit 1; }
sql() { docker compose exec -T db psql -U postgres -d infrawatch -qtAc "$1"; }
code() { curl -s -o /dev/null -w '%{http_code}' "$@"; }
token() {
  curl -fsS "${json[@]}" -d "{\"email\":\"$1@infrawatch.local\",\"password\":\"${password}\"}" \
    "${api}/auth/login" | sed -E 's/.*"access_token":"([^"]+)".*/\1/'
}
field() { sed -E "s/.*\"$1\":\"?([^\",}]*)\"?.*/\1/"; }
as_support=(-H "Authorization: Bearer $(token support)" "${json[@]}")
as_viewer=(-H "Authorization: Bearer $(token viewer)" "${json[@]}")
import() { docker compose exec -T api python -m infrawatch_api.importer - --as "$1" 2>&1; }

row() { # <ref> <service> <title> <category> <root cause>
  echo "{\"ref\":\"check-ai-${run}-$1\",\"title\":\"$3\",\"impact\":\"Customers affected\",
    \"description\":\"$3, seen in the check run ${run}\",\"severity\":\"P3\",\"service\":\"$2\",
    \"raised_at\":\"2026-01-05T09:00:00Z\",\"closed_at\":\"2026-01-05T11:00:00Z\",
    \"timeline\":\"09:00 alert; 10:30 fixed\",\"root_cause_category\":\"$4\",\"root_cause\":\"$5\",
    \"contributing_factors\":\"No alert on it\",\"remediation\":\"Fix and alert on it\",
    \"workaround\":\"Restart\"}"
}
batch="[$(row pay checkout 'Payment provider timeouts at checkout' dependency_or_third_party \
  'The payment provider timed out under load'),
$(row disk demo-host 'Database disk full' capacity_or_infrastructure 'Log growth filled the disk'),
$(row ghost no-such-service 'Unknown service' data 'Bad row'),
$(row empty checkout 'Empty cause' data ' ')]"

echo "G6.9: an import reports each row, refuses bad ones, and never stores one twice"
refused=$(import support@infrawatch.local <<< "${batch}" || true)
echo "${refused}" | grep -q "is not an Admin" || fail "a non-Admin could import"
report=$(import admin@infrawatch.local <<< "${batch}")
echo "${report}" | tail -1
echo "${report}" | grep -q "^2 accepted, 2 rejected.$" || fail "expected 2 accepted, 2 rejected"
echo "${report}" | grep -q "unknown service 'no-such-service'" || fail "unknown service not reported"
echo "${report}" | grep -q "empty: root_cause" || fail "empty root cause not reported"
again=$(import admin@infrawatch.local <<< "${batch}")
echo "${again}" | grep -q "^0 accepted, 4 rejected.$" || fail "a second import stored rows again"
[ "$(echo "${again}" | grep -c "already imported")" = 2 ] || fail "duplicates not reported"
[ "$(sql "SELECT count(*) FROM audit_log WHERE action = 'incident.import'
  AND detail->>'ref' LIKE 'check-ai-${run}-%'")" = 2 ] || fail "imports were not audited"
[ "$(code "${as_support[@]}" "${api}/incidents")" = 200 ] || fail "the incidents list fails after an import"

echo "G5.6: approved runbooks are embedded within 30 s"
for _ in $(seq 60); do
  [ "$(sql "SELECT count(*) FROM embeddings e JOIN incidents i ON i.id = e.incident_id
    WHERE i.import_ref LIKE 'check-ai-${run}-%' AND e.version_id IS NOT NULL")" = 2 ] && break
  sleep 1
done
# From the import's commit (its audit time) to the runbook's vector, as the database saw them.
lag=$(sql "SELECT coalesce(round(max(extract(epoch FROM e.created_at - a.time))), 999)
  FROM audit_log a JOIN embeddings e ON e.incident_id = a.target_id::uuid
  AND e.version_id IS NOT NULL WHERE a.action = 'incident.import'
  AND a.detail->>'ref' LIKE 'check-ai-${run}-%'")
echo "Runbooks embedded ${lag} s after their approval"
[ "${lag}" -le 30 ] || fail "imported runbooks were not embedded within 30 s"
waiting=$(sql "SELECT count(*) FROM runbook_versions v WHERE EXISTS (SELECT 1 FROM runbook_reviews r
  WHERE r.version_id = v.id AND r.decision = 'approved') AND NOT EXISTS (SELECT 1 FROM embeddings e
  WHERE e.version_id = v.id)")
[ "${waiting}" = 0 ] || fail "${waiting} approved runbook versions have no embedding"

echo "G6.1: a new incident lists similar earlier ones with a score and root cause"
incident=$(curl -fsS "${as_support[@]}" -d "{\"title\":\"Checkout payments time out at the provider\",
  \"impact\":\"Some orders fail\",\"description\":\"Calls to the payment provider time out (${run})\",
  \"severity\":\"P4\",\"service\":\"checkout\"}" "${api}/incidents" | sed -E 's/^\{"id":"([^"]+)".*/\1/')
for _ in $(seq 30); do
  similar=$(curl -fsS "${as_support[@]}" "${api}/incidents/${incident}/similar")
  case "${similar}" in *'"ready":true'*) break ;; esac
  sleep 1
done
case "${similar}" in *'"ready":true'*) ;; *) fail "the incident was not embedded within 30 s" ;; esac
top=$(echo "${similar}" | sed -E 's/.*"incidents":\[\{([^}]*)\}.*/\1/')
echo "Closest: ${top}"
case "${top}" in *'"category":"dependency_or_third_party"'*) ;; *) fail "the closest is not the payment provider incident" ;; esac
score=$(echo "${top}" | field score)
awk -v s="${score}" 'BEGIN { exit !(s > 0.6 && s <= 1) }' || fail "score ${score} is out of range"
[ "$(code "${as_viewer[@]}" "${api}/incidents/${incident}/similar")" = 403 ] \
  || fail "a viewer saw similar incidents"
[ "$(code "${as_support[@]}" "${api}/incidents/00000000-0000-0000-0000-000000000000/similar")" = 404 ] \
  || fail "an unknown incident did not 404"

as_admin=(-H "Authorization: Bearer $(token admin)" "${json[@]}")
# The checks below switch suggestions on to test feedback; whatever happens, switch them off.
trap 'sql "UPDATE ai_settings SET mode = '"'"'shadow'"'"'" >/dev/null || true' EXIT
curl -fsS -X PUT "${as_admin[@]}" -d '{"mode":"shadow"}' "${api}/ai-settings" > /dev/null

rca_of() { # <incident id> <state wanted>: the analysis, as an Admin sees it, once it is in that state
  local found=""
  for _ in $(seq 60); do
    found=$(curl -fsS "${as_admin[@]}" "${api}/incidents/$1/rca")
    case "${found}" in *"\"state\":\"$2\""*) echo "${found}"; return ;; esac
    sleep 1
  done
  fail "no ${2} analysis for incident $1 within 60 s: ${found}"
}

echo "G6.2: the incident gets ranked causes whose evidence ids all resolve"
rca=$(rca_of "${incident}" ready)
first=$(echo "${rca}" | sed -E 's/.*"causes":\[\{"category":"([a-z_]+)".*/\1/')
ranked=$(echo "${rca}" | grep -o '"category":"[a-z_]*","confidence"' | cut -d'"' -f4 | paste -sd' ')
echo "Ranked: ${ranked}"
# Earlier checks may have injected a deploy into the same window, so it need not come first.
case " ${ranked} " in *" dependency_or_third_party "*) ;;
  *) fail "the payment provider cause is not in the top three" ;; esac
cited=$(sql "SELECT count(*) FROM predictions p, jsonb_array_elements(p.output->'causes') c,
  jsonb_array_elements_text(c->'evidence') ev WHERE p.incident_id = '${incident}'")
dangling=$(sql "SELECT count(*) FROM predictions p, jsonb_array_elements(p.output->'causes') c,
  jsonb_array_elements_text(c->'evidence') ev WHERE p.incident_id = '${incident}'
  AND NOT EXISTS (SELECT 1 FROM jsonb_array_elements(p.evidence) e WHERE e->>'id' = ev)")
[ "${cited}" -gt 0 ] && [ "${dangling}" = 0 ] || fail "causes cite ${dangling} of ${cited} missing ids"
prediction=$(echo "${rca}" | field prediction_id)

echo "G6.4: in shadow mode only Admins see suggestions, and live waits for the accuracy gate"
case "${rca}" in *'"shadow":true'*) ;; *) fail "an Admin's view is not marked as shadow" ;; esac
case "$(curl -fsS "${as_support[@]}" "${api}/incidents/${incident}/rca")" in
  '{"state":"shadow"'*) ;; *) fail "a non-Admin saw a suggestion in shadow mode" ;; esac
[ "$(code "${as_viewer[@]}" "${api}/incidents/${incident}/rca")" = 403 ] || fail "a viewer saw RCA"
[ "$(code "${as_support[@]}" "${api}/ai-settings")" = 403 ] || fail "a non-Admin saw the scoreboard"
board=$(curl -fsS "${as_admin[@]}" "${api}/ai-settings")
echo "Scoreboard: $(echo "${board}" | sed -E 's/.*"providers":\[(\{[^}]*\}).*/\1/')"
case "${board}" in
  *'"live_allowed":false'*)
    [ "$(code -X PUT "${as_admin[@]}" -d '{"mode":"live"}' "${api}/ai-settings")" = 409 ] \
      || fail "live mode was allowed below the accuracy gate" ;;
esac

echo "G6.5: feedback is one vote per person and cause, changeable, tied to the prediction"
vote() { code -X PUT "${as_support[@]}" -d "{\"prediction_id\":\"${prediction}\",
  \"category\":\"$1\",\"vote\":\"$2\",\"comment\":\"check ${run}\"}" \
  "${api}/incidents/${incident}/rca/feedback"; }
[ "$(vote "${first}" up)" = 409 ] || fail "feedback was taken in shadow mode"
sql "UPDATE ai_settings SET mode = 'live'" > /dev/null  # set up directly: the gate is tested above
[ "$(vote "${first}" up)" = 204 ] || fail "feedback was refused"
[ "$(vote "${first}" down)" = 204 ] || fail "a vote could not be changed"
[ "$(vote security up)" = 422 ] || fail "feedback on a cause not suggested was taken"
[ "$(sql "SELECT string_agg(vote, ',') FROM prediction_feedback WHERE prediction_id = '${prediction}'")" = down ] \
  || fail "the changed vote was not stored once"
case "$(curl -fsS "${as_support[@]}" "${api}/incidents/${incident}/rca")" in
  *'"my_vote":"down"'*) ;; *) fail "the voter does not see their vote" ;; esac
sql "UPDATE ai_settings SET mode = 'shadow'" > /dev/null

echo "G6.8: with the model unreachable, the incident workflow carries on and the panel says so"
LLM_PROVIDER=claude ANTHROPIC_BASE_URL=http://127.0.0.1:9 ANTHROPIC_API_KEY=unreachable \
  docker compose up -d --no-build --wait worker > /dev/null 2>&1
restore() { docker compose up -d --no-build --wait worker > /dev/null 2>&1; }
degraded=$(curl -fsS "${as_support[@]}" -d "{\"title\":\"Checkout fails while the model is down\",
  \"impact\":\"Some orders fail\",\"description\":\"Degraded check (${run})\",\"severity\":\"P4\",
  \"service\":\"checkout\"}" "${api}/incidents" | sed -E 's/^\{"id":"([^"]+)".*/\1/')
moved=$(code "${as_support[@]}" -d '{"status":"acknowledged"}' "${api}/incidents/${degraded}/status")
[ "${moved}" = 200 ] || { restore; fail "the incident could not move while the model was down"; }
outcome=$(rca_of "${degraded}" unavailable) || { restore; echo "${outcome}"; exit 1; }
restore
echo "Panel: $(echo "${outcome}" | cut -c1-60)"
echo "Stored error: $(sql "SELECT error FROM predictions WHERE incident_id = '${degraded}'")"

as_developer=(-H "Authorization: Bearer $(token developer)" "${json[@]}") # Payments lead
as_commander=(-H "Authorization: Bearer $(token commander)" "${json[@]}")
as_comms=(-H "Authorization: Bearer $(token comms)" "${json[@]}")
as_stakeholder=(-H "Authorization: Bearer $(token stakeholder)" "${json[@]}")

answered() { # <who array name> <url>: the request once the worker has answered it
  local -n who=$1; local found=""
  for _ in $(seq 30); do
    found=$(curl -fsS "${who[@]}" "$2")
    case "${found}" in *'"state":"pending"'*) sleep 1 ;; *) echo "${found}"; return ;; esac
  done
  fail "no answer at $2 within 30 s: ${found}"
}

echo "G6.6: the runbook draft fills the writer's form and is never saved by itself"
drafted=$(curl -fsS "${as_support[@]}" -d "{\"title\":\"Checkout payments fail\",
  \"impact\":\"Some orders fail\",\"description\":\"Draft check (${run})\",\"severity\":\"P3\",
  \"service\":\"checkout\"}" "${api}/incidents" | sed -E 's/^\{"id":"([^"]+)".*/\1/')
[ "$(code -X POST "${as_developer[@]}" "${api}/incidents/${drafted}/drafts/runbook")" = 409 ] \
  || fail "a runbook draft was offered before Resolved"
for s in acknowledged investigating mitigating monitoring resolved; do
  curl -fsS -o /dev/null "${as_commander[@]}" -d "{\"status\":\"${s}\"}" \
    "${api}/incidents/${drafted}/status"
done
[ "$(code -X POST "${as_viewer[@]}" "${api}/incidents/${drafted}/drafts/runbook")" = 403 ] \
  || fail "a viewer asked for a runbook draft"
[ "$(code -X POST "${as_comms[@]}" "${api}/incidents/${drafted}/drafts/runbook")" = 403 ] \
  || fail "Comms asked for a runbook draft"
[ "$(code -X POST "${as_developer[@]}" "${api}/incidents/${drafted}/drafts/runbook")" = 202 ] \
  || fail "the resolver could not ask for a runbook draft"
draft=$(answered as_developer "${api}/incidents/${drafted}/drafts/runbook")
case "${draft}" in *'"state":"ready"'*'"timeline":"'*Raised*) ;;
  *) fail "the runbook draft is not ready with the timeline: ${draft}" ;; esac
[ "$(sql "SELECT count(*) FROM runbook_versions WHERE incident_id = '${drafted}'")" = 0 ] \
  || fail "a runbook draft was saved as a runbook"
case "$(curl -fsS "${as_commander[@]}" "${api}/incidents/${drafted}/drafts/runbook")" in
  '{"state":"none"'*) ;; *) fail "someone else saw the resolver's draft" ;; esac

echo "G6.6: the update draft is sent only by an explicit Send, to stakeholders, as its sender"
[ "$(code -X POST "${as_developer[@]}" "${api}/incidents/${drafted}/drafts/update")" = 403 ] \
  || fail "an engineer asked for a stakeholder update draft"
[ "$(code -X POST "${as_comms[@]}" "${api}/incidents/${drafted}/drafts/update")" = 202 ] \
  || fail "Comms could not ask for an update draft"
update=$(answered as_comms "${api}/incidents/${drafted}/drafts/update")
case "${update}" in *'"state":"ready"'*'"subject":"'*) ;;
  *) fail "the update draft is not ready: ${update}" ;; esac
case "${update}" in *"Draft check"*) fail "the update draft carries the internal description" ;; esac
outbox() { sql "SELECT count(*) FROM outbox WHERE incident_id = '${drafted}' AND kind = 'stakeholder.update'"; }
[ "$(outbox)" = 0 ] || fail "an update was queued without Send"
draft_id=$(echo "${update}" | field id)
[ "$(code "${as_support[@]}" -d '{"subject":"x","body":"x"}' \
  "${api}/incidents/${drafted}/stakeholder-updates")" = 403 ] || fail "Support sent an update"
[ "$(code "${as_comms[@]}" -d "{\"subject\":\"Checkout payments ${run}\",
  \"body\":\"Edited before sending.\",\"draft_id\":\"${draft_id}\"}" \
  "${api}/incidents/${drafted}/stakeholder-updates")" = 201 ] || fail "Comms could not send"
[ "$(outbox)" = 1 ] || fail "the update was not queued once"
[ "$(sql "SELECT 'stakeholder@infrawatch.local' = ANY(to_addresses) FROM outbox
  WHERE incident_id = '${drafted}' AND kind = 'stakeholder.update'")" = t ] \
  || fail "the update was not addressed to the stakeholders"
[ "$(sql "SELECT count(*) FROM audit_log a JOIN users u ON u.id = a.actor_id
  WHERE a.action = 'stakeholder_update.send' AND a.target_id = '${drafted}'
  AND u.email = 'comms@infrawatch.local'")" = 1 ] || fail "the send was not audited as Comms'"
case "$(curl -fsS "${as_stakeholder[@]}" "${api}/incidents/${drafted}/stakeholder-updates")" in
  *"Checkout payments ${run}"*'"from_draft":true'*) ;;
  *) fail "a stakeholder cannot see what they were told" ;; esac

echo "G2.5: an AI threshold proposal waits for an Admin and changes nothing until approved"
rule=$(sql "SELECT r.id FROM alert_rules r JOIN services s ON s.id = r.service_id
  WHERE r.kind = 'threshold' AND r.deleted_at IS NULL AND s.name = 'checkout'
  AND r.metric = 'latency_p95_ms' ORDER BY r.name LIMIT 1")
[ -n "${rule}" ] || fail "no checkout latency threshold rule to propose for"
before=$(sql "SELECT threshold FROM alert_rules WHERE id = '${rule}'")
[ "$(code -X POST "${as_support[@]}" "${api}/alert-rules/${rule}/proposals/ai")" = 403 ] \
  || fail "a non-Admin asked for an AI threshold"
[ "$(code -X POST "${as_admin[@]}" "${api}/alert-rules/${rule}/proposals/ai")" = 202 ] \
  || fail "an Admin could not ask for an AI threshold"
proposed=$(answered as_admin "${api}/alert-rules/${rule}/proposals/ai")
case "${proposed}" in *'"state":"ready"'*) ;; *) fail "no AI proposal: ${proposed}" ;; esac
proposal=$(echo "${proposed}" | sed -E 's/.*"proposal_id":"([^"]+)".*/\1/')
[ "$(sql "SELECT state || ' ' || recommender FROM threshold_proposals WHERE id = '${proposal}'")" \
  = "pending statistical" ] || fail "the AI proposal is not waiting for a decision"
[ "$(sql "SELECT threshold FROM alert_rules WHERE id = '${rule}'")" = "${before}" ] \
  || fail "the rule changed before anyone approved"
echo "Proposed $(sql "SELECT threshold FROM threshold_proposals WHERE id = '${proposal}'") for a rule at ${before}"
curl -fsS -o /dev/null -X POST "${as_admin[@]}" "${api}/threshold-proposals/${proposal}/reject"
[ "$(sql "SELECT threshold FROM alert_rules WHERE id = '${rule}'")" = "${before}" ] \
  || fail "rejecting the proposal changed the rule"

echo "AI layer: OK"
