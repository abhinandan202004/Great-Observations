"""Named, shared dashboards: panels of explorer queries, in display order.

Anyone who may view telemetry may read and create dashboards. Its owner or an Admin may change
or delete one; the prebuilt dashboards have no owner, so only an Admin changes them.
"""

import json
from datetime import datetime
from typing import Annotated, Any, Literal, Self
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import Row, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncConnection

from infrawatch_api import access
from infrawatch_api.access import require
from infrawatch_api.audit import record
from infrawatch_core.policy import Capability, allows

router = APIRouter(tags=["dashboards"])
VIEWER = Depends(require(Capability.VIEW_TELEMETRY))

MAX_PANELS = 24
MAX_QUERIES = 5  # as the explorer allows on one chart
Kind = Literal["line", "area", "bar", "stat", "gauge", "table"]
Short = Annotated[str, Field(min_length=1, max_length=100)]


class PanelQuery(BaseModel):
    """The explorer's compact query: service, metric, aggregate, rate, group by, filter."""

    model_config = ConfigDict(extra="forbid")
    s: Short
    m: Short
    a: Literal["avg", "min", "max", "sum", "count", "p95"] | None = None
    r: Literal[1] | None = None
    g: Annotated[str, Field(max_length=100)] | None = None
    f: Annotated[str, Field(max_length=200)] | None = None


class Panel(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: Short
    kind: Kind
    max: Annotated[float, Field(gt=0)] | None = None  # a gauge's full scale
    queries: Annotated[list[PanelQuery], Field(min_length=1, max_length=MAX_QUERIES)]

    @model_validator(mode="after")
    def gauge_has_a_scale(self) -> Self:
        if self.kind == "gauge" and self.max is None:
            raise ValueError("A gauge panel needs a max")
        return self


class DashboardIn(BaseModel):
    title: Short
    panels: Annotated[list[Panel], Field(max_length=MAX_PANELS)]


class Summary(BaseModel):
    id: UUID
    title: str
    owner: str | None  # None for a prebuilt dashboard
    can_edit: bool
    updated_at: datetime


class Dashboard(Summary):
    panels: list[Panel]


SELECT = (
    "SELECT d.id, d.title, d.owner_id, u.display_name AS owner, d.panels, d.updated_at "
    "FROM dashboards d LEFT JOIN users u ON u.id = d.owner_id"
)


async def _may_edit(request: Request, user: UUID, owner: UUID | None) -> bool:
    if owner == user:
        return True
    return allows(await access.load_roles(request, user), Capability.MANAGE_USERS_TEAMS_RULES)


async def _load(conn: AsyncConnection, dashboard_id: UUID, *, lock: bool = False) -> Row[Any]:
    row = (
        await conn.execute(
            text(f"{SELECT} WHERE d.id = :id{' FOR UPDATE OF d' if lock else ''}"),
            {"id": dashboard_id},
        )
    ).first()
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No such dashboard")
    return row


async def _editable(
    conn: AsyncConnection, request: Request, user: UUID, dashboard_id: UUID
) -> Row[Any]:
    row = await _load(conn, dashboard_id, lock=True)
    if not await _may_edit(request, user, row.owner_id):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Only its owner or an Admin may change it")
    return row


async def _write(conn: AsyncConnection, sql: str, params: dict[str, object]) -> UUID:
    try:
        return UUID(str(await conn.scalar(text(sql), params)))
    except IntegrityError as error:
        raise HTTPException(
            status.HTTP_409_CONFLICT, "A dashboard with this title already exists"
        ) from error


@router.get("/dashboards")
async def list_dashboards(request: Request, user: Annotated[UUID, VIEWER]) -> list[Summary]:
    admin = await _may_edit(request, user, None)
    async with request.app.state.engine.connect() as conn:
        rows = await conn.execute(text(f"{SELECT} ORDER BY d.owner_id IS NOT NULL, d.title"))
        return [Summary(**r._mapping, can_edit=admin or r.owner_id == user) for r in rows]


@router.get("/dashboards/{dashboard_id}")
async def get_dashboard(
    dashboard_id: UUID, request: Request, user: Annotated[UUID, VIEWER]
) -> Dashboard:
    async with request.app.state.engine.connect() as conn:
        row = await _load(conn, dashboard_id)
    return Dashboard(**row._mapping, can_edit=await _may_edit(request, user, row.owner_id))


@router.post("/dashboards", status_code=status.HTTP_201_CREATED)
async def create_dashboard(
    body: DashboardIn, request: Request, user: Annotated[UUID, VIEWER]
) -> Dashboard:
    async with request.app.state.engine.begin() as conn:
        dashboard_id = await _write(
            conn,
            "INSERT INTO dashboards (title, owner_id, panels) "
            "VALUES (:title, :owner, CAST(:panels AS jsonb)) RETURNING id",
            {"title": body.title, "owner": user, "panels": _panels(body)},
        )
        await record(
            conn,
            actor_id=user,
            action="dashboard.create",
            target_type="dashboard",
            target_id=str(dashboard_id),
            detail={"title": body.title},
        )
        return Dashboard(**(await _load(conn, dashboard_id))._mapping, can_edit=True)


@router.put("/dashboards/{dashboard_id}")
async def update_dashboard(
    dashboard_id: UUID, body: DashboardIn, request: Request, user: Annotated[UUID, VIEWER]
) -> Dashboard:
    async with request.app.state.engine.begin() as conn:
        before = await _editable(conn, request, user, dashboard_id)
        await _write(
            conn,
            "UPDATE dashboards SET title = :title, panels = CAST(:panels AS jsonb), "
            "updated_at = now() WHERE id = :id RETURNING id",
            {"id": dashboard_id, "title": body.title, "panels": _panels(body)},
        )
        await record(
            conn,
            actor_id=user,
            action="dashboard.update",
            target_type="dashboard",
            target_id=str(dashboard_id),
            detail={"from": before.title, "to": body.title, "panels": str(len(body.panels))},
        )
        return Dashboard(**(await _load(conn, dashboard_id))._mapping, can_edit=True)


@router.delete("/dashboards/{dashboard_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_dashboard(
    dashboard_id: UUID, request: Request, user: Annotated[UUID, VIEWER]
) -> None:
    async with request.app.state.engine.begin() as conn:
        found = await _editable(conn, request, user, dashboard_id)
        await conn.execute(text("DELETE FROM dashboards WHERE id = :id"), {"id": dashboard_id})
        await record(
            conn,
            actor_id=user,
            action="dashboard.delete",
            target_type="dashboard",
            target_id=str(dashboard_id),
            detail={"title": found.title},
        )


def _panels(body: DashboardIn) -> str:
    return json.dumps([p.model_dump(exclude_none=True) for p in body.panels])
