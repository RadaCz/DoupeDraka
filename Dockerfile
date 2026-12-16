ARG NODE_IMAGE=public.ecr.aws/docker/library/node:24.24.0-bookworm-slim
ARG PYTHON_IMAGE=public.ecr.aws/docker/library/python:3.12-slim

FROM ${NODE_IMAGE} AS frontend-builder

WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
COPY frontend/.npmrc ./
COPY tools/assert-project-runtime.mjs /tools/assert-project-runtime.mjs
RUN npm ci
# Vite imports ../../../localization/*.json from frontend/src (repo-root path).
COPY localization /localization
COPY frontend/ ./
# Empty default: API calls hit the same origin (Railway single service).
ARG VITE_API_URL=
ENV VITE_API_URL=${VITE_API_URL}
RUN npm run build

FROM ${PYTHON_IMAGE} AS builder

WORKDIR /app
COPY requirements.lock ./
RUN pip install --no-cache-dir --require-hashes -r requirements.lock

FROM ${PYTHON_IMAGE}
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin/uvicorn /usr/local/bin/uvicorn
COPY --from=builder /usr/local/bin/alembic /usr/local/bin/alembic
COPY app ./app
COPY data/srd ./data/srd
COPY localization ./localization
COPY alembic ./alembic
COPY alembic.ini .
COPY --from=frontend-builder /frontend/dist ./frontend/dist
COPY scripts/docker-entrypoint.sh /docker-entrypoint.sh
RUN chmod +x /docker-entrypoint.sh

ENV PYTHONUNBUFFERED=1
ENV DATABASE_URL=sqlite+aiosqlite:///./data/dnd.db
ENV FRONTEND_DIST=/app/frontend/dist

EXPOSE 8000
ENTRYPOINT ["/docker-entrypoint.sh"]
