from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    openai_api_key: str | None = None
    openai_model: str = "gpt-5"
    openai_base_url: str = "https://api.core42.ai/v1/chat/completions"
    app_env: str = "dev"
    data_dir: Path = Path(__file__).resolve().parents[2] / "data"

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
settings.data_dir.mkdir(parents=True, exist_ok=True)
(settings.data_dir / "uploads").mkdir(parents=True, exist_ok=True)
(settings.data_dir / "index").mkdir(parents=True, exist_ok=True)
