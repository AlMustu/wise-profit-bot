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
FROM python:3.11-slim

# System deps for scientific libs
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc g++ libffi-dev && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps (cloud-optimized)
COPY requirements-cloud.txt ./
RUN pip install --no-cache-dir -r requirements-cloud.txt

# Copy backend source
COPY src/ ./src/
COPY api_server.py ./
COPY runtime_settings.json ./

# Copy built React frontend into static folder
COPY --from=frontend-build /app/frontend/dist ./frontend/dist

# Create necessary directories
RUN mkdir -p models logs

# Environment defaults (can be overridden in Railway dashboard)
ENV PORT=5000
ENV DRY_RUN_MODE=true
ENV PYTHONUNBUFFERED=1

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:${PORT}/api/health', timeout=5)" || exit 1

# Start with gunicorn for production stability
CMD gunicorn api_server:app \
    --bind 0.0.0.0:${PORT} \
    --workers 2 \
    --threads 4 \
    --timeout 120 \
    --access-logfile - \
    --error-logfile -
