# Contributing to extract-embed

Thank you for your interest in contributing! Here's how to get started.

## Development Setup

```bash
# Clone the repository
git clone https://github.com/Lashaa1/llm-document-vectorizer.git
cd llm-document-vectorizer

# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dev dependencies
pip install -r requirements-dev.txt
```

## Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=src --cov-report=term-missing

# Run specific test file
pytest tests/test_chunking.py -v
```

## Code Standards

- **Type hints** on all function signatures
- **Docstrings** for all public classes and methods
- **Tests** for every new feature or bug fix
- **Lint** with `ruff check src/ tests/`
- Follow existing module patterns (extractors, chunking, embeddings)

## Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Write tests for your changes
4. Ensure all tests pass (`pytest tests/ -v`)
5. Commit with descriptive messages
6. Push to your fork and open a Pull Request

## Adding a New Extractor

1. Create `src/extractors/your_extractor.py` extending `BaseExtractor`
2. Implement `supports()` and `extract()` methods
3. Register in `src/app.py` → `EXTRACTORS` list
4. Add tests in `tests/test_extractors.py`

## Adding a New Embedding Provider

1. Create provider class in `src/embeddings/providers.py` extending `BaseEmbedder`
2. Register in `create_embedder()` factory function
3. Add tests in `tests/test_embeddings.py`

## Contact

Lasha Amashukeli — lasha_amashukeli@yahoo.fr
