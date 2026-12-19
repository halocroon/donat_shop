from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import auth, chat, products, topup
from app.core.logging import setup_logging
from app.core.middleware import log_requests

BASE_DIR = Path(__file__).resolve().parent.parent

setup_logging()

app = FastAPI(title="DonatHub API", version="0.1.0")

app.middleware("http")(log_requests)

app.include_router(auth.router)
app.include_router(products.router)
app.include_router(topup.router)
app.include_router(chat.router)

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


@app.get("/", include_in_schema=False)
async def index() -> FileResponse:
    return FileResponse(BASE_DIR / "static" / "index.html")