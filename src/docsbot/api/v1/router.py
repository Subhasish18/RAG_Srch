"""Aggregate v1 route modules under /api/v1 (plus root /ask & /health aliases)."""

from __future__ import annotations

from fastapi import APIRouter

from docsbot.api.v1.routes import ask, health

api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(health.router)
api_v1_router.include_router(ask.router)

# Convenience top-level aliases matching the project plan (`/ask`, `/health`)
root_alias_router = APIRouter()
root_alias_router.include_router(health.router)
root_alias_router.include_router(ask.router)
