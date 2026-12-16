from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "MergeMind"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False

    GITHUB_TOKEN: str = ""

    MONGODB_URI: str = ""
    DATABASE_NAME: str = "mergemind"

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )


settings = Settings()
