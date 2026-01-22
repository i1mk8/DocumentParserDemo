FROM python:3.14-slim

RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-rus \
    libreoffice \
    git \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project

COPY src/ ./src/
COPY README.md .
RUN uv sync --frozen

CMD uv run gunicorn --workers 2 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:${APP_PORT} "document_parser_app.interface.app:create_app()"
