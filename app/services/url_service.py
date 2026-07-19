from __future__ import annotations

from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.url import URL
from app.schemas.url import URLCreateRequest, URLRead, URLUpdateRequest
from app.utils.short_code import generate_short_code
from app.utils.validators import RESERVED_SHORT_CODES, validate_alias


def _is_expired(url: URL) -> bool:
    return url.expires_at is not None and url.expires_at <= datetime.now(timezone.utc)


def _public_short_url(short_code: str) -> str:
    return f"{settings.base_url.rstrip('/')}/{short_code}"


def _normalize_datetime(value: datetime | None) -> datetime | None:
    if value is not None and value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value


def serialize_url(url: URL) -> URLRead:
    return URLRead(
        id=url.id,
        original_url=url.original_url,
        short_code=url.short_code,
        short_url=_public_short_url(url.short_code),
        is_custom_alias=url.is_custom_alias,
        expires_at=url.expires_at,
        click_count=url.click_count,
        last_accessed_at=url.last_accessed_at,
        created_at=url.created_at,
        updated_at=url.updated_at,
        is_expired=_is_expired(url),
    )


def _ensure_unique_code(db: Session, short_code: str) -> None:
    existing = db.query(URL.id).filter(URL.short_code == short_code).one_or_none()
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Short code already exists.")


def _generate_available_code(db: Session) -> str:
    for _ in range(20):
        candidate = generate_short_code(settings.short_code_length)
        if candidate not in RESERVED_SHORT_CODES and db.query(URL.id).filter(URL.short_code == candidate).one_or_none() is None:
            return candidate
    raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Could not generate a unique short code.")


def create_url(db: Session, user_id: int, payload: URLCreateRequest) -> URL:
    original_url = payload.original_url
    expires_at = _normalize_datetime(payload.expires_at)
    if expires_at is not None and expires_at <= datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Expiration must be in the future.")

    if payload.custom_alias is not None:
        try:
            short_code = validate_alias(payload.custom_alias)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
        _ensure_unique_code(db, short_code)
        is_custom_alias = True
    else:
        short_code = _generate_available_code(db)
        is_custom_alias = False

    url = URL(
        user_id=user_id,
        original_url=original_url,
        short_code=short_code,
        is_custom_alias=is_custom_alias,
        expires_at=expires_at,
    )
    db.add(url)
    db.commit()
    db.refresh(url)
    return url


def get_user_url(db: Session, user_id: int, short_code: str) -> URL:
    url = db.query(URL).filter(URL.user_id == user_id, URL.short_code == short_code).one_or_none()
    if url is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Short URL not found.")
    return url


def update_url(db: Session, url: URL, payload: URLUpdateRequest) -> URL:
    expires_at = _normalize_datetime(payload.expires_at)

    if payload.original_url is not None:
        url.original_url = payload.original_url

    if expires_at is not None:
        if expires_at <= datetime.now(timezone.utc):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Expiration must be in the future.")
        url.expires_at = expires_at

    if payload.custom_alias is not None:
        try:
            short_code = validate_alias(payload.custom_alias)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
        if short_code != url.short_code:
            _ensure_unique_code(db, short_code)
            url.short_code = short_code
            url.is_custom_alias = True

    db.commit()
    db.refresh(url)
    return url


def delete_url(db: Session, url: URL) -> None:
    db.delete(url)
    db.commit()
