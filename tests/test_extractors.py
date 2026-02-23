"""Tests for text extractors."""

import os
import tempfile

import pytest

from src.extractors.base import ExtractionError
from src.extractors.txt_extractor import TxtExtractor
from src.extractors.pdf_extractor import PdfExtractor
from src.extractors.docx_extractor import DocxExtractor


class TestTxtExtractor:
    """Tests for plain text extractor."""

    def setup_method(self):
        self.extractor = TxtExtractor()

    def test_supports_txt(self):
        assert self.extractor.supports("txt") is True
        assert self.extractor.supports("TXT") is True
        assert self.extractor.supports("md") is True

    def test_does_not_support_pdf(self):
        assert self.extractor.supports("pdf") is False

    def test_extract_text_file(self, tmp_txt_file):
        result = self.extractor.extract(tmp_txt_file)
        assert result.text
        assert result.char_count > 0
        assert result.metadata["format"] == "txt"
        assert result.metadata["encoding"] == "utf-8"
        os.unlink(tmp_txt_file)

    def test_extract_empty_file_raises(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("")
            path = f.name
        with pytest.raises(ExtractionError):
            self.extractor.extract(path)
        os.unlink(path)

    def test_extract_whitespace_only_raises(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("   \n\n  \t  ")
            path = f.name
        with pytest.raises(ExtractionError):
            self.extractor.extract(path)
        os.unlink(path)

    def test_extract_utf8_content(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write("Привет мир! Тест кириллицы. 日本語テスト。")
            path = f.name
        result = self.extractor.extract(path)
        assert "Привет" in result.text
        assert result.metadata["encoding"] == "utf-8"
        os.unlink(path)


class TestPdfExtractor:
    """Tests for PDF extractor."""

    def setup_method(self):
        self.extractor = PdfExtractor()

    def test_supports_pdf(self):
        assert self.extractor.supports("pdf") is True
        assert self.extractor.supports("PDF") is True
        assert self.extractor.supports("docx") is False

    def test_extract_nonexistent_raises(self):
        with pytest.raises(ExtractionError):
            self.extractor.extract("/nonexistent/file.pdf")


class TestDocxExtractor:
    """Tests for DOCX extractor."""

    def setup_method(self):
        self.extractor = DocxExtractor()

    def test_supports_docx(self):
        assert self.extractor.supports("docx") is True
        assert self.extractor.supports("DOCX") is True
        assert self.extractor.supports("pdf") is False

    def test_extract_nonexistent_raises(self):
        with pytest.raises(ExtractionError):
            self.extractor.extract("/nonexistent/file.docx")
