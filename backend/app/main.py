"""FastAPI application entry point."""
from __future__ import annotations

import logging
import time
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api import diseases, health, history, predict
from app.core.config import settings
from app.core.db import init_db
from app.services.inference import inference_service

logger = logging.getLogger("smart_agri")


def _configure_logging() -> None:
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load model and database once at startup."""
    _configure_logging()
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    init_db()
    inference_service.load()
    logger.info("API ready (model_loaded=%s)", inference_service.model_loaded)
    yield
    logger.info("API shutting down")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Crop disease prediction and treatment recommendation API.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_origin_regex=settings.cors_origin_regex or None,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

settings.upload_dir.mkdir(parents=True, exist_ok=True)
app.mount("/media", StaticFiles(directory=str(settings.upload_dir)), name="media")

LIBRARY_IMAGES_DIR = Path(__file__).resolve().parent / "knowledge_base" / "images"
LIBRARY_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/library-images", StaticFiles(directory=str(LIBRARY_IMAGES_DIR)), name="library-images")


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Attach a request id and log method, path, status and duration."""
    request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:8]
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - start) * 1000
    response.headers["X-Request-ID"] = request_id
    logger.info("%s %s -> %s (%.0f ms) [%s]", request.method, request.url.path, response.status_code, duration_ms, request_id)
    return response


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Global error handler: log details, return a safe message."""
    logger.exception("Unhandled error on %s %s", request.method, request.url.path, exc_info=exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error. Please retry."})


app.include_router(health.router, prefix=settings.api_prefix)
app.include_router(predict.router, prefix=settings.api_prefix)
app.include_router(diseases.router, prefix=settings.api_prefix)
app.include_router(history.router, prefix=settings.api_prefix)


@app.get("/", tags=["meta"])
def root() -> dict:
    """Service metadata."""
    return {"name": settings.app_name, "version": settings.app_version, "docs": "/docs", "health": "/api/health"}
