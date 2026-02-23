# ============================================================
# Wise Profit Trading Bot — Cloud Dockerfile (Railway.app)
# Multi-stage: Node.js (React build) → Python (Flask + Bot)
# ============================================================

# ---------- Stage 1: Build React Frontend ----------
FROM node:20-alpine AS frontend-build

WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm ci --production=false
COPY frontend/ ./
RUN npm run build

# ---------- Stage 2: Python Backend ----------
FROM python:3.12-slim

# System deps for scientific libs
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc g++ libffi-dev && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps (cloud-optimized)
COPY requirements-cloud.txt ./
RUN pip install --no-cache-dir -r requirements-cloud.txt

# Copy entire project (respects .dockerignore)
COPY . .

# Override with built React frontend
COPY --from=frontend-build /app/frontend/dist ./frontend/dist

# Create necessary directories
RUN mkdir -p models logs

# Environment defaults (can be overridden in Railway dashboard)
ENV PORT=5000
ENV DRY_RUN_MODE=true
ENV USE_WEBSOCKETS=false
ENV RAILWAY_ENVIRONMENT=production
ENV AI_CONSENSUS_ENABLED=false
ENV PYTHONUNBUFFERED=1

# Expose port
EXPOSE ${PORT}

# Start with gunicorn for production stability
CMD exec gunicorn api_server:app \
    --bind 0.0.0.0:${PORT} \
    --workers 1 \
    --threads 4 \
    --timeout 120 \
    --access-logfile - \
    --error-logfile -
