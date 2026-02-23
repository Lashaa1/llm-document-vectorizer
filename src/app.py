"""
extract-embed — Document Vectorization Service for RAG Pipelines.

Serverless Flask application deployed on Google Cloud Run.
Processes documents (PDF, DOCX, TXT) uploaded to GCS:
  Upload → Extract text → Chunk → Embed → Save vectors → RAG-ready

Author: Lasha Amashukeli
License: MIT
"""

import logging
import os
import sys
import tempfile
import time
from datetime import datetime, timezone
from typing import Any

from flask import Flask, jsonify, request

from config.settings import config
from src.chunking.strategies import FixedChunker, RecursiveChunker
from src.embeddings.providers import create_embedder
from src.extractors.base import ExtractionError
from src.extractors.docx_extractor import DocxExtractor
from src.extractors.pdf_extractor import PdfExtractor
from src.extractors.txt_extractor import TxtExtractor
from src.middleware.error_handler import (
    NotFoundError,
    UnsupportedFormatError,
    ValidationError,
    register_error_handlers,
)
from src.storage.gcs_client import GCSClient

# ──────────────────────────────────────────────
# Logging Configuration
# ──────────────────────────────────────────────
logging.basicConfig(
    level=getattr(logging, config.service.log_level),
    format="%(asctime)s │ %(name)s │ %(levelname)s │ %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger("extract-embed")

# ──────────────────────────────────────────────
# Service Metrics (in-memory)
# ──────────────────────────────────────────────
_metrics: dict[str, Any] = {
    "files_processed": 0,
    "total_chunks": 0,
    "total_chars": 0,
    "errors": 0,
    "started_at": datetime.now(timezone.utc).isoformat(),
}

# ──────────────────────────────────────────────
# Component Initialization
# ──────────────────────────────────────────────
EXTRACTORS = [PdfExtractor(), DocxExtractor(), TxtExtractor()]

CHUNKER = (
    RecursiveChunker(chunk_size=config.chunking.chunk_size, chunk_overlap=config.chunking.chunk_overlap)
    if config.chunking.strategy == "recursive"
    else FixedChunker(chunk_size=config.chunking.chunk_size, chunk_overlap=config.chunking.chunk_overlap)
)

EMBEDDER = create_embedder(
    provider=config.embedding.provider,
    dimension=config.embedding.dimension,
    model_name=config.embedding.model_name,
    api_token=config.embedding.hf_api_token,
    batch_size=config.embedding.batch_size,
)

GCS = GCSClient()


def _get_extractor(extension: str):
    """Get the appropriate extractor for a file extension."""
    for extractor in EXTRACTORS:
        if extractor.supports(extension):
            return extractor
    return None


# ──────────────────────────────────────────────
# Flask App
# ──────────────────────────────────────────────
app = Flask(__name__)
register_error_handlers(app)


@app.route("/health", methods=["GET"])
@app.route("/", methods=["GET"])
def health_check():
    """Service health check endpoint."""
    return jsonify({
        "status": "healthy",
        "service": "extract-embed",
        "version": "2.0.0",
        "config": {
            "chunk_size": config.chunking.chunk_size,
            "chunk_overlap": config.chunking.chunk_overlap,
            "chunk_strategy": config.chunking.strategy,
            "embedding_provider": config.embedding.provider,
            "embedding_dim": config.embedding.dimension,
        },
        "message": "Service is running. POST a JSON payload to process files.",
    }), 200


@app.route("/metrics", methods=["GET"])
def metrics():
    """Service metrics endpoint for monitoring."""
    return jsonify({
        "status": "ok",
        "metrics": _metrics,
    }), 200


@app.route("/", methods=["POST"])
def process():
    """Process a document: extract → chunk → embed → save.

    Expects JSON body:
        { "bucket": "bucket-name", "name": "file.pdf" }

    Or CloudEvents wrapper:
        { "data": { "bucket": "...", "name": "..." } }

    Returns:
        JSON with processing results or error details.
    """
    start_time = time.time()

    # ── Parse request ──
    data = request.get_json(silent=True)
    if not data:
        raise ValidationError("Request body must be valid JSON")

    # Handle CloudEvents envelope
    if "data" in data and isinstance(data["data"], dict):
        event_data = data["data"]
    else:
        event_data = data

    bucket_name = event_data.get("bucket")
    file_name = event_data.get("name")

    if not bucket_name or not file_name:
        raise ValidationError("Missing required fields: 'bucket' and 'name'")

    # ── Skip output files (prevent infinite loop) ──
    if file_name.endswith(config.storage.output_suffix):
        logger.info(f"Skipping output file: {file_name}")
        return jsonify({"status": "skipped", "reason": "output file"}), 200

    # ── Validate file extension ──
    extension = file_name.rsplit(".", 1)[-1].lower() if "." in file_name else ""
    extractor = _get_extractor(extension)
    if not extractor:
        raise UnsupportedFormatError(
            f"Unsupported file type: .{extension}. "
            f"Supported: {', '.join(config.service.supported_extensions)}"
        )

    logger.info(f"Processing: gs://{bucket_name}/{file_name}")

    try:
        with tempfile.TemporaryDirectory() as tmp_dir:
            # ── Step 1: Download from GCS ──
            local_path = GCS.download_file(bucket_name, file_name, tmp_dir)

            # ── Step 2: Extract text ──
            result = extractor.extract(local_path)
            logger.info(f"Extracted {result.char_count} chars from {extension.upper()}")

            # ── Step 3: Chunk text ──
            chunks = CHUNKER.split(result.text)
            logger.info(f"Split into {len(chunks)} chunks (size={config.chunking.chunk_size}, overlap={config.chunking.chunk_overlap})")

            # ── Step 4: Generate embeddings ──
            texts = [chunk.text for chunk in chunks]
            vectors = EMBEDDER.embed(texts)

            # ── Step 5: Build output ──
            output = {
                "metadata": {
                    "source_file": file_name,
                    "source_bucket": bucket_name,
                    "processed_at": datetime.now(timezone.utc).isoformat(),
                    "extractor": type(extractor).__name__,
                    "chunk_strategy": config.chunking.strategy,
                    "chunk_size": config.chunking.chunk_size,
                    "chunk_overlap": config.chunking.chunk_overlap,
                    "embedding_provider": config.embedding.provider,
                    "embedding_dim": config.embedding.dimension,
                    "total_chunks": len(chunks),
                    "total_chars": result.char_count,
                    "extraction_metadata": result.metadata,
                },
                "vectors": [
                    {
                        "id": chunk.id,
                        "text": chunk.text,
                        "embedding": vec,
                        "char_count": len(chunk.text),
                    }
                    for chunk, vec in zip(chunks, vectors)
                ],
            }

            # ── Step 6: Upload to GCS ──
            output_name = file_name.rsplit(".", 1)[0] + config.storage.output_suffix
            uri = GCS.upload_json(bucket_name, output_name, output)

            # ── Update metrics ──
            elapsed = round(time.time() - start_time, 2)
            _metrics["files_processed"] += 1
            _metrics["total_chunks"] += len(chunks)
            _metrics["total_chars"] += result.char_count

            logger.info(f"✓ Complete: {output_name} ({len(chunks)} chunks, {elapsed}s)")

            return jsonify({
                "status": "success",
                "output_file": output_name,
                "output_uri": uri,
                "chunks_processed": len(chunks),
                "chars_extracted": result.char_count,
                "embedding_dim": config.embedding.dimension,
                "processing_time_sec": elapsed,
            }), 200

    except FileNotFoundError as e:
        _metrics["errors"] += 1
        raise NotFoundError(str(e))
    except ExtractionError as e:
        _metrics["errors"] += 1
        raise ValidationError(f"Extraction failed: {e}")
    except Exception as e:
        _metrics["errors"] += 1
        logger.error(f"Unhandled error: {e}", exc_info=True)
        raise
