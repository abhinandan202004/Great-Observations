"""Application factory for the InfraWatch API."""

import asyncio
import os
from collections.abc import AsyncIterator, Mapping
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import create_async_engine

from infrawatch_api import (
    __version__,
    accounts,
    ai,
    apm,
    assist,
    attachments,
    auth,
    channels,
    dashboards,
    drafts,
    hosts,
    incidents,
    live,
    logs,
    oncall,
    otlp,
    query,
    runbooks,
    servicenow,
    silences,
    similar,
    slos,
    staleness,
    telemetry,
    traces,
    uptime,
)


class HealthResponse(BaseModel):
    """Liveness report returned by ``GET /health``."""

    status: Literal["ok"]
    service: str
    version: str


def refuse_example_secrets(env: Mapping[str, str]) -> None:
    """The secrets in .env.example are public, so a site on the internet must not run on them."""
    if not env.get("WEB_URL", "").startswith("https://"):
        return
    # DATABASE_URL and INGEST_API_KEYS hold theirs inside a longer value.
    if known := sorted(name for name, value in env.items() if "local-dev-" in value):
        raise RuntimeError(f"These still have their .env.example values: {', '.join(known)}")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    if len(app.state.jwt_secret) < 32:
        raise RuntimeError("JWT_SECRET must be at least 32 characters")
    refuse_example_secrets(os.environ)
    app.state.engine = create_async_engine(os.environ["DATABASE_URL"])
    app.state.hub = live.Hub(app.state.engine)
    listening = asyncio.create_task(
        app.state.hub.run(os.environ["DATABASE_URL"].replace("+asyncpg", ""))
    )
    yield
    listening.cancel()
    await app.state.engine.dispose()


def create_app() -> FastAPI:
    """Build and return the FastAPI application."""
    app = FastAPI(title="InfraWatch API", version=__version__, lifespan=lifespan)
    app.state.ingest_keys = tuple(
        key for key in os.environ.get("INGEST_API_KEYS", "").split(",") if key
    )
    app.state.change_webhook_secret = os.environ.get("CHANGE_WEBHOOK_SECRET", "")
    app.state.sign_in_limit = auth.SignInLimit()
    app.state.jwt_secret = os.environ.get("JWT_SECRET", "")
    app.include_router(telemetry.router)
    app.include_router(otlp.router)
    app.include_router(hosts.router)
    app.include_router(query.router)
    app.include_router(logs.router)
    app.include_router(traces.router)
    app.include_router(apm.router)
    app.include_router(staleness.router)
    app.include_router(auth.router)
    app.include_router(accounts.router)
    app.include_router(incidents.router)
    app.include_router(drafts.router)
    app.include_router(channels.router)
    app.include_router(servicenow.router)
    app.include_router(silences.router)
    app.include_router(uptime.router)
    app.include_router(slos.router)
    app.include_router(dashboards.router)
    app.include_router(oncall.router)
    app.include_router(attachments.router)
    app.include_router(runbooks.router)
    app.include_router(similar.router)
    app.include_router(ai.router)
    app.include_router(assist.router)
    app.include_router(live.router)

    @app.get("/health", tags=["operations"])
    def health() -> HealthResponse:
        """Report that the process is running."""
        return HealthResponse(status="ok", service="api", version=__version__)

    return app


app = create_app()
