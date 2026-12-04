from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "FastAPI Async Lab"
    redis_url: str = "redis://127.0.0.1:6379/0"
    task_ttl_seconds: int = 3600
    task_steps: int = 10
    task_step_delay: float = 1.0
    callback_allowed_urls: str = "http://127.0.0.1:8000/tasks/callback-receiver"
    storage_backend: str = "redis"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
