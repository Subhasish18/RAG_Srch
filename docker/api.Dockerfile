# Multi-stage Dockerfile placeholder for the FastAPI backend (`docsbot-api`)
# TODO (Stage 5): Finalize pinned base image digest, wheel build, and non-root runtime user.

FROM python:3.11-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY pyproject.toml requirements.txt ./
COPY requirements/ ./requirements/
COPY src/ ./src/

RUN pip install --upgrade pip && pip install --no-cache-dir -e .

EXPOSE 8000

CMD ["uvicorn", "docsbot.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
