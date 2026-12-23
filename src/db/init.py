"""Create all tables. Run: python -m src.db.init"""
from src.db.session import engine
from src.db.models import Base
from src.logging_setup import get_logger

log = get_logger("db.init")


def main() -> None:
    Base.metadata.create_all(engine)
    log.info("tables created at %s", engine.url)


if __name__ == "__main__":
    main()
