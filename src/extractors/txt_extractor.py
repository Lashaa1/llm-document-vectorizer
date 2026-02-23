"""Plain text file extractor."""

import logging

from src.extractors.base import BaseExtractor, ExtractionError, ExtractionResult

logger = logging.getLogger(__name__)


class TxtExtractor(BaseExtractor):
    """Extract text from plain text files with encoding detection."""

    ENCODINGS = ("utf-8", "utf-8-sig", "latin-1", "cp1252")

    def supports(self, extension: str) -> bool:
        return extension.lower() in ("txt", "text", "md", "csv")

    def extract(self, file_path: str) -> ExtractionResult:
        """Read text file with fallback encoding detection."""
        for encoding in self.ENCODINGS:
            try:
                with open(file_path, "r", encoding=encoding, errors="strict") as f:
                    text = f.read()

                if not text.strip():
                    raise ExtractionError(f"File is empty: {file_path}")

                logger.info(f"Read TXT ({encoding}), {len(text)} chars")

                return ExtractionResult(
                    text=text,
                    metadata={
                        "format": "txt",
                        "encoding": encoding,
                        "lines": text.count("\n") + 1,
                    },
                )
            except UnicodeDecodeError:
                continue

        raise ExtractionError(f"Could not decode file with any supported encoding: {file_path}")
