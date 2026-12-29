# Deploying InfraWatch on one server

This guide puts the whole stack on a single Linux server behind HTTPS, for a private demonstration. The design is recorded in [ADR 0029](adr/0029-single-server-deployment-with-compose-and-caddy.md).

> **Status:** the setup below has been run and checked on a local machine. No public site is running yet.

## 1. What you need

| Item | Requirement |
|---|---|
| Server | Any Linux server, Intel or ARM, with 4 GB of memory or more and 40 GB of disk. Building the images needs the most memory; with 4 GB, add 2 GB of swap. |
| Software | Git, and Docker Engine with the Compose plugin 2.24 or later |
| Host name | A domain, or a free host name, whose DNS record points at the server |
| Firewall | Ports 80 and 443 open to everyone, and SSH open to you only. Nothing else. |

Ports published by Docker bypass `ufw`, so use the provider's own firewall. The stack publishes only 80 and 443 beyond the server itself; the rest listen on `127.0.0.1`.

## 2. First start

```bash
git clone https://github.com/abhinandan202004/Great-Observations.git
cd Great-Observations
bash deploy/init-env.sh infrawatch.example.org   # your host name
docker compose up -d --build --wait
docker compose exec api python -m infrawatch_api.seed
```

`init-env.sh` writes a `.env` with random secrets and names both Compose files in it, so every later `docker compose` command uses them. It refuses to overwrite an existing `.env`.

Caddy requests the certificate on the first start, so the DNS record must already point at the server. Then open `https://<your host name>` and sign in as `admin@infrawatch.local`. All demonstration accounts share one password:

```bash
grep '^DEMO_USER_PASSWORD=' .env
```

Give it only to people you trust with the Admin account. Ten failed sign-ins for one account block it for fifteen minutes.

## 3. Reading the email

No email leaves the server. Read it through an SSH tunnel, then open `http://localhost:8025`:

```bash
ssh -L 8025:127.0.0.1:8025 <user>@<server>
```

## 4. Updating

```bash
bash deploy/backup.sh ~/backups
git pull
docker compose up -d --build --wait
```

Migrations run by themselves before the API starts. The site is unavailable for a short time while the containers restart.

## 5. Backups

```bash
bash deploy/backup.sh ~/backups
```

This writes the database and the attachments to a new, dated folder while the stack runs. Copy the folder off the server, and keep a separate copy of `.env`: the passwords in it belong to the data. The script does not schedule itself or delete old backups. For a nightly backup, add it to `crontab -e`:

```cron
0 2 * * * cd /home/<user>/Great-Observations && bash deploy/backup.sh /home/<user>/backups
```

To restore, put the saved `.env` in place, start the stack once, then run the following. **It replaces everything stored now.**

```bash
bash deploy/restore.sh ~/backups/infrawatch-<date> --replace
```

## 6. ServiceNow

Set `SERVICENOW_URL`, `SERVICENOW_USER` and `SERVICENOW_PASSWORD` in `.env`, run `docker compose up -d --wait`, and turn the synchronisation on under **ServiceNow** in the web app. See [ADR 0028](adr/0028-servicenow-mapping-and-state-based-sync.md) for what is sent.

## 7. Oracle Cloud's free tier

[Oracle's documentation](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm), read on 2026-12-29, gives an Always Free account two ARM cores, 12 GB of memory, 200 GB of block storage and 10 TB of outbound data a month. That is enough for this stack. Points to know:

- Create one `VM.Standard.A1.Flex` instance with both cores and all 12 GB.
- Creation can fail with "out of host capacity"; try another availability domain, or wait.
- Oracle may reclaim an instance it judges idle: over seven days, processor (95th percentile), network and memory use all below 20%. This stack at rest may fall below all three, so keep backups elsewhere.
- Open ports 80 and 443 in the network's security list as well as on the server.
