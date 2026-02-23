"""Tests for text chunking strategies."""

import pytest

from src.chunking.strategies import Chunk, FixedChunker, RecursiveChunker


class TestFixedChunker:
    """Tests for fixed-size chunking."""

    def test_basic_chunking(self, sample_text):
        chunker = FixedChunker(chunk_size=100, chunk_overlap=20)
        chunks = chunker.split(sample_text)
        assert len(chunks) > 1
        assert all(isinstance(c, Chunk) for c in chunks)

    def test_chunk_ids_sequential(self, sample_text):
        chunker = FixedChunker(chunk_size=100, chunk_overlap=0)
        chunks = chunker.split(sample_text)
        ids = [c.id for c in chunks]
        assert ids == list(range(len(chunks)))

    def test_empty_text_returns_empty(self):
        chunker = FixedChunker(chunk_size=100, chunk_overlap=0)
        assert chunker.split("") == []

    def test_small_text_single_chunk(self):
        chunker = FixedChunker(chunk_size=1000, chunk_overlap=0)
        chunks = chunker.split("Hello world")
        assert len(chunks) == 1
        assert chunks[0].text == "Hello world"

    def test_overlap_produces_more_chunks(self, long_text):
        no_overlap = FixedChunker(chunk_size=200, chunk_overlap=0)
        with_overlap = FixedChunker(chunk_size=200, chunk_overlap=50)
        assert len(with_overlap.split(long_text)) >= len(no_overlap.split(long_text))

    def test_invalid_chunk_size_raises(self):
        with pytest.raises(ValueError):
            FixedChunker(chunk_size=0)

    def test_overlap_exceeds_size_raises(self):
        with pytest.raises(ValueError):
            FixedChunker(chunk_size=100, chunk_overlap=100)

    def test_negative_overlap_raises(self):
        with pytest.raises(ValueError):
            FixedChunker(chunk_size=100, chunk_overlap=-1)


class TestRecursiveChunker:
    """Tests for recursive chunking strategy."""

    def test_basic_chunking(self, sample_text):
        chunker = RecursiveChunker(chunk_size=150, chunk_overlap=30)
        chunks = chunker.split(sample_text)
        assert len(chunks) > 1
        assert all(isinstance(c, Chunk) for c in chunks)

    def test_respects_paragraph_boundaries(self):
        text = "Paragraph one.\n\nParagraph two.\n\nParagraph three."
        chunker = RecursiveChunker(chunk_size=1000, chunk_overlap=0)
        chunks = chunker.split(text)
        assert len(chunks) == 1  # All fits in one chunk

    def test_splits_long_paragraphs(self, long_text):
        chunker = RecursiveChunker(chunk_size=200, chunk_overlap=50)
        chunks = chunker.split(long_text)
        assert len(chunks) > 5

    def test_no_empty_chunks(self, long_text):
        chunker = RecursiveChunker(chunk_size=100, chunk_overlap=20)
        chunks = chunker.split(long_text)
        assert all(chunk.text.strip() for chunk in chunks)

    def test_custom_separators(self, sample_text):
        chunker = RecursiveChunker(
            chunk_size=200,
            chunk_overlap=0,
            separators=(". ", " ", ""),
        )
        chunks = chunker.split(sample_text)
        assert len(chunks) > 0

    def test_chunk_ids_are_sequential(self, sample_text):
        chunker = RecursiveChunker(chunk_size=100, chunk_overlap=20)
        chunks = chunker.split(sample_text)
        for i, chunk in enumerate(chunks):
            assert chunk.id == i
