#!/usr/bin/env bash
# G10.3: the figures quoted about InfraWatch, computed from the running stack's own records (and the
# RCA accuracy from the committed benchmark reports), never estimated. Drills are fault injections
# worked through to an incident, by people or by the
# Playwright full loop. Read-only.
#
#   scripts/report-metrics.sh [--since '30 days']
#
# MTTA is the time from an incident being raised to its first acknowledgement, over incidents
# raised from alert drafts. Duplicate reduction compares how often alerts fired with how many
# drafts there were to review: repeat firings fold into the open draft or its incident.
set -euo pipefail

since="30 days"
if [ "${1:-}" = "--since" ]; then since="${2:?--since needs an interval, such as '7 days'}"; fi
case "${since}" in
  *[!0-9a-z\ ]*) echo "::error::--since takes an interval such as '7 days'"; exit 1 ;;
esac

sql() { docker compose exec -T db psql -U postgres -d infrawatch -qtAc "$1"; }
window="now() - INTERVAL '${since}'"

mtta=$(sql "WITH drills AS (
    SELECT i.id, i.raised_at, (SELECT min(l.time) FROM audit_log l
      WHERE l.action = 'incident.forward' AND l.target_id = i.id::text
      AND l.detail->>'to' = 'acknowledged') AS acknowledged
    FROM incidents i WHERE i.raised_at >= ${window}
    AND EXISTS (SELECT 1 FROM alerts a WHERE a.incident_id = i.id))
  SELECT count(*) FILTER (WHERE acknowledged IS NOT NULL), count(*),
    round(extract(epoch FROM percentile_cont(0.5) WITHIN GROUP (ORDER BY acknowledged - raised_at))),
    round(extract(epoch FROM avg(acknowledged - raised_at)))
  FROM drills")
IFS='|' read -r acknowledged raised median mean <<< "${mtta}"

drafts=$(sql "SELECT count(*), coalesce(sum(fire_count), 0) FROM alerts WHERE fired_at >= ${window}")
IFS='|' read -r made fired <<< "${drafts}"

minutes() { printf '%dm %02ds' $(( $1 / 60 )) $(( $1 % 60 )); }

echo "InfraWatch figures, over the last ${since}"
if [ "${acknowledged}" -gt 0 ]; then
  echo "- MTTA in drills: median $(minutes "${median}"), mean $(minutes "${mean}"), over ${acknowledged} acknowledged of ${raised} incidents raised from alerts"
else
  echo "- MTTA in drills: no drills in this window (${raised} incidents raised from alerts, none acknowledged)"
fi
if [ "${fired}" -gt 0 ]; then
  echo "- Duplicate reduction: ${fired} firings became ${made} drafts, $(( 100 - 100 * made / fired ))% fewer to review"
else
  echo "- Duplicate reduction: no alerts fired in this window"
fi
# The accuracy figure comes from the newest benchmark report per provider (scripts/ai/benchmark.py),
# not from this stack: the held-out set is replayed, scored, and the report committed.
reports=$(ls docs/benchmark/*.md 2>/dev/null | sort -r || true)
if [ -z "${reports}" ]; then
  echo "- RCA top-3 accuracy: no benchmark report yet (run python scripts/ai/benchmark.py)"
fi
seen=" "
for report in ${reports}; do
  provider=$(basename "${report}" .md | cut -d- -f4-)
  case "${seen}" in *" ${provider} "*) continue ;; esac
  seen+="${provider} "
  echo "- RCA top-3 accuracy, ${provider}: $(grep -m1 '^| Top-3 accuracy' "${report}" | cut -d'|' -f3 | sed 's/^ *//; s/ *$//') ($(basename "${report}"))"
done
