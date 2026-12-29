"""Local accounts: login, short-lived access tokens and rotating refresh tokens."""

import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated, Literal
from uuid import UUID, uuid4

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

from infrawatch_api.audit import record

router = APIRouter(tags=["auth"])

ACCESS_TTL = timedelta(minutes=15)
REFRESH_TTL = timedelta(days=14)
REFRESH_COOKIE = "infrawatch_refresh"
# A cross-site form cannot send a custom header without a preflight, so this is the CSRF guard.
CSRF_HEADER = "X-InfraWatch-Request"

MAX_FAILURES = 10
FAILURE_WINDOW = timedelta(minutes=15)

hasher = PasswordHasher()
# Checked when the email is unknown, so a wrong email costs the same time as a wrong password.
DUMMY_HASH = hasher.hash("unused")
bearer = HTTPBearer(auto_error=False)


class SignInLimit:
    """Refuses an email's sign-ins after ten failures in fifteen minutes, whoever sent them.

    shortcut: counted in this process, so a restart forgets and a second API process would count
    apart; move it to the database when either matters.
    """

    def __init__(self) -> None:
        self._failures: dict[str, list[datetime]] = {}

    def blocked(self, email: str, now: datetime) -> bool:
        return len(self._recent(email.lower(), now)) >= MAX_FAILURES

    def failed(self, email: str, now: datetime) -> None:
        if len(self._failures) >= 10_000:  # invented emails must not fill the memory
            self._failures = {e: t for e in self._failures if (t := self._recent(e, now))}
        self._failures[email.lower()] = [*self._recent(email.lower(), now), now]

    def succeeded(self, email: str) -> None:
        self._failures.pop(email.lower(), None)

    def _recent(self, email: str, now: datetime) -> list[datetime]:
        return [t for t in self._failures.get(email, []) if now - t < FAILURE_WINDOW]


class LoginRequest(BaseModel):
    email: str = Field(min_length=1, max_length=254)
    password: str = Field(min_length=1, max_length=256)


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"  # noqa: S105 (OAuth field name, not a secret)
    expires_in: int = int(ACCESS_TTL.total_seconds())


class Me(BaseModel):
    id: UUID
    email: str
    display_name: str


def hash_password(password: str) -> str:
    return hasher.hash(password)


def check_password(stored: str | None, password: str) -> bool:
    try:
        matches = hasher.verify(stored or DUMMY_HASH, password)
    except (VerificationError, InvalidHashError):
        return False
    return matches and stored is not None


def issue_access_token(user_id: UUID, secret: str, now: datetime) -> str:
    claims = {"sub": str(user_id), "iat": now, "exp": now + ACCESS_TTL}
    return jwt.encode(claims, secret, algorithm="HS256")


def read_access_token(token: str, secret: str) -> UUID:
    claims = jwt.decode(token, secret, algorithms=["HS256"], options={"require": ["exp", "sub"]})
    return UUID(claims["sub"])


def _hash_refresh(token: str) -> str:
    # Tokens are random 256-bit values: a fast hash only keeps them out of the database.
    return hashlib.sha256(token.encode()).hexdigest()


async def _start_session(
    conn: AsyncConnection, request: Request, response: Response, user_id: UUID, family: UUID
) -> TokenResponse:
    refresh = secrets.token_urlsafe(32)
    await conn.execute(
        text(
            "INSERT INTO refresh_tokens (user_id, family_id, token_hash, expires_at) "
            "VALUES (:user_id, :family, :hash, :expires_at)"
        ),
        {
            "user_id": user_id,
            "family": family,
            "hash": _hash_refresh(refresh),
            "expires_at": datetime.now(UTC) + REFRESH_TTL,
        },
    )
    response.set_cookie(
        REFRESH_COOKIE,
        refresh,
        max_age=int(REFRESH_TTL.total_seconds()),
        httponly=True,
        secure=True,
        samesite="strict",
        path="/",
    )
    access = issue_access_token(user_id, request.app.state.jwt_secret, datetime.now(UTC))
    return TokenResponse(access_token=access)


def _require_csrf_header(request: Request) -> None:
    if request.headers.get(CSRF_HEADER) != "1":
        raise HTTPException(status.HTTP_403_FORBIDDEN, f"{CSRF_HEADER} header required")


@router.post("/auth/login", response_model=TokenResponse)
async def login(body: LoginRequest, request: Request, response: Response) -> TokenResponse:
    limit: SignInLimit = request.app.state.sign_in_limit
    now = datetime.now(UTC)
    if limit.blocked(body.email, now):
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS,
            "Too many failed sign-ins for this account. Try again in 15 minutes.",
        )
    engine = request.app.state.engine
    async with engine.begin() as conn:
        row = (
            await conn.execute(
                text("SELECT id, password_hash FROM users WHERE email = :email"),
                {"email": body.email},
            )
        ).first()
        if row is None or not check_password(row.password_hash, body.password):
            limit.failed(body.email, now)
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong email or password")
        limit.succeeded(body.email)
        await record(
            conn, actor_id=row.id, action="auth.login", target_type="user", target_id=str(row.id)
        )
        return await _start_session(conn, request, response, row.id, uuid4())


@router.post("/auth/refresh", response_model=TokenResponse)
async def refresh(request: Request, response: Response) -> TokenResponse:
    _require_csrf_header(request)
    token = request.cookies.get(REFRESH_COOKIE)
    if not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Sign in again")
    engine = request.app.state.engine
    async with engine.begin() as conn:
        row = (
            await conn.execute(
                text(
                    "SELECT user_id, family_id, expires_at, revoked_at FROM refresh_tokens "
                    "WHERE token_hash = :hash FOR UPDATE"
                ),
                {"hash": _hash_refresh(token)},
            )
        ).first()
        if row is None or row.expires_at <= datetime.now(UTC):
            usable = False
        elif row.revoked_at is not None:
            await record(
                conn,
                actor_id=row.user_id,
                action="auth.refresh_reuse",
                target_type="login",
                target_id=str(row.family_id),
            )
            # A rotated token came back: someone else holds a copy, so the whole login ends.
            await conn.execute(
                text(
                    "UPDATE refresh_tokens SET revoked_at = now() "
                    "WHERE family_id = :family AND revoked_at IS NULL"
                ),
                {"family": row.family_id},
            )
            usable = False
        else:
            await conn.execute(
                text("UPDATE refresh_tokens SET revoked_at = now() WHERE token_hash = :hash"),
                {"hash": _hash_refresh(token)},
            )
            usable = True
    # Outside the transaction above: raising inside it would roll the revocations back.
    if not usable:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Sign in again")
    async with engine.begin() as conn:
        await record(
            conn,
            actor_id=row.user_id,
            action="auth.refresh",
            target_type="login",
            target_id=str(row.family_id),
        )
        return await _start_session(conn, request, response, row.user_id, row.family_id)


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(request: Request, response: Response) -> None:
    _require_csrf_header(request)
    token = request.cookies.get(REFRESH_COOKIE)
    if token:
        async with request.app.state.engine.begin() as conn:
            owner = (
                await conn.execute(
                    text("SELECT user_id, family_id FROM refresh_tokens WHERE token_hash = :hash"),
                    {"hash": _hash_refresh(token)},
                )
            ).first()
            if owner is not None:
                await conn.execute(
                    text(
                        "UPDATE refresh_tokens SET revoked_at = now() "
                        "WHERE family_id = :family AND revoked_at IS NULL"
                    ),
                    {"family": owner.family_id},
                )
                await record(
                    conn,
                    actor_id=owner.user_id,
                    action="auth.logout",
                    target_type="login",
                    target_id=str(owner.family_id),
                )
    response.delete_cookie(REFRESH_COOKIE, path="/", secure=True, httponly=True, samesite="strict")


def current_user_id(
    request: Request, credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]
) -> UUID:
    if credentials is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Sign in again")
    try:
        return read_access_token(credentials.credentials, request.app.state.jwt_secret)
    except (jwt.PyJWTError, ValueError) as error:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Sign in again") from error


@router.get("/auth/me", response_model=Me)
async def me(request: Request, user_id: Annotated[UUID, Depends(current_user_id)]) -> Me:
    async with request.app.state.engine.connect() as conn:
        row = (
            await conn.execute(
                text("SELECT id, email, display_name FROM users WHERE id = :id"), {"id": user_id}
            )
        ).first()
    if row is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Sign in again")
    return Me(id=row.id, email=row.email, display_name=row.display_name)
