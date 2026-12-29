from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    APP_NAME: str = "TroLy AI"

    OLLAMA_HOST: str
    OLLAMA_MODEL: str
    OLLAMA_KEEP_ALIVE: str = "-1"
    OLLAMA_AUTO_START: bool = True

    PIPER_MODEL: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()