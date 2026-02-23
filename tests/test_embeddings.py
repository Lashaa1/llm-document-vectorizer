"""Tests for embedding providers."""

import pytest

from src.embeddings.providers import HashEmbedder, create_embedder


class TestHashEmbedder:
    """Tests for hash-based embedding provider."""

    def setup_method(self):
        self.embedder = HashEmbedder(dimension=384)

    def test_embed_single_text(self):
        vec = self.embedder.embed_single("Hello world")
        assert len(vec) == 384
        assert all(isinstance(v, float) for v in vec)

    def test_embed_batch(self):
        texts = ["Hello", "World", "Test"]
        vectors = self.embedder.embed(texts)
        assert len(vectors) == 3
        assert all(len(v) == 384 for v in vectors)

    def test_deterministic(self):
        """Same input produces same output."""
        v1 = self.embedder.embed_single("test text")
        v2 = self.embedder.embed_single("test text")
        assert v1 == v2

    def test_different_inputs_different_vectors(self):
        v1 = self.embedder.embed_single("hello")
        v2 = self.embedder.embed_single("world")
        assert v1 != v2

    def test_values_in_range(self):
        vec = self.embedder.embed_single("Test normalization")
        assert all(0.0 <= v <= 1.0 for v in vec)

    def test_custom_dimension(self):
        embedder = HashEmbedder(dimension=128)
        vec = embedder.embed_single("test")
        assert len(vec) == 128

    def test_empty_list(self):
        vectors = self.embedder.embed([])
        assert vectors == []


class TestCreateEmbedder:
    """Tests for embedder factory function."""

    def test_create_hash_embedder(self):
        embedder = create_embedder(provider="hash", dimension=256)
        assert isinstance(embedder, HashEmbedder)
        assert embedder.dimension == 256

    def test_create_unknown_provider_raises(self):
        with pytest.raises(ValueError, match="Unknown embedding provider"):
            create_embedder(provider="unknown")

    def test_default_is_hash(self):
        embedder = create_embedder()
        assert isinstance(embedder, HashEmbedder)
