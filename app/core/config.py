from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/zecore_supplier"
    SECRET_KEY: str = "change-me"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    ALGORITHM: str = "HS256"

    ZECORE_API_BASE_URL: str = "https://zecore.example.com/api"
    ZECORE_API_KEY: str = "placeholder"

    ENVIRONMENT: str = "development"

    # Delivery plan tolerance — percentage over ordered qty allowed (0 = exact match)
    DELIVERY_TOLERANCE_PERCENT: float = 0.0

    # Hours after PO creation within which a delivery plan must be submitted
    DELIVERY_PLAN_DEADLINE_HOURS: int = 48


settings = Settings()
