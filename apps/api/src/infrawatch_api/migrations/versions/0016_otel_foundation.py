"""OpenTelemetry foundation: labels on samples, logs and alerts; hosts, spans and metric rollups.

A series is now (service, metric, attrs). Rollups are continuous aggregates so long ranges read
minute or hour buckets instead of raw samples.

Revision ID: 0016
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0016"
down_revision: str | None = "0015"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("ALTER TABLE metric_samples ADD COLUMN attrs jsonb NOT NULL DEFAULT '{}'")
    op.execute("ALTER TABLE metric_samples DROP CONSTRAINT metric_samples_pkey")
    op.execute("ALTER TABLE metric_samples ADD PRIMARY KEY (service_id, metric, attrs, time)")
    op.execute(
        "ALTER TABLE metric_samples SET (timescaledb.compress, "
        "timescaledb.compress_segmentby = 'service_id, metric', "
        "timescaledb.compress_orderby = 'attrs, time DESC')"
    )
    op.execute("SELECT add_compression_policy('metric_samples', INTERVAL '1 day')")

    op.execute(
        """
        CREATE MATERIALIZED VIEW metrics_1m
        WITH (timescaledb.continuous, timescaledb.materialized_only = false) AS
        SELECT time_bucket(INTERVAL '1 minute', time) AS bucket, service_id, metric, attrs,
               avg(value) AS avg, min(value) AS min, max(value) AS max, sum(value) AS sum,
               count(*) AS count, last(value, time) AS last
        FROM metric_samples GROUP BY bucket, service_id, metric, attrs
        WITH NO DATA
        """
    )
    op.execute(
        "SELECT add_continuous_aggregate_policy('metrics_1m', start_offset => INTERVAL '3 hours', "
        "end_offset => INTERVAL '1 minute', schedule_interval => INTERVAL '1 minute')"
    )
    op.execute("SELECT add_retention_policy('metrics_1m', INTERVAL '90 days')")
    op.execute(
        """
        CREATE MATERIALIZED VIEW metrics_1h
        WITH (timescaledb.continuous, timescaledb.materialized_only = false) AS
        SELECT time_bucket(INTERVAL '1 hour', bucket) AS bucket, service_id, metric, attrs,
               sum(sum) / sum(count) AS avg, min(min) AS min, max(max) AS max, sum(sum) AS sum,
               sum(count) AS count, last(last, bucket) AS last
        FROM metrics_1m GROUP BY 1, service_id, metric, attrs
        WITH NO DATA
        """
    )
    op.execute(
        "SELECT add_continuous_aggregate_policy('metrics_1h', start_offset => INTERVAL '1 day', "
        "end_offset => INTERVAL '1 hour', schedule_interval => INTERVAL '30 minutes')"
    )
    op.execute("SELECT add_retention_policy('metrics_1h', INTERVAL '1 year')")

    op.execute(
        "ALTER TABLE log_entries ADD COLUMN attrs jsonb NOT NULL DEFAULT '{}', "
        "ADD COLUMN trace_id text, ADD COLUMN span_id text"
    )
    op.execute("CREATE INDEX ix_log_entries_trace_id ON log_entries (trace_id)")

    # One open draft per rule and series, so each host breaching a rule gets its own alert.
    op.execute("ALTER TABLE alerts ADD COLUMN attrs jsonb NOT NULL DEFAULT '{}'")
    op.execute("DROP INDEX uq_alerts_one_draft_per_rule")
    op.execute(
        "CREATE UNIQUE INDEX uq_alerts_one_draft_per_series ON alerts (rule_id, attrs) "
        "WHERE state = 'draft'"
    )

    # Inventory, from the resource attributes each host reports with its telemetry.
    op.execute(
        """
        CREATE TABLE hosts (
            name text PRIMARY KEY,
            attrs jsonb NOT NULL DEFAULT '{}',
            first_seen timestamptz NOT NULL,
            last_seen timestamptz NOT NULL
        )
        """
    )

    op.execute(
        """
        CREATE TABLE spans (
            trace_id text NOT NULL,
            span_id text NOT NULL,
            parent_span_id text,
            service_id uuid NOT NULL REFERENCES services (id),
            name text NOT NULL,
            kind text NOT NULL CHECK (kind IN
                ('unspecified', 'internal', 'server', 'client', 'producer', 'consumer')),
            start_time timestamptz NOT NULL,
            duration_ns bigint NOT NULL CHECK (duration_ns >= 0),
            status text NOT NULL CHECK (status IN ('unset', 'ok', 'error')),
            status_message text,
            attrs jsonb NOT NULL DEFAULT '{}',
            events jsonb NOT NULL DEFAULT '[]',
            PRIMARY KEY (trace_id, span_id, start_time)
        )
        """
    )
    op.execute("SELECT create_hypertable('spans', by_range('start_time', INTERVAL '1 day'))")
    op.execute("SELECT add_retention_policy('spans', INTERVAL '7 days')")
    op.execute("CREATE INDEX ix_spans_service_time ON spans (service_id, start_time DESC)")
    op.execute(
        "CREATE INDEX ix_spans_service_name_time ON spans (service_id, name, start_time DESC)"
    )

    # Services an OpenTelemetry sender names before anyone registered them land here.
    op.execute(
        "INSERT INTO teams (name, group_email) VALUES ('Unassigned', "
        "'unassigned@infrawatch.invalid') ON CONFLICT DO NOTHING"
    )


def downgrade() -> None:
    op.execute("DROP TABLE spans")
    op.execute("DROP TABLE hosts")
    op.execute("DROP INDEX uq_alerts_one_draft_per_series")
    op.execute("ALTER TABLE alerts DROP COLUMN attrs")
    op.execute(
        "CREATE UNIQUE INDEX uq_alerts_one_draft_per_rule ON alerts (rule_id) WHERE state = 'draft'"
    )
    op.execute("DROP INDEX ix_log_entries_trace_id")
    op.execute(
        "ALTER TABLE log_entries DROP COLUMN attrs, DROP COLUMN trace_id, DROP COLUMN span_id"
    )
    op.execute("DROP MATERIALIZED VIEW metrics_1h")
    op.execute("DROP MATERIALIZED VIEW metrics_1m")
    op.execute("SELECT remove_compression_policy('metric_samples')")
    op.execute("SELECT decompress_chunk(c, true) FROM show_chunks('metric_samples') c")
    op.execute("ALTER TABLE metric_samples SET (timescaledb.compress = false)")
    op.execute("ALTER TABLE metric_samples DROP CONSTRAINT metric_samples_pkey")
    # Without labels, series that shared a timestamp collide: keep one sample of each.
    op.execute(
        "DELETE FROM metric_samples a USING metric_samples b WHERE a.service_id = b.service_id "
        "AND a.metric = b.metric AND a.time = b.time AND a.attrs::text > b.attrs::text"
    )
    op.execute("ALTER TABLE metric_samples DROP COLUMN attrs")
    op.execute("ALTER TABLE metric_samples ADD PRIMARY KEY (service_id, metric, time)")
