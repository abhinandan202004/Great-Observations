"""Rollups record each bucket's newest sample time, and hold all history.

``seen`` lets a rate divide by the real time between samples, so the bucket still filling is
not under-read. 0016 created the rollups empty with a three-hour refresh window, so samples
older than that were never rolled up; this rebuilds them from every raw sample still kept.

Revision ID: 0018
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0018"
down_revision: str | None = "0017"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


MINUTES = """
    CREATE MATERIALIZED VIEW metrics_1m
    WITH (timescaledb.continuous, timescaledb.materialized_only = false) AS
    SELECT time_bucket(INTERVAL '1 minute', time) AS bucket, service_id, metric, attrs,
           avg(value) AS avg, min(value) AS min, max(value) AS max, sum(value) AS sum,
           count(*) AS count, last(value, time) AS last /* seen */
    FROM metric_samples GROUP BY bucket, service_id, metric, attrs
    WITH NO DATA
"""
HOURS = """
    CREATE MATERIALIZED VIEW metrics_1h
    WITH (timescaledb.continuous, timescaledb.materialized_only = false) AS
    SELECT time_bucket(INTERVAL '1 hour', bucket) AS bucket, service_id, metric, attrs,
           sum(sum) / sum(count) AS avg, min(min) AS min, max(max) AS max, sum(sum) AS sum,
           sum(count) AS count, last(last, bucket) AS last /* seen */
    FROM metrics_1m GROUP BY 1, service_id, metric, attrs
    WITH NO DATA
"""


def rollups(seen: bool) -> None:
    op.execute("DROP MATERIALIZED VIEW IF EXISTS metrics_1h")
    op.execute("DROP MATERIALIZED VIEW IF EXISTS metrics_1m")
    op.execute(MINUTES.replace("/* seen */", ", max(time) AS seen" if seen else ""))
    op.execute(HOURS.replace("/* seen */", ", max(seen) AS seen" if seen else ""))
    # Backfill before any policy exists: a policy's first job starts at once and would refresh
    # the same rollup concurrently ("could not refresh ... due to a concurrent refresh").
    # A refresh cannot run inside a transaction; the finer rollup feeds the coarser one.
    with op.get_context().autocommit_block():
        for view, lag in (("metrics_1m", "1 minute"), ("metrics_1h", "1 hour")):
            op.execute(
                f"CALL refresh_continuous_aggregate('{view}', NULL, now() - INTERVAL '{lag}')"
            )
    op.execute(
        "SELECT add_continuous_aggregate_policy('metrics_1m', start_offset => INTERVAL '3 hours', "
        "end_offset => INTERVAL '1 minute', schedule_interval => INTERVAL '1 minute')"
    )
    op.execute("SELECT add_retention_policy('metrics_1m', INTERVAL '90 days')")
    op.execute(
        "SELECT add_continuous_aggregate_policy('metrics_1h', start_offset => INTERVAL '1 day', "
        "end_offset => INTERVAL '1 hour', schedule_interval => INTERVAL '30 minutes')"
    )
    op.execute("SELECT add_retention_policy('metrics_1h', INTERVAL '1 year')")


def upgrade() -> None:
    rollups(seen=True)


def downgrade() -> None:
    rollups(seen=False)
