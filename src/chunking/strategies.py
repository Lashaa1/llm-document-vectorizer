"""Text chunking strategies for document splitting."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class Chunk:
    """A text chunk with position metadata."""
    id: int
    text: str
    start_char: int
    end_char: int
    metadata: dict = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class BaseChunker(ABC):
    """Abstract base class for text chunking strategies."""

    def __init__(self, chunk_size: int = 800, chunk_overlap: int = 200):
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")
        if chunk_overlap < 0:
            raise ValueError("chunk_overlap must be non-negative")
        if chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap must be less than chunk_size")
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    @abstractmethod
    def split(self, text: str) -> list[Chunk]:
        """Split text into chunks."""


class FixedChunker(BaseChunker):
    """Split text into fixed-size chunks with overlap."""

    def split(self, text: str) -> list[Chunk]:
        chunks: list[Chunk] = []
        step = self.chunk_size - self.chunk_overlap
        start = 0
        idx = 0

        while start < len(text):
            end = min(start + self.chunk_size, len(text))
            chunk_text = text[start:end]

            if chunk_text.strip():
                chunks.append(Chunk(
                    id=idx,
                    text=chunk_text,
                    start_char=start,
                    end_char=end,
                ))
                idx += 1

            start += step

        return chunks


class RecursiveChunker(BaseChunker):
    """Split text using recursive separator-based strategy.

    Tries to split on the most semantically meaningful separators first
    (paragraphs, then sentences, then words), falling back to character
    splits only when necessary. This produces higher-quality chunks for RAG.
    """

    DEFAULT_SEPARATORS = ("\n\n", "\n", ". ", " ", "")

    def __init__(
        self,
        chunk_size: int = 800,
        chunk_overlap: int = 200,
        separators: Optional[tuple[str, ...]] = None,
    ):
        super().__init__(chunk_size, chunk_overlap)
        self.separators = separators or self.DEFAULT_SEPARATORS

    def split(self, text: str) -> list[Chunk]:
        raw_chunks = self._recursive_split(text, list(self.separators))

        # Merge small chunks and apply overlap
        merged = self._merge_with_overlap(raw_chunks)

        return [
            Chunk(id=i, text=chunk, start_char=0, end_char=len(chunk))
            for i, chunk in enumerate(merged)
            if chunk.strip()
        ]

    def _recursive_split(self, text: str, separators: list[str]) -> list[str]:
        """Recursively split text using hierarchical separators."""
        if not text:
            return []

        if len(text) <= self.chunk_size:
            return [text]

        if not separators:
            # Last resort: character-level split
            return [text[i:i + self.chunk_size] for i in range(0, len(text), self.chunk_size)]

        separator = separators[0]
        remaining_separators = separators[1:]

        if separator == "":
            return [text[i:i + self.chunk_size] for i in range(0, len(text), self.chunk_size)]

        parts = text.split(separator)
        result: list[str] = []
        current = ""

        for part in parts:
            candidate = f"{current}{separator}{part}" if current else part

            if len(candidate) <= self.chunk_size:
                current = candidate
            else:
                if current:
                    result.append(current)
                # If part itself is too large, split it recursively
                if len(part) > self.chunk_size:
                    result.extend(self._recursive_split(part, remaining_separators))
                    current = ""
                else:
                    current = part

        if current:
            result.append(current)

        return result

    def _merge_with_overlap(self, chunks: list[str]) -> list[str]:
        """Apply overlap between consecutive chunks."""
        if not chunks or self.chunk_overlap == 0:
            return chunks

        result: list[str] = []
        for i, chunk in enumerate(chunks):
            if i > 0 and self.chunk_overlap > 0:
                prev = chunks[i - 1]
                overlap_text = prev[-self.chunk_overlap:]
                chunk = overlap_text + chunk

                # Trim if exceeds size
                if len(chunk) > self.chunk_size:
                    chunk = chunk[:self.chunk_size]

            result.append(chunk)

        return result
