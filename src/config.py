from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[1]


def _resolve_sqlite_path(url: str) -> str:
    """Anchor a relative SQLite URL at the project root.

    SQLAlchemy resolves ``sqlite:///./data/x.db`` against the current working
    directory. In deployed environments (Streamlit Cloud, Docker, Windows
    Services, scheduled jobs) CWD rarely matches the project root, so a
    relative URL silently opens a *different* empty database and every query
    fails with OperationalError. Rewrite relative paths to absolute ones so
    the configured DB is always used, regardless of CWD.
    """
    if not url.startswith("sqlite:"):
        return url
    if url.startswith("sqlite:///:memory:") or url == "sqlite://":
        return url
    prefix = "sqlite:///"
    if not url.startswith(prefix):
        return url
    raw = url[len(prefix):]
    path = Path(raw)
    if path.is_absolute():
        return url
    anchored = (ROOT / path).resolve()
    anchored.parent.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{anchored.as_posix()}"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")

    database_url: str = f"sqlite:///{(ROOT / 'data' / 'adamanture.db').as_posix()}"
    firecrawl_api_key: str = ""
    anthropic_api_key: str = ""
    research_run_limit_hardware: int = 10
    research_run_limit_software: int = 5
    log_level: str = "INFO"

    def model_post_init(self, __context) -> None:
        object.__setattr__(self, "database_url", _resolve_sqlite_path(self.database_url))


settings = Settings()
