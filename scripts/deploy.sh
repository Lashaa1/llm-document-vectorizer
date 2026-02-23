#!/usr/bin/env bash
# ────────────────────────────────────────────────────────
# Deploy extract-embed to Google Cloud Run
# Usage: bash scripts/deploy.sh
# ────────────────────────────────────────────────────────

set -euo pipefail

# Configuration
SERVICE_NAME="${SERVICE_NAME:-extract-embed}"
REGION="${GCP_REGION:-europe-west1}"
MEMORY="${MEMORY:-1Gi}"
CPU="${CPU:-1}"
MIN_INSTANCES="${MIN_INSTANCES:-0}"
MAX_INSTANCES="${MAX_INSTANCES:-3}"
TIMEOUT="${TIMEOUT:-300s}"

echo "╔══════════════════════════════════════════════╗"
echo "║   Deploying ${SERVICE_NAME} to Cloud Run     "
echo "╚══════════════════════════════════════════════╝"
echo ""
echo "  Region:         ${REGION}"
echo "  Memory:         ${MEMORY}"
echo "  CPU:            ${CPU}"
echo "  Min instances:  ${MIN_INSTANCES}"
echo "  Max instances:  ${MAX_INSTANCES}"
echo "  Timeout:        ${TIMEOUT}"
echo ""

# Deploy
gcloud run deploy "${SERVICE_NAME}" \
  --source . \
  --region="${REGION}" \
  --allow-unauthenticated \
  --memory="${MEMORY}" \
  --cpu="${CPU}" \
  --min-instances="${MIN_INSTANCES}" \
  --max-instances="${MAX_INSTANCES}" \
  --timeout="${TIMEOUT}" \
  --port=8080 \
  --platform=managed

# Get service URL
SERVICE_URL=$(gcloud run services describe "${SERVICE_NAME}" \
  --region="${REGION}" \
  --format='value(status.url)')

echo ""
echo "✓ Deployment complete!"
echo "  URL: ${SERVICE_URL}"
echo "  Health: ${SERVICE_URL}/health"
echo "  Metrics: ${SERVICE_URL}/metrics"
