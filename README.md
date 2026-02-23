# extract-embed — Document Vectorization Service for RAG Pipelines

![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776ab?logo=python&logoColor=white)
![Cloud Run](https://img.shields.io/badge/Cloud_Run-Serverless-4285f4?logo=googlecloud&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-000000?logo=flask)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ed?logo=docker&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-30+-10b981?logo=pytest)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

> **Serverless pipeline:** Upload a file to GCS → Extract text → Chunk → Embed → Save vectors → RAG-ready

A production-grade Cloud Run microservice that automatically processes documents (PDF, DOCX, TXT) uploaded to Google Cloud Storage. It extracts text, splits it into semantically meaningful chunks with configurable overlap, generates embeddings, and saves the result as a `.vectors.json` file — ready for ingestion into vector databases like Pinecone, Weaviate, or Qdrant.

![Architecture Pipeline](docs/images/architecture_pipeline.png)

---

## Key Features

| Feature | Description |
|---------|-------------|
| **Event-Driven** | GCS upload triggers automatic processing via Eventarc |
| **Multi-Format** | PDF (pdfplumber), DOCX (python-docx), TXT with encoding detection |
| **Smart Chunking** | Recursive separator-based splitting with configurable overlap |
| **Pluggable Embeddings** | Hash-based (free) or HuggingFace Inference API (384-dim) |
| **Metadata-Rich Output** | Source info, chunking params, and timestamps in every vector file |
| **Auto-Scaling** | 0→N instances based on demand, scale-to-zero when idle |
| **Production-Ready** | Health checks, metrics endpoint, structured logging, error middleware |
| **Fully Tested** | 30+ tests covering extractors, chunking, embeddings, API, and config |

---

## Architecture

```
┌──────────────┐    upload     ┌──────────────────┐   Eventarc    ┌──────────────────┐
│  User / App  │ ────────────→ │  GCS Bucket       │ ──trigger───→ │  Cloud Run       │
│              │               │  for_vectorization │               │  extract-embed   │
└──────────────┘               └──────────────────┘               └────────┬─────────┘
                                        ▲                                   │
                                        │       .vectors.json               │
                                        └───────────────────────────────────┘

Processing Pipeline:
  ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌──────────┐
  │ Extract │ → │  Chunk  │ → │  Embed  │ → │  Build  │ → │  Upload  │
  │  Text   │   │  (800c) │   │ (384d)  │   │ Output  │   │  to GCS  │
  │ PDF/DOC │   │ overlap │   │ hash/HF │   │ + meta  │   │  .json   │
  └─────────┘   └─────────┘   └─────────┘   └─────────┘   └──────────┘
```

---

## Project Structure

```
llm-document-vectorizer/
├── main.py                          # Application entry point
├── Dockerfile                       # Multi-stage Docker build
├── requirements.txt                 # Production dependencies
├── requirements-dev.txt             # Dev + test dependencies
├── LICENSE                          # MIT License
├── CONTRIBUTING.md                  # Contribution guidelines
│
├── config/
│   └── settings.py                  # Central configuration (env vars + defaults)
│
├── src/
│   ├── app.py                       # Flask application & routes
│   ├── extractors/
│   │   ├── base.py                  # BaseExtractor ABC
│   │   ├── pdf_extractor.py         # PDF → text (pdfplumber)
│   │   ├── docx_extractor.py        # DOCX → text (python-docx)
│   │   └── txt_extractor.py         # TXT → text (multi-encoding)
│   ├── chunking/
│   │   └── strategies.py            # Fixed + Recursive chunkers
│   ├── embeddings/
│   │   └── providers.py             # Hash + HuggingFace embedders
│   ├── storage/
│   │   └── gcs_client.py            # GCS download/upload wrapper
│   └── middleware/
│       └── error_handler.py         # Error handling middleware
│
├── tests/
│   ├── conftest.py                  # Shared fixtures
│   ├── test_extractors.py           # Extractor tests
│   ├── test_chunking.py             # Chunking strategy tests
│   ├── test_embeddings.py           # Embedding provider tests
│   ├── test_api.py                  # Flask endpoint tests
│   └── test_config.py               # Configuration tests
│
├── scripts/
│   └── deploy.sh                    # One-command Cloud Run deploy
│
├── docs/
│   ├── images/
│   │   ├── architecture_pipeline.png
│   │   └── project_capabilities.png
│   └── architecture_decisions.md    # ADRs (5 decisions documented)
│
└── .github/
    └── workflows/
        └── ci.yml                   # CI: lint + test + Docker build
```

![Project Capabilities](docs/images/project_capabilities.png)

---

## Quick Start

### Prerequisites

- Python 3.11+
- Google Cloud project with billing enabled
- `gcloud` CLI authenticated

### Local Development

```bash
# Clone
git clone https://github.com/Lashaa1/llm-document-vectorizer.git
cd llm-document-vectorizer

# Install
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

# Run tests
pytest tests/ -v

# Start locally
export PORT=8080
python main.py
```

### Test Locally

```bash
# Health check
curl http://localhost:8080/health

# Process a file (requires GCS credentials)
curl -X POST http://localhost:8080 \
  -H "Content-Type: application/json" \
  -d '{"bucket": "for_vectorization", "name": "document.pdf"}'
```

---

## Deployment

### Deploy to Cloud Run

```bash
# One-command deploy
bash scripts/deploy.sh

# Or manual deploy
gcloud run deploy extract-embed \
  --source . \
  --region=europe-west1 \
  --allow-unauthenticated \
  --memory=1Gi --cpu=1 \
  --min-instances=0 --max-instances=3 \
  --timeout=300s --platform=managed
```

### Set Up Eventarc Trigger

```bash
gcloud eventarc triggers create storage-trigger \
  --destination-run-service=extract-embed \
  --destination-run-region=europe-west1 \
  --destination-run-path="/" \
  --event-filters="type=google.cloud.storage.object.v1.finalized" \
  --event-filters="bucket=for_vectorization" \
  --service-account="$(gcloud iam service-accounts list \
      --filter='displayName:Compute Engine' --format='value(email)')" \
  --location=europe-west1
```

---

## Configuration

All settings are configurable via environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `CHUNK_SIZE` | `800` | Characters per chunk |
| `CHUNK_OVERLAP` | `200` | Overlap between chunks |
| `CHUNK_STRATEGY` | `recursive` | Chunking strategy: `recursive` or `fixed` |
| `EMBEDDING_PROVIDER` | `hash` | Embedding provider: `hash` or `huggingface` |
| `EMBEDDING_DIM` | `384` | Embedding vector dimension |
| `EMBEDDING_MODEL` | `sentence-transformers/all-MiniLM-L6-v2` | HuggingFace model |
| `HF_API_TOKEN` | — | HuggingFace API token (required for `huggingface` provider) |
| `GCS_BUCKET` | `for_vectorization` | Default GCS bucket |
| `LOG_LEVEL` | `INFO` | Logging level |
| `PORT` | `8080` | Service port |

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/` | Health check with service config |
| `GET` | `/health` | Health check (alias) |
| `GET` | `/metrics` | Service metrics (files processed, chunks, errors) |
| `POST` | `/` | Process document: extract → chunk → embed → save |

### POST Request Body

```json
{
  "bucket": "for_vectorization",
  "name": "document.pdf"
}
```

### Output Format (.vectors.json)

```json
{
  "metadata": {
    "source_file": "document.pdf",
    "processed_at": "2024-01-15T10:30:00Z",
    "chunk_strategy": "recursive",
    "chunk_size": 800,
    "chunk_overlap": 200,
    "embedding_provider": "hash",
    "embedding_dim": 384,
    "total_chunks": 42,
    "total_chars": 28500
  },
  "vectors": [
    {
      "id": 0,
      "text": "First chunk of text...",
      "embedding": [0.12, 0.45, ...],
      "char_count": 798
    }
  ]
}
```

---

## IAM Roles Required

| Role | Purpose |
|------|---------|
| `roles/storage.objectViewer` | Read documents from GCS |
| `roles/storage.objectCreator` | Write vector files to GCS |
| `roles/eventarc.eventReceiver` | Receive GCS upload events |
| `roles/run.invoker` | Allow Eventarc to invoke Cloud Run |
| `roles/iam.serviceAccountUser` | Service account impersonation |

```bash
# Quick setup for the default service account
SA="serviceAccount:$(gcloud iam service-accounts list \
    --filter='displayName:Compute Engine' --format='value(email)')"

gcloud storage buckets add-iam-policy-binding gs://for_vectorization \
  --member="$SA" --role="roles/storage.objectAdmin"
```

---

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage report
pytest tests/ -v --cov=src --cov-report=term-missing

# Run specific module
pytest tests/test_chunking.py -v
```

---

## Design Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Architecture | Event-driven serverless | Scale-to-zero, pay-per-request, auto-scaling |
| Chunking | Recursive with overlap | Preserves semantic boundaries for better RAG |
| Embeddings | Pluggable provider pattern | Hash for dev, HuggingFace for production |
| Extractors | Strategy pattern | Easy to add new document formats |
| Output | JSON with metadata | Reproducibility, debugging, audit trail |

See [docs/architecture_decisions.md](docs/architecture_decisions.md) for detailed ADRs.

---

## Roadmap

- [ ] Add sentence-transformers local embedding provider
- [ ] Semantic chunking (embedding-based split points)
- [ ] Batch processing endpoint for multiple files
- [ ] Pinecone direct upsert integration
- [ ] OpenTelemetry distributed tracing
- [ ] Streaming processing for large files (>50MB)
- [ ] HTML and Markdown extractors
- [ ] Vector deduplication and incremental updates
- [ ] Cost monitoring dashboard

---

## License

This project is distributed under the [MIT License](LICENSE).

**Author:** Lasha Amashukeli — lasha_amashukeli@yahoo.fr
