"""Tests for Flask API endpoints."""

import json


class TestHealthEndpoint:
    """Tests for health check endpoint."""

    def test_get_root_returns_healthy(self, app_client):
        response = app_client.get("/")
        assert response.status_code == 200
        data = response.get_json()
        assert data["status"] == "healthy"
        assert data["service"] == "extract-embed"
        assert "version" in data

    def test_get_health_returns_healthy(self, app_client):
        response = app_client.get("/health")
        assert response.status_code == 200
        data = response.get_json()
        assert data["status"] == "healthy"

    def test_health_includes_config(self, app_client):
        response = app_client.get("/health")
        data = response.get_json()
        assert "config" in data
        assert "chunk_size" in data["config"]
        assert "embedding_provider" in data["config"]


class TestMetricsEndpoint:
    """Tests for metrics endpoint."""

    def test_get_metrics(self, app_client):
        response = app_client.get("/metrics")
        assert response.status_code == 200
        data = response.get_json()
        assert "metrics" in data
        assert "files_processed" in data["metrics"]
        assert "started_at" in data["metrics"]


class TestProcessEndpoint:
    """Tests for document processing endpoint."""

    def test_post_without_json_returns_400(self, app_client):
        response = app_client.post("/", data="not json", content_type="text/plain")
        assert response.status_code == 400

    def test_post_missing_fields_returns_400(self, app_client):
        response = app_client.post(
            "/",
            data=json.dumps({"bucket": "test"}),
            content_type="application/json",
        )
        assert response.status_code == 400

    def test_post_output_file_skipped(self, app_client):
        response = app_client.post(
            "/",
            data=json.dumps({"bucket": "test", "name": "doc.vectors.json"}),
            content_type="application/json",
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data["status"] == "skipped"

    def test_post_unsupported_format_returns_415(self, app_client):
        response = app_client.post(
            "/",
            data=json.dumps({"bucket": "test", "name": "file.xyz"}),
            content_type="application/json",
        )
        assert response.status_code == 415

    def test_cloudevents_envelope_parsed(self, app_client):
        """CloudEvents wraps data in a 'data' field."""
        response = app_client.post(
            "/",
            data=json.dumps({"data": {"bucket": "test", "name": "doc.vectors.json"}}),
            content_type="application/json",
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data["status"] == "skipped"
