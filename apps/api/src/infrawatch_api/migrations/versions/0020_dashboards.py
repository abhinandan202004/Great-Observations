"""Shared, named dashboards replace each user's own layout; three come prebuilt.

A panel holds up to five queries in the explorer's compact form ({"s", "m", "a", "r", "g", "f"}).
"$service" as a service, or "host.name=$host" as a filter, makes the dashboard offer a picker.

Revision ID: 0020
"""

import json
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0020"
down_revision: str | None = "0019"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _host(metric: str) -> dict[str, str]:
    return {"s": "demo-host", "m": metric, "f": "host.name=$host"}


def _fleet(metric: str) -> dict[str, str]:
    return {"s": "demo-host", "m": metric, "g": "host.name"}


def _service(metric: str) -> dict[str, str]:
    return {"s": "$service", "m": metric}


PREBUILT = {
    "Host overview": [
        {"title": "CPU", "kind": "gauge", "max": 100, "queries": [_host("cpu_percent")]},
        {"title": "Memory", "kind": "gauge", "max": 100, "queries": [_host("memory_percent")]},
        {"title": "Disk", "kind": "gauge", "max": 100, "queries": [_host("disk_percent")]},
        {
            "title": "CPU and memory",
            "kind": "line",
            "queries": [_host("cpu_percent"), _host("memory_percent")],
        },
        {"title": "Load, 1 minute", "kind": "line", "queries": [_host("load1")]},
        {
            "title": "Network",
            "kind": "area",
            "queries": [_host("net_recv_bytes_per_s"), _host("net_sent_bytes_per_s")],
        },
    ],
    "Fleet": [
        {"title": "CPU by host", "kind": "line", "queries": [_fleet("cpu_percent")]},
        {"title": "Memory by host", "kind": "line", "queries": [_fleet("memory_percent")]},
        {"title": "Disk by host", "kind": "table", "queries": [_fleet("disk_percent")]},
    ],
    "Service overview": [
        {"title": "Requests", "kind": "stat", "queries": [_service("request_rate_per_s")]},
        {"title": "Errors", "kind": "stat", "queries": [_service("error_rate_percent")]},
        {"title": "Latency, 95th", "kind": "stat", "queries": [_service("latency_p95_ms")]},
        {
            "title": "Requests per second",
            "kind": "line",
            "queries": [_service("request_rate_per_s")],
        },
        {"title": "Error rate", "kind": "line", "queries": [_service("error_rate_percent")]},
        {
            "title": "Latency, 95th percentile",
            "kind": "line",
            "queries": [_service("latency_p95_ms")],
        },
    ],
}


def upgrade() -> None:
    op.create_table(
        "dashboards",
        sa.Column("id", sa.Uuid, primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("title", sa.Text, nullable=False, unique=True),
        # NULL for the prebuilt ones, which only an Admin may change.
        sa.Column(
            "owner_id", sa.Uuid, sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
        ),
        sa.Column("panels", postgresql.JSONB, nullable=False),  # the API checks the shape
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    insert = sa.text(
        "INSERT INTO dashboards (title, panels) VALUES (:title, CAST(:panels AS jsonb))"
    )
    for title, panels in PREBUILT.items():
        op.get_bind().execute(insert, {"title": title, "panels": json.dumps(panels)})
    # Each user's own layout becomes their dashboard: one line panel per metric they had.
    op.execute(
        "INSERT INTO dashboards (title, owner_id, panels, updated_at) "
        "SELECT u.display_name || '''s dashboard', l.user_id, "
        "COALESCE((SELECT jsonb_agg(jsonb_build_object('title', p->>'metric', 'kind', 'line', "
        "'queries', jsonb_build_array(jsonb_build_object('s', p->>'service', 'm', p->>'metric')))"
        " ORDER BY n) FROM jsonb_array_elements(l.panels) WITH ORDINALITY AS e(p, n)), '[]'), "
        "l.updated_at FROM dashboard_layouts l JOIN users u ON u.id = l.user_id "
        "ON CONFLICT (title) DO NOTHING"
    )
    op.drop_table("dashboard_layouts")


def downgrade() -> None:
    op.create_table(
        "dashboard_layouts",
        sa.Column("user_id", sa.Uuid, sa.ForeignKey("users.id"), primary_key=True),
        sa.Column("panels", postgresql.JSONB, nullable=False),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    op.drop_table("dashboards")
