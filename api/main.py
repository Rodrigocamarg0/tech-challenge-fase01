from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse, RedirectResponse

from api.config import get_settings
from api.instrumentation import metrics
from api.middleware import StructuredLoggingMiddleware
from api.routers import admin, auth, books, meta, ml


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="Tech Challenge Books API",
        version="0.1.0",
        description="Public API exposing the Books to Scrape dataset.",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
    )

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    log_path = settings.log_path
    log_path.parent.mkdir(parents=True, exist_ok=True)
    handler = RotatingFileHandler(log_path, maxBytes=1_000_000, backupCount=3)
    handler.setFormatter(logging.Formatter("%(message)s"))
    api_logger = logging.getLogger("api")
    if not any(isinstance(h, RotatingFileHandler) for h in api_logger.handlers):
        api_logger.addHandler(handler)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(StructuredLoggingMiddleware)

    app.include_router(auth.router)
    app.include_router(books.router)
    app.include_router(meta.router)
    app.include_router(ml.router)
    app.include_router(admin.router)

    @app.get("/", include_in_schema=False)
    def root() -> RedirectResponse:
        return RedirectResponse(url="/api/docs")

    @app.get("/metrics", include_in_schema=False)
    def prometheus_metrics() -> PlainTextResponse:
        return PlainTextResponse(metrics.prom_text(), media_type="text/plain")

    return app


app = create_app()
