
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "mysql+pymysql://app_user:change_me@app-db:3306/app_db"

    rbac_service_url: str = "http://localhost:8001"

    
    secret_key: str = "LEGACY_KEY_TEMPORARY"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()
