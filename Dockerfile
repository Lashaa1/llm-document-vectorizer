# ────────────────────────────────────────────────────────
# extract-embed — Document Vectorization Service
# Multi-stage Docker build optimized for Cloud Run
# ────────────────────────────────────────────────────────

FROM python:3.11-slim AS base

# System dependencies for PDF and DOCX processing
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libmagic1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# ── Stage: Dependencies ──
FROM base AS deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── Stage: Production ──
FROM deps AS production

# Copy application code
COPY config/ config/
COPY src/ src/
COPY main.py .

# Non-root user for security
RUN adduser --disabled-password --gecos "" appuser
USER appuser

# Cloud Run injects PORT env var (default 8080)
ENV PORT=8080
EXPOSE ${PORT}

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:${PORT}/health')"

# Gunicorn with optimal settings for Cloud Run
CMD exec gunicorn \
    --bind :${PORT} \
    --workers 1 \
    --threads 8 \
    --timeout 300 \
    --access-logfile - \
    --error-logfile - \
    main:app
