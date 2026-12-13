#!/usr/bin/env bash
# The AI layer against the running stack. M11: past incidents import with a per-row report and
# no duplicates (G6.9); approved runbooks are embedded within 30 s (G5.6); a new incident lists
# similar earlier ones with a score and their root cause (G6.1), to detail roles only.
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

echo "AI layer: OK"
