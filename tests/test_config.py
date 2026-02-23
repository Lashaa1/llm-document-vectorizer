"""Tests for configuration management."""

from config.settings import AppConfig, ChunkingConfig, EmbeddingConfig, ServiceConfig, StorageConfig


class TestConfiguration:
    """Tests for configuration dataclasses."""

    def test_default_chunking_config(self):
        cfg = ChunkingConfig()
        assert cfg.chunk_size == 800
        assert cfg.chunk_overlap == 200
        assert cfg.strategy == "recursive"
        assert len(cfg.separators) > 0

    def test_default_embedding_config(self):
        cfg = EmbeddingConfig()
        assert cfg.provider == "hash"
        assert cfg.dimension == 384
        assert "MiniLM" in cfg.model_name

    def test_default_storage_config(self):
        cfg = StorageConfig()
        assert cfg.output_suffix == ".vectors.json"
        assert cfg.region == "europe-west1"

    def test_default_service_config(self):
        cfg = ServiceConfig()
        assert cfg.port == 8080
        assert "pdf" in cfg.supported_extensions
        assert "docx" in cfg.supported_extensions
        assert "txt" in cfg.supported_extensions

    def test_app_config_aggregates_all(self):
        cfg = AppConfig()
        assert isinstance(cfg.chunking, ChunkingConfig)
        assert isinstance(cfg.embedding, EmbeddingConfig)
        assert isinstance(cfg.storage, StorageConfig)
        assert isinstance(cfg.service, ServiceConfig)

    def test_configs_are_frozen(self):
        cfg = ChunkingConfig()
        try:
            cfg.chunk_size = 999
            assert False, "Should have raised FrozenInstanceError"
        except AttributeError:
            pass  # Expected for frozen dataclass
