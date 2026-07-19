from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse

from app.api.routes.auth import router as auth_router
from app.api.routes.urls import router as urls_router
from app.core.config import settings
from app.db.session import SessionLocal
from app.models.click import Click
from app.models.url import URL


app = FastAPI(title=settings.app_name, version="1.0.0")
app.include_router(auth_router, prefix="/api")
app.include_router(urls_router, prefix="/api")


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/{short_code}", include_in_schema=False)
def redirect_short_url(short_code: str):
    db = SessionLocal()
    try:
        url = db.query(URL).filter(URL.short_code == short_code).one_or_none()

        if url is None:
            raise HTTPException(status_code=404, detail="Short URL not found")

        now = datetime.now(timezone.utc)
        if url.expires_at is not None and url.expires_at <= now:
            raise HTTPException(status_code=410, detail="Short URL has expired")

        url.click_count += 1
        url.last_accessed_at = now
        db.add(Click(url_id=url.id, ip_address=None, user_agent=None))
        db.commit()
        db.refresh(url)

        return RedirectResponse(url=url.original_url, status_code=307)
    finally:
        db.close()
