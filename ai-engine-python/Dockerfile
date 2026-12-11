# syntax=docker/dockerfile:1
FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 AI_SERVICE_HOST=0.0.0.0 AI_SERVICE_PORT=8000
RUN groupadd --system --gid 10001 lifeos && useradd --system --uid 10001 --gid lifeos --create-home lifeos
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .
COPY data ./data
RUN mkdir -p /app/data/checkpoints && chown -R lifeos:lifeos /app
USER lifeos
EXPOSE 8000
HEALTHCHECK --interval=20s --timeout=5s --start-period=30s --retries=5 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health/live', timeout=3)"
CMD ["python","-m","lifeos_ai"]
