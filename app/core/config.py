from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "VIDEO_RECSYS"
    app_env: str = Field(default="local", alias="APP_ENV")
    api_prefix: str = "/api/v1"

    db_user: str = Field(default="postgres", alias="DB_USER")
    db_password: str = Field(default="postgres", alias="DB_PASSWORD")
    db_host: str = Field(default="localhost", alias="DB_HOST")
    db_port: int = Field(default=5432, alias="DB_PORT")
    db_name: str = Field(default="pinlm", alias="DB_NAME")

    redis_host: str = Field(default="localhost", alias="REDIS_HOST")
    redis_port: int = Field(default=6379, alias="REDIS_PORT")
    redis_db: int = Field(default=0, alias="REDIS_DB")

    recommendation_pool_size: int = 500
    recommendation_response_size: int = 10
    worker_min_candidate_count: int = 100
    worker_retry_attempts: int = 3
    worker_schedule_hour: int = Field(default=6, alias="WORKER_SCHEDULE_HOUR")
    worker_schedule_minute: int = Field(default=0, alias="WORKER_SCHEDULE_MINUTE")
    worker_schedule_timezone: str = Field(default="Asia/Seoul", alias="WORKER_SCHEDULE_TIMEZONE")
    subscribed_ott_bonus: float = 1.15
    context_match_bonus: float = 1.5
    redis_blacklist_ttl_seconds: int = 60 * 60 * 24 * 30
    redis_recent_action_limit: int = 50

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+psycopg://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )

    @property
    def redis_url(self) -> str:
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"

    @property
    def project_root(self) -> Path:
        return Path(__file__).resolve().parents[2]


@lru_cache
def get_settings() -> Settings:
    return Settings()
