from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    bot_token: str
    database_url: str = "sqlite+aiosqlite:///./promisekeeper.db"
    webhook_base_url: str = ""
    webhook_secret: str = "change-this-secret"
    environment: str = "development"
    scheduler_interval_seconds: int = 30
    default_timezone: str = "Asia/Dhaka"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
