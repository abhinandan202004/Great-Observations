"""A seeded corpus of labelled past incidents with approved runbooks, for the RCA benchmark (M14).

Five incidents per root-cause category, written in the importer's format (G6.9), so a fresh stack
has history to retrieve similar runbooks from. The same seed always gives the same rows, and the
wording is kept apart from the held-out cases in bench/heldout.json, which are never imported.

    python scripts/ai/corpus.py > corpus.json
    docker compose exec -T api python -m infrawatch_api.importer - \
        --as admin@infrawatch.local < corpus.json
"""

import json
import random
from datetime import UTC, datetime, timedelta

SEED = 14
SERVICES = ("checkout", "payment-gateway", "demo-host")  # the seeded services: imports need them
FIRST = datetime(2026, 1, 6, 9, 0, tzinfo=UTC)

# (title, impact, root cause, contributing factors, remediation) per category
SCENARIOS: dict[str, list[tuple[str, str, str, str, str]]] = {
    "code_or_deploy": [
        (
            "Checkout returns 500 after the morning release",
            "Orders failed for 25 minutes",
            "A release dereferenced a basket field that is empty for guest users.",
            "No guest checkout case in the release tests.",
            "Rolled the release back; added a guest-basket test.",
        ),
        (
            "Receipts render without totals",
            "Customers received receipts without amounts",
            "A template change renamed the totals variable in one place only.",
            "The template is not covered by a rendering test.",
            "Fixed the variable name and added a snapshot test of the receipt.",
        ),
        (
            "Payments double-charged after an update",
            "About 40 customers were charged twice",
            "A refactor of the retry loop retried requests that had already succeeded.",
            "Idempotency keys were not sent on retries.",
            "Reverted the refactor and sent idempotency keys on every attempt.",
        ),
        (
            "Login loop after a new version shipped",
            "Signed-in users were sent back to sign in",
            "The new version wrote the session cookie with the wrong path.",
            "The canary stage was skipped for this release.",
            "Fixed the cookie path and made the canary stage mandatory.",
        ),
        (
            "Exception storm after the API release",
            "One request in five failed",
            "A serialiser upgrade in the release rejected null optional fields.",
            "Contract tests did not include null values.",
            "Pinned the serialiser and added null cases to the contract tests.",
        ),
    ],
    "configuration": [
        (
            "Connection pool exhausted after a settings change",
            "Most requests timed out",
            "The database pool size was lowered from 40 to 4 in the service settings.",
            "Settings changes are not reviewed like code.",
            "Restored the pool size and moved settings into reviewed files.",
        ),
        (
            "Wrong currency shown to every customer",
            "Prices displayed in the wrong currency",
            "A configuration push set the default locale for all regions.",
            "The push tool applied a regional value globally.",
            "Restored the regional settings and limited the tool's scope.",
        ),
        (
            "Feature flag disabled the payment form",
            "No one could pay for an hour",
            "A flag meant for a test cohort was switched off for all users.",
            "Flags have no owner or expiry date.",
            "Re-enabled the flag and required an owner on every flag.",
        ),
        (
            "Requests rejected by the new firewall rule",
            "Partner traffic was blocked",
            "An allow list update dropped the partner's address range.",
            "The rule change was not tested against partner traffic.",
            "Restored the range and added the partner to the smoke tests.",
        ),
        (
            "Emails stopped after credentials were rotated",
            "No order emails were sent",
            "The mail relay password was rotated but the service config kept the old one.",
            "Rotation is a manual two-step process.",
            "Updated the config and automated rotation end to end.",
        ),
    ],
    "capacity_or_infrastructure": [
        (
            "Host CPU pinned at 100 percent",
            "Responses slowed to several seconds",
            "Traffic doubled during a campaign and the host ran out of CPU.",
            "No autoscaling on this tier.",
            "Added two instances and autoscaling on CPU.",
        ),
        (
            "Disk full on the database host",
            "Writes failed for 30 minutes",
            "Write-ahead logs filled the disk after archiving fell behind.",
            "No alert on disk usage above 80 percent.",
            "Freed space, fixed archiving and alerted on disk usage.",
        ),
        (
            "Out of memory restarts on the app host",
            "Requests failed during restarts",
            "Memory use grew with traffic until the host killed the process.",
            "The memory limit was set years ago and never revisited.",
            "Raised the limit and alerted on memory near the limit.",
        ),
        (
            "Message queue backlog delays orders",
            "Confirmations arrived an hour late",
            "Consumers could not keep up with the queue at peak volume.",
            "Consumer count was fixed and not scaled with backlog.",
            "Scaled consumers on queue depth.",
        ),
        (
            "Load balancer saturated at peak",
            "Intermittent 503 errors for all customers",
            "The load balancer hit its connection limit during the sale.",
            "Capacity planning did not include the sale forecast.",
            "Raised the connection limit and added the sale to capacity planning.",
        ),
    ],
    "dependency_or_third_party": [
        (
            "Payment provider outage",
            "Card payments failed",
            "The payment provider returned errors during their regional outage.",
            "No second provider to fail over to.",
            "Waited for the provider's recovery; planned a fallback provider.",
        ),
        (
            "Carrier API slow at checkout",
            "Delivery options took 10 seconds to load",
            "The shipping carrier's rates API answered slowly for an hour.",
            "The call had no timeout or cached fallback.",
            "Added a 2 second timeout with cached rates as the fallback.",
        ),
        (
            "Identity provider sign-in failures",
            "Social sign-in failed for everyone",
            "The external identity provider rejected token exchanges.",
            "Status of the provider was not monitored.",
            "Followed the provider's status page and added a password fallback.",
        ),
        (
            "SMS gateway rate limiting",
            "One-time codes were not delivered",
            "The SMS vendor rate-limited our account during a traffic spike.",
            "The contract's rate limit was not known to the team.",
            "Negotiated a higher limit and queued messages under it.",
        ),
        (
            "Address lookup service unavailable",
            "Postcode lookup failed at checkout",
            "The third-party address service was down for maintenance.",
            "Their maintenance notice went to an unread mailbox.",
            "Allowed manual address entry and routed notices to the team.",
        ),
    ],
    "data": [
        (
            "Duplicate rows in the sales report",
            "Revenue was overstated by half",
            "A nightly load ran twice and inserted the same day's rows again.",
            "The load is not idempotent.",
            "Deleted the duplicates and made the load replace a day atomically.",
        ),
        (
            "Products imported with empty prices",
            "Items showed a price of zero",
            "A supplier feed arrived with a blank price column.",
            "The import does not validate required columns.",
            "Re-imported the feed and rejected rows without prices.",
        ),
        (
            "Stock levels out of sync",
            "In-stock items could not be bought",
            "The stock sync skipped records whose SKU had changed format.",
            "No reconciliation between the two stock systems.",
            "Corrected the records and added a nightly reconciliation.",
        ),
        (
            "Corrupted customer addresses",
            "Parcels were sent to wrong addresses",
            "A migration truncated address lines longer than 50 characters.",
            "The migration was tested on a small sample only.",
            "Restored the addresses from backup and widened the column.",
        ),
        (
            "Search index missing new items",
            "New products could not be found",
            "Documents with oversized fields were rejected by the indexer.",
            "Rejections were logged but not alerted on.",
            "Trimmed the fields and alerted on indexer rejections.",
        ),
    ],
    "security": [
        (
            "Credential stuffing against sign-in",
            "Accounts were locked and sign-in slowed",
            "An attacker replayed leaked passwords from many addresses.",
            "No rate limit per account.",
            "Blocked the addresses, added per-account limits and forced resets.",
        ),
        (
            "Card testing through the payment form",
            "Thousands of small failed payments",
            "Stolen card numbers were tested with small amounts.",
            "The payment form had no bot protection.",
            "Added a challenge on repeated failures and blocked the devices.",
        ),
        (
            "Scraping bot slowed the API",
            "API latency tripled for customers",
            "A bot scraped the catalogue at thousands of requests per second.",
            "Rate limits were per instance, not global.",
            "Blocked the bot and moved rate limiting to the gateway.",
        ),
        (
            "Leaked API key used from abroad",
            "Unauthorised reads of order data",
            "An API key committed to a public repository was used by a third party.",
            "Keys are long-lived and not scanned for in commits.",
            "Revoked the key, rotated all keys and enabled secret scanning.",
        ),
        (
            "Unexpected admin grant",
            "An unknown account gained admin rights",
            "A stolen session token was used to grant admin rights.",
            "Admin grants did not require a second approval.",
            "Revoked the grant, ended all sessions and required approval for grants.",
        ),
    ],
    "process_or_human": [
        (
            "Maintenance script run on production",
            "Orders failed for 20 minutes",
            "An engineer ran a cleanup script against production instead of staging.",
            "The same credentials worked on both environments.",
            "Restored the tables and separated the credentials.",
        ),
        (
            "All instances restarted at once",
            "The site was down for 15 minutes",
            "Patching restarted every instance together instead of one at a time.",
            "The runbook did not say to restart in batches.",
            "Updated the runbook and enforced rolling restarts.",
        ),
        (
            "Invoices sent twice to customers",
            "Customers received last month's invoices again",
            "The monthly invoice job was started by hand after it had already run.",
            "The job did not record that it had completed.",
            "Apologised to customers and made the job refuse a second run.",
        ),
        (
            "Sale prices published early",
            "Discounts went live a week early",
            "The sale was scheduled with the wrong date by the merchandising team.",
            "Schedules are not reviewed by a second person.",
            "Ended the sale and added a review step for schedules.",
        ),
        (
            "Backup restored over live data",
            "A day of changes was lost",
            "An operator restored a backup to the live database during a drill.",
            "The drill used the production target by default.",
            "Re-entered the changes and pointed drills at a separate target.",
        ),
    ],
}

WORKAROUND = {
    "code_or_deploy": "Rolled back to the previous version.",
    "configuration": "Reverted the setting by hand.",
    "capacity_or_infrastructure": "Added capacity by hand.",
    "dependency_or_third_party": "Showed a friendly error and retried later.",
    "data": "Hid the affected records until they were corrected.",
    "security": "Blocked the offending traffic.",
    "process_or_human": "Paused the job and restored service by hand.",
}


def rows(seed: int = SEED) -> list[dict[str, str]]:
    """The corpus, one importer row per scenario, deterministic for the seed."""
    rng = random.Random(seed)  # noqa: S311  # sample data, not security
    out = []
    n = 0
    for category, scenarios in SCENARIOS.items():
        for title, impact, cause, factors, remedy in scenarios:
            n += 1
            raised = FIRST + timedelta(days=5 * n, minutes=rng.randrange(0, 600))
            hours = rng.randrange(1, 6)
            closed = raised + timedelta(hours=hours)
            out.append(
                {
                    "ref": f"corpus-{seed}-{n:02d}",
                    "service": rng.choice(SERVICES),
                    "severity": rng.choice(("P2", "P3", "P3", "P4")),
                    "title": title,
                    "impact": impact,
                    "description": f"{title}. {impact}.",
                    "raised_at": raised.isoformat(),
                    "closed_at": closed.isoformat(),
                    "timeline": f"{raised:%H:%M} raised; {closed:%H:%M} resolved.",
                    "root_cause_category": category,
                    "root_cause": cause,
                    "contributing_factors": factors,
                    "remediation": remedy,
                    "workaround": WORKAROUND[category],
                }
            )
    return out


if __name__ == "__main__":
    print(json.dumps(rows(), indent=1))
