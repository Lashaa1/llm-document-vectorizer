"""DOCX text extractor using python-docx."""

import logging

from src.extractors.base import BaseExtractor, ExtractionError, ExtractionResult

logger = logging.getLogger(__name__)


class DocxExtractor(BaseExtractor):
    """Extract text from DOCX documents using python-docx."""

    def supports(self, extension: str) -> bool:
        return extension.lower() == "docx"

    def extract(self, file_path: str) -> ExtractionResult:
        """Extract text from all paragraphs and tables of a DOCX file."""
        try:
            from docx import Document
        except ImportError:
            raise ExtractionError("python-docx is required for DOCX extraction")

        try:
            doc = Document(file_path)

            # Extract paragraphs
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]

            # Extract table content
            table_texts: list[str] = []
            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                    if row_text:
                        table_texts.append(row_text)

            all_parts = paragraphs + table_texts
            full_text = "\n\n".join(all_parts)

            if not full_text.strip():
                raise ExtractionError(f"No extractable text found in DOCX: {file_path}")

            logger.info(f"Extracted {len(paragraphs)} paragraphs, {len(table_texts)} table rows from DOCX")

            return ExtractionResult(
                text=full_text,
                metadata={
                    "format": "docx",
                    "paragraphs": len(paragraphs),
                    "tables": len(doc.tables),
                },
            )

        except ExtractionError:
            raise
        except Exception as e:
            raise ExtractionError(f"DOCX extraction failed: {e}") from e
