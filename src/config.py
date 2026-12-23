from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")

    database_url: str = f"sqlite:///{ROOT / 'data' / 'adamanture.db'}"
    firecrawl_api_key: str = ""
    anthropic_api_key: str = ""
    research_run_limit_hardware: int = 10
    research_run_limit_software: int = 5
    log_level: str = "INFO"


settings = Settings()
