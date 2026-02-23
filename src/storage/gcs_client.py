"""Google Cloud Storage client wrapper."""

import json
import logging
import os
import tempfile
from typing import Any, Optional

logger = logging.getLogger(__name__)


class GCSClient:
    """Wrapper for Google Cloud Storage operations.

    Handles file download, upload, and existence checks with
    proper error handling and logging.
    """

    def __init__(self):
        self._client = None

    @property
    def client(self):
        """Lazy-initialize GCS client."""
        if self._client is None:
            from google.cloud import storage
            self._client = storage.Client()
        return self._client

    def download_file(self, bucket_name: str, file_name: str, local_dir: str) -> str:
        """Download a file from GCS to a local directory.

        Args:
            bucket_name: GCS bucket name.
            file_name: Object name in the bucket.
            local_dir: Local directory to save the file.

        Returns:
            Local file path.

        Raises:
            FileNotFoundError: If the object doesn't exist.
            RuntimeError: If download fails.
        """
        bucket = self.client.bucket(bucket_name)
        blob = bucket.blob(file_name)

        if not blob.exists():
            raise FileNotFoundError(f"Object not found: gs://{bucket_name}/{file_name}")

        # Handle subdirectory paths
        local_path = os.path.join(local_dir, os.path.basename(file_name))
        os.makedirs(os.path.dirname(local_path), exist_ok=True)

        logger.info(f"Downloading gs://{bucket_name}/{file_name}")
        blob.download_to_filename(local_path)
        logger.info(f"Download complete: {local_path} ({os.path.getsize(local_path)} bytes)")

        return local_path

    def upload_json(
        self,
        bucket_name: str,
        object_name: str,
        data: Any,
    ) -> str:
        """Upload JSON data to GCS.

        Args:
            bucket_name: Target GCS bucket.
            object_name: Object name for the uploaded file.
            data: Data to serialize as JSON.

        Returns:
            GCS URI of the uploaded object.
        """
        bucket = self.client.bucket(bucket_name)
        blob = bucket.blob(object_name)

        json_str = json.dumps(data, ensure_ascii=False, indent=2)
        blob.upload_from_string(json_str, content_type="application/json")

        uri = f"gs://{bucket_name}/{object_name}"
        logger.info(f"Uploaded {len(json_str)} bytes to {uri}")
        return uri

    def file_exists(self, bucket_name: str, file_name: str) -> bool:
        """Check if a file exists in GCS."""
        bucket = self.client.bucket(bucket_name)
        return bucket.blob(file_name).exists()
