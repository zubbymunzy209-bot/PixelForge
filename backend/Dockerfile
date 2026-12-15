FROM python:3.12-slim-bookworm

ENV POETRY_VERSION=1.8.0 PYTHONUNBUFFERED=1
RUN pip install "poetry==$POETRY_VERSION"
WORKDIR /app

COPY poetry.lock pyproject.toml /app/
RUN poetry config virtualenvs.create false && poetry install --no-root --only main

# Chromium for the optional screenshot-preview tool (skip with --build-arg SKIP_CHROMIUM=1)
ARG SKIP_CHROMIUM=0
RUN if [ "$SKIP_CHROMIUM" != "1" ]; then playwright install --with-deps chromium; fi

COPY ./ /app/

# Railway injects $PORT and terminates TLS at its edge, so trust the proxy's
# X-Forwarded-* headers (correct https/wss URLs). 100 MB websocket limit allows
# 5 uploads of 20 MB. No --reload in production.
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-7001} --ws-max-size 104857600 --proxy-headers --forwarded-allow-ips='*'"]
