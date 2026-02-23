"""Embedding generation providers."""

import hashlib
import logging
from abc import ABC, abstractmethod
from typing import Optional

logger = logging.getLogger(__name__)


class BaseEmbedder(ABC):
    """Abstract base class for embedding providers."""

    def __init__(self, dimension: int = 384):
        self.dimension = dimension

    @abstractmethod
    def embed(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for a list of texts.

        Args:
            texts: List of text strings to embed.

        Returns:
            List of embedding vectors (each a list of floats).
        """

    def embed_single(self, text: str) -> list[float]:
        """Embed a single text string."""
        return self.embed([text])[0]


class HashEmbedder(BaseEmbedder):
    """Deterministic hash-based embedding generator.

    Generates pseudo-embeddings using SHA-256 hashing. Useful for:
    - Local development without API keys
    - Testing and CI/CD pipelines
    - Cost-free prototype deployments

    Note: Hash embeddings do NOT capture semantic similarity.
    For production RAG, use HuggingFaceEmbedder or similar.
    """

    def embed(self, texts: list[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for text in texts:
            h = hashlib.sha256(text.encode("utf-8")).digest()
            # Expand hash bytes to fill target dimension
            raw = [b / 255.0 for b in h]
            vec = (raw * (self.dimension // len(raw) + 1))[:self.dimension]
            vectors.append(vec)

        logger.debug(f"Generated {len(vectors)} hash embeddings (dim={self.dimension})")
        return vectors


class HuggingFaceEmbedder(BaseEmbedder):
    """Embedding generator using HuggingFace Inference API.

    Requires HF_API_TOKEN environment variable.
    Default model: sentence-transformers/all-MiniLM-L6-v2 (384-dim).
    """

    API_URL = "https://api-inference.huggingface.co/pipeline/feature-extraction/{model}"

    def __init__(
        self,
        dimension: int = 384,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        api_token: Optional[str] = None,
        batch_size: int = 32,
    ):
        super().__init__(dimension)
        self.model_name = model_name
        self.api_token = api_token
        self.batch_size = batch_size
        self._url = self.API_URL.format(model=model_name)

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings via HuggingFace Inference API in batches."""
        import requests

        if not self.api_token:
            raise ValueError("HF_API_TOKEN is required for HuggingFace embeddings")

        headers = {"Authorization": f"Bearer {self.api_token}"}
        all_vectors: list[list[float]] = []

        for i in range(0, len(texts), self.batch_size):
            batch = texts[i : i + self.batch_size]
            response = requests.post(
                self._url,
                headers=headers,
                json={"inputs": batch, "options": {"wait_for_model": True}},
                timeout=60,
            )
            response.raise_for_status()
            vectors = response.json()
            all_vectors.extend(vectors)

        logger.info(f"Generated {len(all_vectors)} embeddings via HuggingFace ({self.model_name})")
        return all_vectors


def create_embedder(
    provider: str = "hash",
    dimension: int = 384,
    model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
    api_token: Optional[str] = None,
    batch_size: int = 32,
) -> BaseEmbedder:
    """Factory function to create the appropriate embedder.

    Args:
        provider: "hash" for local hash-based, "huggingface" for HF API.
        dimension: Embedding vector dimension.
        model_name: HuggingFace model name (only used with huggingface provider).
        api_token: HuggingFace API token (only used with huggingface provider).
        batch_size: Batch size for API calls.

    Returns:
        Configured embedder instance.
    """
    if provider == "hash":
        return HashEmbedder(dimension=dimension)
    elif provider == "huggingface":
        return HuggingFaceEmbedder(
            dimension=dimension,
            model_name=model_name,
            api_token=api_token,
            batch_size=batch_size,
        )
    else:
        raise ValueError(f"Unknown embedding provider: {provider}. Use 'hash' or 'huggingface'.")
