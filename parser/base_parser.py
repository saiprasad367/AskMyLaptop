"""
AskMyLaptop AI — Base Parser
Abstract interface that every concrete parser must implement.
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class BaseParser(ABC):
    """
    Abstract base class for all file parsers.

    Every parser must implement `extract_text()`.
    It must NEVER:
      - Generate embeddings
      - Call any AI/LLM API
      - Read more than needed to produce plain text

    It MUST:
      - Return a plain UTF-8 string
      - Return an empty string (never None) on empty files
      - Raise exceptions for truly unrecoverable errors
        (caller handles them and marks status=FAILED)
    """

    @abstractmethod
    def extract_text(self, file_path: str) -> str:
        """
        Extract raw text from the file at *file_path*.

        Args:
            file_path: Absolute path to the file.

        Returns:
            Plain-text content of the file (may be empty string).

        Raises:
            Exception: If extraction is fundamentally impossible
                       (e.g. password-protected PDF, completely corrupt file).
        """
        ...

    @property
    def name(self) -> str:
        """Human-readable parser name (defaults to class name)."""
        return self.__class__.__name__
