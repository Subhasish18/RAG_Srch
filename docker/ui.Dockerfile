# Dockerfile placeholder for the Streamlit chat frontend (`ui/chat.py`)
# TODO (Stage 5): Optimize image size and configure Streamlit healthcheck.

FROM python:3.11-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY requirements/base.txt requirements/ui.txt ./requirements/
RUN pip install --upgrade pip && pip install --no-cache-dir -r requirements/ui.txt

COPY ui/ ./ui/

EXPOSE 8501

CMD ["streamlit", "run", "ui/chat.py", "--server.port=8501", "--server.address=0.0.0.0"]
