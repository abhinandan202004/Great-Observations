"""Audit writer: one row per mutating call, written in the same transaction as the change."""

import json
from collections.abc import Mapping
from typing import Any
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection


async def record(
    conn: AsyncConnection,
    *,
    actor_id: UUID | None,
    action: str,
    target_type: str,
    target_id: str,
    detail: dict[str, str] | None = None,
) -> None:
    await conn.execute(
        text(
            "INSERT INTO audit_log (actor_id, action, target_type, target_id, detail) "
            "VALUES (:actor_id, :action, :target_type, :target_id, CAST(:detail AS jsonb))"
        ),
        {
            "actor_id": actor_id,
            "action": action,
            "target_type": target_type,
            "target_id": target_id,
            "detail": json.dumps(detail or {}),
        },
    )


def change(before: Mapping[str, Any] | None, after: Mapping[str, Any] | None) -> dict[str, str]:
    """An audit detail of before and after: ``from`` unless created, ``to`` unless deleted.

    An update names only the fields that changed; values are JSON, so the detail stays text.
    """
    keys = sorted({*(before or {}), *(after or {})})
    if before is not None and after is not None:
        keys = [key for key in keys if before.get(key) != after.get(key)]
    detail = {}
    if before is not None:
        detail["from"] = json.dumps({key: before.get(key) for key in keys}, default=str)
    if after is not None:
        detail["to"] = json.dumps({key: after.get(key) for key in keys}, default=str)
    return detail
