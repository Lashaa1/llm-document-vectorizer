"""Base text extractor interface."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class ExtractionResult:
    """Result of text extraction from a document."""
    text: str
    page_count: Optional[int] = None
    char_count: int = 0
    metadata: dict = None

    def __post_init__(self):
        self.char_count = len(self.text)
        if self.metadata is None:
            self.metadata = {}


class BaseExtractor(ABC):
    """Abstract base class for document text extractors."""

    @abstractmethod
    def extract(self, file_path: str) -> ExtractionResult:
        """Extract text from a document file.

        Args:
            file_path: Path to the document file.

        Returns:
            ExtractionResult with extracted text and metadata.

        Raises:
            ExtractionError: If text extraction fails.
        """

    @abstractmethod
    def supports(self, extension: str) -> bool:
        """Check if this extractor supports the given file extension."""


class ExtractionError(Exception):
    """Raised when text extraction fails."""
