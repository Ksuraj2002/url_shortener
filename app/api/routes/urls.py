from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.url import URL
from app.schemas.url import URLAnalyticsRead, URLCreateRequest, URLRead, URLUpdateRequest
from app.services.url_service import create_url, delete_url, get_user_url, serialize_url, update_url


router = APIRouter(prefix="/urls", tags=["urls"])


@router.post("", response_model=URLRead, status_code=status.HTTP_201_CREATED)
def create_short_url(payload: URLCreateRequest, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    url = create_url(db, current_user.id, payload)
    return serialize_url(url)


@router.get("", response_model=list[URLRead])
def list_urls(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    urls = db.query(URL).filter(URL.user_id == current_user.id).order_by(URL.created_at.desc()).all()
    return [serialize_url(url) for url in urls]


@router.patch("/{short_code}", response_model=URLRead)
def modify_url(short_code: str, payload: URLUpdateRequest, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    url = get_user_url(db, current_user.id, short_code)
    updated_url = update_url(db, url, payload)
    return serialize_url(updated_url)


@router.delete("/{short_code}", status_code=status.HTTP_204_NO_CONTENT)
def remove_url(short_code: str, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    url = get_user_url(db, current_user.id, short_code)
    delete_url(db, url)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{short_code}/analytics", response_model=URLAnalyticsRead)
def url_analytics(short_code: str, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    url = get_user_url(db, current_user.id, short_code)
    return URLAnalyticsRead(
        short_code=url.short_code,
        click_count=url.click_count,
        last_accessed_at=url.last_accessed_at,
        expires_at=url.expires_at,
    )
