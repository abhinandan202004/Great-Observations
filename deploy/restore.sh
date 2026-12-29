#!/usr/bin/env bash
# Replace this stack's database and attachments with a backup made by deploy/backup.sh:
#
#   bash deploy/restore.sh /srv/backups/infrawatch-20261229T100000Z --replace
#
# Everything stored now is lost. On a new server, start the stack once first, with the saved .env.
set -euo pipefail

source=${1:?usage: bash deploy/restore.sh <backup folder> --replace}
[ "${2:-}" = --replace ] || { echo "This deletes the current data; add --replace." >&2; exit 1; }
[ -s "${source}/database.dump" ] && [ -s "${source}/attachments.tar.gz" ] \
  || { echo "${source} is not a complete backup" >&2; exit 1; }

psql() { docker compose exec -T db psql -v ON_ERROR_STOP=1 -q -U postgres "$@"; }

docker compose stop api worker objectstore
psql -d postgres <<'SQL'
DROP DATABASE infrawatch WITH (FORCE);
CREATE DATABASE infrawatch OWNER infrawatch_owner;
REVOKE ALL ON DATABASE infrawatch FROM PUBLIC;
GRANT CONNECT ON DATABASE infrawatch TO infrawatch_app;
SQL
# TimescaleDB needs its extension first, and its background jobs held while the data loads.
psql -d infrawatch -c "CREATE EXTENSION IF NOT EXISTS timescaledb" -c "SELECT timescaledb_pre_restore()" >/dev/null
docker compose exec -T db pg_restore -U postgres -d infrawatch --exit-on-error <"${source}/database.dump"
psql -d infrawatch -c "SELECT timescaledb_post_restore()" -c "ANALYZE" >/dev/null

docker run --rm -i --volumes-from "$(docker compose ps -aq objectstore)" alpine:3.22 \
  sh -c 'find /data -mindepth 1 -delete && tar -C /data -xzf -' <"${source}/attachments.tar.gz"
docker compose up -d --wait
echo "Restored ${source}"
