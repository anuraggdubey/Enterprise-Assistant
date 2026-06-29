from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    gemini_api_key: str
    app_env: str = "development"
    session_ttl_minutes: int = 30
    max_history_turns: int = 10

    class Config:
        env_file = ".env"

settings = Settings()
