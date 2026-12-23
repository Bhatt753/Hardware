import logging
from pathlib import Path
from rich.logging import RichHandler
from src.config import settings, ROOT


def get_logger(name: str) -> logging.Logger:
    log_dir = ROOT / "logs"
    log_dir.mkdir(exist_ok=True)
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(settings.log_level)
    logger.addHandler(RichHandler(rich_tracebacks=True, show_path=False))
    fh = logging.FileHandler(log_dir / "pipeline.log", encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    logger.addHandler(fh)
    logger.propagate = False
    return logger
