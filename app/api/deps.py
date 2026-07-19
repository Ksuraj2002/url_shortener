from __future__ import annotations

from functools import lru_cache
from datetime import datetime, timezone

from redis import Redis
from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import decode_access_token
from app.db.session import get_db_session
from app.models.user import User


@lru_cache
def get_redis_client() -> Redis:
    return Redis.from_url(settings.redis_url, decode_responses=True)


def _revoked_token_key(jti: str) -> str:
    return f"revoked_token:{jti}"


def get_db(db: Session = Depends(get_db_session)) -> Session:
    return db


def get_current_token_payload(authorization: str | None = Header(default=None)) -> dict:
    if authorization is None:
        raise HTTPException(status_code=401, detail="Missing Authorization header.")

    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=401, detail="Invalid Authorization header.")

    try:
        payload = decode_access_token(token)
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid or expired token.") from exc

    if payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Invalid token type.")

    jti = payload.get("jti")
    if not jti:
        raise HTTPException(status_code=401, detail="Invalid token payload.")

    if get_redis_client().get(_revoked_token_key(jti)) is not None:
        raise HTTPException(status_code=401, detail="Token has been revoked.")

    return payload


def get_current_user(db: Session = Depends(get_db), payload: dict = Depends(get_current_token_payload)) -> User:
    try:
        user_id = int(payload["sub"])
    except (KeyError, ValueError) as exc:
        raise HTTPException(status_code=401, detail="Invalid token payload.") from exc

    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="User not found.")
    return user


def revoke_token(payload: dict) -> None:
    jti = payload.get("jti")
    exp = payload.get("exp")
    if not jti or exp is None:
        raise HTTPException(status_code=401, detail="Invalid token payload.")

    expires_at = datetime.fromtimestamp(exp, tz=timezone.utc)
    ttl_seconds = max(1, int((expires_at - datetime.now(timezone.utc)).total_seconds()))
    get_redis_client().setex(_revoked_token_key(jti), ttl_seconds, "1")
