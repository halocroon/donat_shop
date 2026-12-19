import sys
from pathlib import Path

from loguru import logger

LOG_DIR = Path(__file__).resolve().parent.parent.parent / "logs"


def setup_logging() -> None:
    LOG_DIR.mkdir(exist_ok=True)
    logger.remove()
    logger.add(
        sys.stderr,
        level="INFO",
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | {message}",
    )
    logger.add(
        LOG_DIR / "app.log",
        level="INFO",
        rotation="5 MB",
        retention="7 days",
        encoding="utf-8",
    )
    logger.add(
        LOG_DIR / "errors.log",
        level="ERROR",
        rotation="5 MB",
        retention="14 days",
        encoding="utf-8",
        backtrace=True,
        diagnose=False,
    )