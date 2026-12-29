# 0029. Single-server deployment with Compose and Caddy

- **Status:** Accepted
- **Date:** 2026-12-29

## Context

The specification asks for a cloud deployment after the Compose release. The site is a private demonstration with a handful of users, and the host has not been chosen. The whole stack uses about 1.4 GB of memory at rest, and its images support both Intel and ARM.

## Decision

- **One Linux server runs the same Compose stack**, with `compose.prod.yaml` on top. Nothing depends on a particular provider.
- **Caddy is the only service open to the internet**, on ports 80 and 443. It obtains and renews the certificate and passes everything to the web app, which already proxies the API and the live updates. All other ports stay on the server's loopback address.
- **Images are built on the server**, so no registry is needed.
- **`deploy/init-env.sh` generates the secrets.** The API refuses to start on an https address while any example value from `.env.example` remains.
- **Sign-in is limited** to ten failures per email in fifteen minutes.
- **Email stays in Mailpit**, so the demonstration cannot write to anyone.
- **Backups are a script** (`deploy/backup.sh`), with a matching restore.

## Consequences

- An update or a server restart means a short outage. Kubernetes or several servers would avoid it, at a cost a demonstration does not justify.
- Someone who knows an account's email can lock its sign-in for fifteen minutes. Signed-in sessions are not affected.
- The sign-in count is kept in the API process: a restart clears it, and a second API process would count separately.
