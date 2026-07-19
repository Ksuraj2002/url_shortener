from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "URL Shortener API"
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/url_shortener"
    jwt_secret_key: str = "test-project"
    jwt_algorithm: str = "HS256"
    jwt_issuer: str = "url-shortener-api"
    access_token_expire_minutes: int = 60
    base_url: str = "http://localhost:8000"
    redis_url: str = "redis://localhost:6379/0"
    short_code_length: int = 7


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
