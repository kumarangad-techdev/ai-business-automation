FROM node:26-alpine AS frontend-build

WORKDIR /workspace/frontend
COPY frontend/package.json ./
RUN npm install --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM python:3.14-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY src/ ./src/
RUN python -m pip install --no-cache-dir . \
    && groupadd --system app \
    && useradd --system --gid app --home-dir /app app \
    && mkdir -p /app/frontend/dist \
    && chown -R app:app /app

COPY --from=frontend-build --chown=app:app /workspace/frontend/dist ./frontend/dist

USER app
EXPOSE 8000
CMD ["uvicorn", "ai_business_automation.main:app", "--host", "0.0.0.0", "--port", "8000", "--app-dir", "src"]
