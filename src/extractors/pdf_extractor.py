"""PDF text extractor using pdfplumber."""

import logging
from typing import Optional

from src.extractors.base import BaseExtractor, ExtractionError, ExtractionResult

logger = logging.getLogger(__name__)


class PdfExtractor(BaseExtractor):
    """Extract text from PDF documents using pdfplumber."""

    def supports(self, extension: str) -> bool:
        return extension.lower() == "pdf"

    def extract(self, file_path: str) -> ExtractionResult:
        """Extract text from all pages of a PDF file.

        Handles encrypted PDFs, empty pages, and malformed content gracefully.
        """
        try:
            import pdfplumber
        except ImportError:
            raise ExtractionError("pdfplumber is required for PDF extraction")

        try:
            pages_text: list[str] = []
            with pdfplumber.open(file_path) as pdf:
                for i, page in enumerate(pdf.pages):
                    try:
                        text = page.extract_text()
                        if text and text.strip():
                            pages_text.append(text)
                    except Exception as e:
                        logger.warning(f"Failed to extract page {i + 1}: {e}")
                        continue

                page_count = len(pdf.pages)

            full_text = "\n\n".join(pages_text)

            if not full_text.strip():
                raise ExtractionError(f"No extractable text found in PDF: {file_path}")

            logger.info(f"Extracted {len(pages_text)}/{page_count} pages from PDF")

            return ExtractionResult(
                text=full_text,
                page_count=page_count,
                metadata={
                    "format": "pdf",
                    "pages_extracted": len(pages_text),
                    "pages_total": page_count,
                },
            )

        except ExtractionError:
            raise
        except Exception as e:
            raise ExtractionError(f"PDF extraction failed: {e}") from e
