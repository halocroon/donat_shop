import time

from fastapi import Request
from loguru import logger


async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        logger.exception("{} {} завершился ошибкой", request.method, request.url.path)
        raise
    elapsed = (time.perf_counter() - start) * 1000
    level = "WARNING" if response.status_code >= 400 else "INFO"
    logger.log(
        level,
        "{} {} -> {} ({:.0f} мс)",
        request.method,
        request.url.path,
        response.status_code,
        elapsed,
    )
    return response