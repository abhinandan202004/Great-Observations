"""The RCA benchmark (M14, G6.3): held-out cases replayed through the running stack, then scored.

For each case in bench/heldout.json, a fresh service is registered by its first OpenTelemetry
data, and the case's metrics, logs and change events are sent through the ingest API with times
in the last 30 minutes. Production Support then raises the incident through the API, and the
worker analyses it as it would any incident, with whichever provider it is configured for
(LLM_PROVIDER). The ranked causes are scored against the case's true category: top 1, and in the
first three. Each run uses new services, so no case sees another's telemetry.

Before the cases, the seeded corpus of past incidents (scripts/ai/corpus.py) is imported, so the
similar-runbook evidence has history to draw on; a second import refuses the rows already there.

    python scripts/ai/benchmark.py [--limit N] [--out docs/benchmark]

Needs the stack running from this checkout, with .env, and Docker for the import. Standard library
only. A run with LLM_PROVIDER=claude calls the Anthropic API once per case and costs money.
"""

import argparse
import hashlib
import hmac
import json
import random
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
from collections import Counter
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import corpus

ROOT = Path(__file__).resolve().parents[2]
API = "http://localhost:8000"
CASES = ROOT / "bench" / "heldout.json"
STEP = timedelta(seconds=30)  # one metric point per 30 s, as an agent reporting would
BASELINE = timedelta(minutes=29, seconds=30)  # the evidence looks back 30 minutes
ONSET = timedelta(minutes=6)  # a fault's metrics climb over its last 6 minutes
LOG_SPREAD = timedelta(minutes=8)
NOISE = 0.04  # of the usual value: well inside the anomaly check's 10% minimum spread
CATEGORIES = list(corpus.SCENARIOS)
# USD per million tokens, Claude Opus 5.5 (cache writes at 1.25 times input, 5-minute cache).
PRICES = {"claude-opus-5-5": {"input": 4.0, "read": 0.20, "write": 5.0, "output": 20.0}}
USAGE = re.compile(
    r"RCA by (\S+): (\d+) input tokens, (\d+) from cache, (\d+) written to cache, (\d+) output"
)


@dataclass
class Result:
    case: dict[str, Any]
    incident: str = ""
    state: str = "pending"  # ready, unavailable, or pending (timed out)
    ranked: list[str] = field(default_factory=list)
    provider: str = ""
    model: str | None = None

    @property
    def top1(self) -> bool:
        return self.ranked[:1] == [self.case["truth"]]

    @property
    def top3(self) -> bool:
        return self.case["truth"] in self.ranked[:3]


def series(
    metric: dict[str, Any], now: datetime, rng: random.Random
) -> list[tuple[datetime, float]]:
    """Points from 30 minutes ago to now: the usual value with a little noise, climbing to the
    peak (if any) over the last minutes."""
    usual = float(metric["usual"])
    peak = metric.get("peak")
    points = []
    at = now - BASELINE
    while at <= now:
        value = usual * (1 + rng.gauss(0, NOISE))
        if peak is not None and at > now - ONSET:
            share = 1 - (now - at) / ONSET
            value += (float(peak) - usual) * share
        points.append((at, round(value, 3)))
        at += STEP
    return points


def env() -> dict[str, str]:
    values = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        key, sep, value = line.partition("=")
        if sep and not key.startswith("#"):
            values[key.strip()] = value.strip()
    return values


def call(method: str, path: str, body: Any = None, headers: dict[str, str] | None = None) -> Any:
    data = (
        body if isinstance(body, bytes) else json.dumps(body).encode() if body is not None else None
    )
    request = urllib.request.Request(  # noqa: S310  # a fixed local http URL
        API + path,
        data=data,
        method=method,
        headers={"Content-Type": "application/json", **(headers or {})},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310
            raw = response.read()
    except urllib.error.HTTPError as error:
        raise SystemExit(f"{method} {path}: {error.code} {error.read().decode()[:300]}") from error
    return json.loads(raw) if raw else None


SIGNED: dict[str, tuple[float, dict[str, str]]] = {}


def token(user: str, password: str) -> dict[str, str]:
    """A sign-in, renewed after 10 minutes: access tokens last 15 and a full run takes longer."""
    at, headers = SIGNED.get(user, (0.0, {}))
    if time.monotonic() - at > 600:
        answer = call(
            "POST", "/auth/login", {"email": f"{user}@infrawatch.local", "password": password}
        )
        headers = {"Authorization": f"Bearer {answer['access_token']}"}
        SIGNED[user] = (time.monotonic(), headers)
    return headers


def stamp(at: datetime) -> str:
    return at.isoformat()


def replay(case: dict[str, Any], service: str, now: datetime, keys: dict[str, str]) -> None:
    """The case's telemetry, sent as the demo app and the agents send theirs."""
    ingest = {"Authorization": f"Bearer {keys['DEMO_APP_INGEST_KEY']}"}
    nanos = str(int(now.timestamp()) * 1_000_000_000)
    first = {"timeUnixNano": nanos, "severityNumber": 9, "body": {"stringValue": "service started"}}
    resource = {"attributes": [{"key": "service.name", "value": {"stringValue": service}}]}
    call(
        "POST",
        "/v1/logs",
        {"resourceLogs": [{"resource": resource, "scopeLogs": [{"logRecords": [first]}]}]},
        ingest,
    )

    rng = random.Random(case["id"])  # noqa: S311  # simulated noise, the same on every run
    samples = [
        {"time": stamp(at), "metric": m["name"], "value": value}
        for m in case.get("metrics", [])
        for at, value in series(m, now, rng)
    ]
    for start in range(0, len(samples), 1000):
        call(
            "POST",
            "/ingest/metrics",
            {"service": service, "samples": samples[start : start + 1000]},
            ingest,
        )

    entries = []
    for log in case.get("logs", []):
        count = int(log["count"])
        for i in range(count):
            at = now - LOG_SPREAD + (LOG_SPREAD - timedelta(seconds=5)) * (i / max(count - 1, 1))
            entries.append(
                {
                    "id": str(uuid.uuid4()),
                    "time": stamp(at),
                    "level": log["level"],
                    "message": log["message"],
                }
            )
    for start in range(0, len(entries), 1000):
        call(
            "POST",
            "/ingest/logs",
            {"service": service, "entries": entries[start : start + 1000]},
            ingest,
        )

    secret = keys["CHANGE_WEBHOOK_SECRET"].encode()
    for change in case.get("changes", []):
        body = json.dumps(
            {
                "id": str(uuid.uuid4()),
                "time": stamp(now - timedelta(minutes=change["minutes_before"])),
                "service": service,
                "kind": change["kind"],
                "summary": change["summary"],
            }
        ).encode()
        signature = "sha256=" + hmac.new(secret, body, hashlib.sha256).hexdigest()
        call("POST", "/ingest/changes", body, {"X-Signature-256": signature})


def compose(*args: str, stdin: str | None = None) -> str:
    done = subprocess.run(  # noqa: S603  # fixed arguments
        ["docker", "compose", *args],  # noqa: S607
        cwd=ROOT,
        input=stdin,
        capture_output=True,
        text=True,
        check=False,
    )
    if done.returncode not in (0, 1):
        raise SystemExit(f"docker compose {args[0]} failed: {done.stderr.strip()[:300]}")
    return done.stdout


def load_corpus() -> str:
    """Import the corpus once; every later run finds its rows already imported."""
    out = compose(
        "exec",
        "-T",
        "api",
        "python",
        "-m",
        "infrawatch_api.importer",
        "-",
        "--as",
        "admin@infrawatch.local",
        stdin=json.dumps(corpus.rows()),
    )
    lines = out.strip().splitlines()
    refused = [line for line in lines[:-1] if not line.endswith(("accepted", "already imported"))]
    if refused or not lines:
        raise SystemExit("The corpus import refused rows:\n" + "\n".join(refused or ["no output"]))
    sql = (
        "SELECT count(*) FROM runbook_versions v JOIN incidents i ON i.id = v.incident_id "  # noqa: S608
        f"WHERE i.import_ref LIKE 'corpus-{corpus.SEED}-%' "  # SEED is an int constant
        "AND NOT EXISTS (SELECT 1 FROM embeddings e WHERE e.version_id = v.id)"
    )
    for _ in range(60):  # the worker embeds every 5 s
        waiting = compose(
            "exec", "-T", "db", "psql", "-U", "postgres", "-d", "infrawatch", "-qtAc", sql
        )
        if waiting.strip() == "0":
            # A repeat run's rows are refused as duplicates: say so rather than "35 rejected".
            return lines[-1] if not lines[-1].startswith("0 accepted") else "already imported"
        time.sleep(2)
    raise SystemExit("The corpus runbooks were not embedded within 2 minutes; is the worker up?")


def cost(since: datetime) -> tuple[dict[str, int], float | None]:
    """Tokens of the root-cause calls the worker logged since the run began, and their price."""
    logs = compose("logs", "--no-log-prefix", "--since", since.isoformat(), "worker")
    tokens: Counter[str] = Counter()
    price = 0.0
    priced = True
    for model, used, read, written, output in USAGE.findall(logs):
        part = {"input": int(used), "read": int(read), "write": int(written), "output": int(output)}
        tokens.update(part)
        if model in PRICES:
            price += sum(PRICES[model][k] * v for k, v in part.items()) / 1_000_000
        else:
            priced = False
    return dict(tokens), price if priced else None


def percent(n: int, of: int) -> str:
    return f"{n} of {of} ({100 * n / of:.1f}%)" if of else "none"


def label(category: str) -> str:
    return category.replace("_", " ").capitalize()


def report(
    results: list[Result],
    digest: str,
    imported: str,
    took: float,
    spend: tuple[dict[str, int], float | None],
) -> str:
    done = [r for r in results if r.state == "ready"]
    provider = next((r.provider for r in done), "unknown")
    model = next((r.model for r in done if r.model), None)
    top1 = sum(r.top1 for r in results)
    top3 = sum(r.top3 for r in results)
    target = 0.7
    met = "meets" if results and top3 >= target * len(results) else "is below"
    tokens, price = spend
    if not tokens:
        money = (
            "None: the rule-based provider runs locally."
            if provider == "rules"
            else "No usage was logged."
        )
    else:
        used = ", ".join(f"{v:,} {k}" for k, v in tokens.items())
        money = (
            f"${price:.2f} ({used} tokens)" if price is not None else f"Not priced ({used} tokens)"
        )
    today = datetime.now(UTC).date().isoformat()
    lines = [
        f"# RCA benchmark: {provider}{f' ({model})' if model else ''}, {today}",
        "",
        f"Held-out set: `bench/heldout.json`, {len(results)} cases, SHA-256 `{digest}`. "
        "The set and the target were fixed before any run.",
        "",
        "Method: each case's metrics, logs and change events were replayed through the ingest API "
        "onto a fresh service, Production Support raised the incident through the API, and the "
        "worker analysed it with its configured provider. A case counts as correct when its true "
        "root cause is ranked first (top 1) or among the first three (top 3). A case the provider "
        "failed on, or did not answer within the wait, counts as wrong. "
        f"Past incidents for similar-runbook evidence: the seeded corpus "
        f"(`scripts/ai/corpus.py`, seed {corpus.SEED}, {len(corpus.rows())} rows; "
        f"import: {imported.rstrip('.')}).",
        "",
        "| Measure | Result |",
        "|---|---|",
        f"| Top-3 accuracy | {percent(top3, len(results))}, which {met} the target of 70% (G6.3) |",
        f"| Top-1 accuracy | {percent(top1, len(results))} |",
        f"| Not answered | {sum(r.state == 'unavailable' for r in results)} failed, "
        f"{sum(r.state == 'pending' for r in results)} timed out |",
        f"| Cost | {money} |",
        f"| Duration | {took / 60:.1f} minutes |",
        "",
        "## By root cause",
        "",
        "| True root cause | Cases | Top 1 | Top 3 |",
        "|---|---|---|---|",
    ]
    for category in CATEGORIES:
        mine = [r for r in results if r.case["truth"] == category]
        if mine:
            lines.append(
                f"| {label(category)} | {len(mine)} | {sum(r.top1 for r in mine)} "
                f"| {sum(r.top3 for r in mine)} |"
            )
    lines += [
        "",
        "## Every case",
        "",
        "| Case | True root cause | Ranked causes | Top 3 |",
        "|---|---|---|---|",
    ]
    for r in results:
        empty = {"pending": "timed out", "ready": "no cause found"}
        ranked = ", ".join(label(c) for c in r.ranked) or empty.get(r.state, r.state)
        lines.append(
            f"| {r.case['id']} {r.case['title']} | {label(r.case['truth'])} | {ranked} "
            f"| {'yes' if r.top3 else 'no'} |"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--limit", type=int, help="run only the first N cases (a smoke test)")
    parser.add_argument(
        "--out", type=Path, default=ROOT / "docs" / "benchmark", help="where the report goes"
    )
    parser.add_argument("--wait", type=float, default=30, help="minutes to wait for the analyses")
    args = parser.parse_args()

    raw = CASES.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    cases = json.loads(raw)["cases"][: args.limit]
    keys = env()
    began = datetime.now(UTC)
    clock = time.monotonic()

    print("Importing the corpus of past incidents ...", flush=True)
    imported = load_corpus()
    print(f"  {imported}", flush=True)
    password = keys["DEMO_USER_PASSWORD"]

    run = format(int(time.time()), "x")[-6:]
    results = []
    for case in cases:
        service = f"{case['service']}-{run}"
        replay(case, service, datetime.now(UTC), keys)
        raised = call(
            "POST",
            "/incidents",
            {k: case[k] for k in ("title", "impact", "description", "severity")}
            | {"service": service},
            token("support", password),
        )
        results.append(Result(case, incident=raised["id"]))
        print(f"  {case['id']} raised on {service}", flush=True)

    deadline = time.monotonic() + args.wait * 60
    waiting = list(results)
    while waiting and time.monotonic() < deadline:
        time.sleep(3)
        for r in list(waiting):
            found = call("GET", f"/incidents/{r.incident}/rca", headers=token("admin", password))
            if found["state"] in ("ready", "unavailable"):
                r.state, r.provider, r.model = found["state"], found["provider"], found["model"]
                r.ranked = [c["category"] for c in found["causes"]]
                waiting.remove(r)
        print(f"  {len(results) - len(waiting)} of {len(results)} analysed", flush=True)

    took = time.monotonic() - clock
    text = report(results, digest, imported, took, cost(began))
    provider = next((r.provider for r in results if r.provider), "unknown")
    args.out.mkdir(parents=True, exist_ok=True)
    path = args.out / f"{began.date().isoformat()}-{provider}.md"
    path.write_text(text, encoding="utf-8")
    top3 = sum(r.top3 for r in results)
    print(f"Top 3: {percent(top3, len(results))}. Report: {path}")
    if any(r.state == "pending" for r in results):
        sys.exit(f"{sum(r.state == 'pending' for r in results)} cases were not analysed in time")


if __name__ == "__main__":
    main()
