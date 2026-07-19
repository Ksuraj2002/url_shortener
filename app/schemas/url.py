from datetime import datetime

from pydantic import BaseModel, Field


class URLCreateRequest(BaseModel):
    original_url: str = Field(min_length=5, max_length=4096)
    custom_alias: str | None = Field(default=None, min_length=3, max_length=32)
    expires_at: datetime | None = None


class URLUpdateRequest(BaseModel):
    original_url: str | None = Field(default=None, min_length=5, max_length=4096)
    custom_alias: str | None = Field(default=None, min_length=3, max_length=32)
    expires_at: datetime | None = None


class URLRead(BaseModel):
    id: int
    original_url: str
    short_code: str
    short_url: str
    is_custom_alias: bool
    expires_at: datetime | None
    click_count: int
    last_accessed_at: datetime | None
    created_at: datetime
    updated_at: datetime
    is_expired: bool


class URLAnalyticsRead(BaseModel):
    short_code: str
    click_count: int
    last_accessed_at: datetime | None
    expires_at: datetime | None
