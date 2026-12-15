from functools import lru_cache
from pydantic import SecretStr, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

    app_name: str = "ai-playground"
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str
    postgres_user: str
    postgres_password: SecretStr

    embedding_batch_size: int = 32
    embedding_job_max_retries: int = 3
    embedding_job_retry_backoff_seconds: int = 10
    embedding_job_lease_seconds: int = 300
    embedding_worker_poll_interval_seconds: int = 5

    @computed_field
    @property
    def database_url(self) -> str:
        return URL.create(
            "postgresql+psycopg",
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db
        ).render_as_string(hide_password=False)

@lru_cache
def get_settings() -> Settings:
    return Settings() # type: ignore[call-arg]

