"""Test fixtures and shared configuration."""

import os
import sys
import tempfile

import pytest

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture
def sample_text():
    """Sample text for chunking/embedding tests."""
    return (
        "Machine learning is a subset of artificial intelligence. "
        "It focuses on building systems that learn from data. "
        "Deep learning is a subset of machine learning that uses neural networks. "
        "Natural language processing enables computers to understand human language. "
        "Retrieval-Augmented Generation combines search with generation. "
        "Vector databases store high-dimensional embeddings for similarity search. "
        "Document vectorization converts text into numerical representations. "
        "This enables semantic search and question-answering systems. "
        "The process involves text extraction, chunking, and embedding generation. "
        "Cloud services provide scalable infrastructure for these pipelines."
    )


@pytest.fixture
def long_text():
    """Long text for comprehensive chunking tests."""
    return " ".join([f"Sentence number {i} contains important information about topic {i % 10}." for i in range(200)])


@pytest.fixture
def tmp_txt_file(sample_text):
    """Create a temporary text file."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write(sample_text)
        return f.name


@pytest.fixture
def app_client():
    """Flask test client."""
    from src.app import app
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client
