#!/usr/bin/env bash
# Write the .env for a server: every example secret replaced by a random one, and both Compose
# files named so that plain `docker compose` uses them. Run it once, from the repository root:
#
#   bash deploy/init-env.sh infrawatch.example.org
set -euo pipefail

host=${1:?usage: bash deploy/init-env.sh <public host name>}
if [ -e .env ]; then
  echo ".env already exists; its passwords are the ones the database was created with." >&2
  exit 1
fi
umask 077
while IFS= read -r line; do
  case "${line}" in
    [A-Z]*=local-dev-*) echo "${line%%=*}=$(openssl rand -hex 32)" ;;
    *) echo "${line}" ;;
  esac
done <.env.example >.env
cat >>.env <<EOF

# --------------------------------------------- Deployment (docs/deployment.md)
SITE_HOST=${host}
COMPOSE_FILE=compose.yaml:compose.prod.yaml
EOF
echo "Wrote .env for https://${host}. Every demo account signs in with its DEMO_USER_PASSWORD."
