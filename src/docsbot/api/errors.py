"""Exception handlers mapping domain exceptions to clean HTTP JSON responses."""

from __future__ import annotations

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from docsbot.core.exceptions import (
    ConfigurationError,
    ConfirmationRequiredError,
    DocsBotError,
    LLMProviderError,
    RateLimitError,
    RetrievalError,
)

logger = logging.getLogger(__name__)


def register_exception_handlers(app: FastAPI) -> None:
    """Register structured JSON exception handlers on the FastAPI app."""

    @app.exception_handler(ConfigurationError)
    async def _config_error(_: Request, exc: ConfigurationError) -> JSONResponse:
        logger.error("Configuration error: %s", exc)
        return JSONResponse(
            status_code=503, content={"error": "configuration_error", "detail": str(exc)}
        )

    @app.exception_handler(RateLimitError)
    async def _rate_limit(_: Request, exc: RateLimitError) -> JSONResponse:
        logger.warning("Rate limit exceeded: %s", exc)
        return JSONResponse(
            status_code=429, content={"error": "rate_limit_exceeded", "detail": str(exc)}
        )

    @app.exception_handler(LLMProviderError)
    async def _llm_error(_: Request, exc: LLMProviderError) -> JSONResponse:
        logger.error("LLM provider error: %s", exc)
        return JSONResponse(
            status_code=502, content={"error": "llm_provider_error", "detail": str(exc)}
        )

    @app.exception_handler(RetrievalError)
    async def _retrieval_error(_: Request, exc: RetrievalError) -> JSONResponse:
        logger.error("Retrieval error: %s", exc)
        return JSONResponse(
            status_code=503, content={"error": "retrieval_error", "detail": str(exc)}
        )

    @app.exception_handler(ConfirmationRequiredError)
    async def _confirmation_error(_: Request, exc: ConfirmationRequiredError) -> JSONResponse:
        return JSONResponse(
            status_code=409, content={"error": "confirmation_required", "detail": str(exc)}
        )

    @app.exception_handler(DocsBotError)
    async def _domain_error(_: Request, exc: DocsBotError) -> JSONResponse:
        return JSONResponse(status_code=400, content={"error": "docsbot_error", "detail": str(exc)})
