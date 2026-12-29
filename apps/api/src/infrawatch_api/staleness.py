"""Services that have gone quiet, as the worker's staleness job flagged them (M15, G6.10)."""

from datetime import datetime

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel
from sqlalchemy import text

from infrawatch_api.access import require
from infrawatch_core.policy import Capability
from infrawatch_core.staleness import Reason

router = APIRouter(tags=["services"])


class ServiceFlag(BaseModel):
    service: str
    team: str
    reason: Reason
    last_seen: datetime | None  # null: never recorded
    flagged_at: datetime


@router.get("/service-flags", dependencies=[Depends(require(Capability.VIEW_TELEMETRY))])
async def service_flags(request: Request) -> list[ServiceFlag]:
    async with request.app.state.engine.connect() as conn:
        rows = await conn.execute(
            text(
                "SELECT s.name AS service, t.name AS team, f.reason, f.last_seen, f.flagged_at "
                "FROM service_flags f JOIN services s ON s.id = f.service_id "
                "JOIN teams t ON t.id = s.team_id ORDER BY s.name, f.reason"
            )
        )
        return [ServiceFlag.model_validate(row, from_attributes=True) for row in rows]
