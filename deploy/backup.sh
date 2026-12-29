#!/usr/bin/env bash
# Back up the database and the attachments into one new folder, while the stack runs:
#
#   bash deploy/backup.sh /srv/backups
#
# .env is not included: keep a copy of it somewhere safe and separate.
set -euo pipefail

target=${1:?usage: bash deploy/backup.sh <folder>}/infrawatch-$(date -u +%Y%m%dT%H%M%SZ)
umask 077
mkdir -p "${target}"
docker compose exec -T db pg_dump -U postgres -d infrawatch -Fc >"${target}/database.dump"
docker run --rm --volumes-from "$(docker compose ps -q objectstore):ro" alpine:3.22 \
  tar -C /data -czf - . >"${target}/attachments.tar.gz"
echo "Backed up to ${target}"
