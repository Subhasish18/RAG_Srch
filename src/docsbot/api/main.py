"""FastAPI app factory, lifespan setup, and `docsbot-api` entrypoint."""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from docsbot import __version__
from docsbot.api.errors import register_exception_handlers
from docsbot.api.middleware import RequestContextMiddleware
from docsbot.api.v1.router import api_v1_router, root_alias_router
from docsbot.core.config import get_settings
from docsbot.core.logging import configure_logging

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Startup/shutdown lifecycle hook."""
    settings = get_settings()
    logger.info(
        "DocsBot API starting (env=%s, collection=%s, dense_model=%s, provider=%s)",
        settings.app_env,
        settings.qdrant_collection_name,
        settings.dense_embedding_model,
        settings.primary_llm_provider,
    )
    yield
    logger.info("DocsBot API shutting down.")


def create_app() -> FastAPI:
    """Build and configure the FastAPI application."""
    settings = get_settings()
    configure_logging(settings.log_level)

    app = FastAPI(
        title="DocsBot — Unofficial FastAPI Docs Support Agent",
        description=(
            "Unofficial RAG assistant over public FastAPI documentation. "
            "Answers include citations to retrieved documentation sections."
        ),
        version=__version__,
        debug=settings.app_debug,
        lifespan=lifespan,
    )
    app.add_middleware(RequestContextMiddleware)
    register_exception_handlers(app)
    app.include_router(root_alias_router)
    app.include_router(api_v1_router)
    return app


app = create_app()


def run() -> None:
    """Console script entrypoint for `docsbot-api`."""
    settings = get_settings()
    uvicorn.run(
        "docsbot.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.app_debug,
    )
