# One-shot Dockerfile placeholder for running FastAPI docs ingestion in isolation
# TODO (Stage 5): Wire CLI flags for --source-dir, --collection, and --recreate.

FROM python:3.11-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY pyproject.toml requirements.txt ./
COPY requirements/ ./requirements/
COPY src/ ./src/
COPY scripts/ ./scripts/

RUN pip install --upgrade pip && pip install --no-cache-dir -e .

CMD ["python", "scripts/run_ingest.py"]
