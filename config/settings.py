"""
Central configuration for the vectorization service.
Supports environment variables with sensible defaults.
"""

import os
from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class ChunkingConfig:
    """Text chunking configuration."""
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "800"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "200"))
    strategy: str = os.getenv("CHUNK_STRATEGY", "recursive")  # fixed | recursive
    separators: tuple[str, ...] = ("\n\n", "\n", ". ", " ", "")


@dataclass(frozen=True)
class EmbeddingConfig:
    """Embedding generation configuration."""
    provider: str = os.getenv("EMBEDDING_PROVIDER", "hash")  # hash | huggingface
    dimension: int = int(os.getenv("EMBEDDING_DIM", "384"))
    model_name: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    hf_api_token: Optional[str] = os.getenv("HF_API_TOKEN")
    batch_size: int = int(os.getenv("EMBEDDING_BATCH_SIZE", "32"))


@dataclass(frozen=True)
class StorageConfig:
    """Google Cloud Storage configuration."""
    default_bucket: str = os.getenv("GCS_BUCKET", "for_vectorization")
    output_suffix: str = os.getenv("OUTPUT_SUFFIX", ".vectors.json")
    region: str = os.getenv("GCP_REGION", "europe-west1")
    project_id: str = os.getenv("GCP_PROJECT", "nth-autumn-485006-t2")


@dataclass(frozen=True)
class ServiceConfig:
    """Service-level configuration."""
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "8080"))
    debug: bool = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    max_file_size_mb: int = int(os.getenv("MAX_FILE_SIZE_MB", "50"))
    supported_extensions: tuple[str, ...] = ("pdf", "docx", "txt")


@dataclass(frozen=True)
class AppConfig:
    """Root configuration aggregating all sub-configs."""
    chunking: ChunkingConfig = field(default_factory=ChunkingConfig)
    embedding: EmbeddingConfig = field(default_factory=EmbeddingConfig)
    storage: StorageConfig = field(default_factory=StorageConfig)
    service: ServiceConfig = field(default_factory=ServiceConfig)


# Singleton instance
config = AppConfig()
