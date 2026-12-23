from contextlib import contextmanager
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from src.config import settings

_connect_args: dict = {}
if settings.database_url.startswith("sqlite"):
    # Streamlit reruns the script in a different thread than the one that
    # built the engine; SQLite's default connection check would reject it.
    _connect_args["check_same_thread"] = False

engine = create_engine(
    settings.database_url,
    future=True,
    echo=False,
    connect_args=_connect_args,
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False, future=True)


@contextmanager
def get_session() -> Session:
    s = SessionLocal()
    try:
        yield s
        s.commit()
    except Exception:
        s.rollback()
        raise
    finally:
        s.close()
