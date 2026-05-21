"""
AskMyLaptop AI — Parser Factory
Maps file extensions to the correct concrete parser.

Usage:
    factory = ParserFactory()
    parser  = factory.get_parser("/path/to/resume.pdf")
    text    = parser.extract_text("/path/to/resume.pdf")
"""

from __future__ import annotations

import os

from logs.logger import get_logger
from parser.base_parser import BaseParser
from parser.code_parser import CodeParser
from parser.docx_parser import DOCXParser
from parser.pdf_parser import PDFParser
from parser.text_parser import TextParser

logger = get_logger(__name__)


# ── Extension → parser class mapping ─────────────────────────────────────────

_EXTENSION_MAP: dict[str, type[BaseParser]] = {
    # Documents
    ".pdf":  PDFParser,
    ".docx": DOCXParser,
    ".doc":  DOCXParser,   # python-docx handles some .doc files
    # Plain text / markup
    ".txt":  TextParser,
    ".md":   TextParser,
    ".rst":  TextParser,
    ".csv":  TextParser,
    ".json": TextParser,
    ".xml":  TextParser,
    ".yaml": TextParser,
    ".yml":  TextParser,
    ".toml": TextParser,
    ".ini":  TextParser,
    ".cfg":  TextParser,
    # Source code
    ".py":   CodeParser,
    ".java": CodeParser,
    ".js":   CodeParser,
    ".ts":   CodeParser,
    ".jsx":  CodeParser,
    ".tsx":  CodeParser,
    ".html": CodeParser,
    ".htm":  CodeParser,
    ".css":  CodeParser,
    ".sh":   CodeParser,
    ".bat":  CodeParser,
    ".ps1":  CodeParser,
    ".go":   CodeParser,
    ".rs":   CodeParser,
    ".rb":   CodeParser,
    ".php":  CodeParser,
    ".c":    CodeParser,
    ".cpp":  CodeParser,
    ".h":    CodeParser,
    ".hpp":  CodeParser,
    ".ipynb": TextParser,  # Jupyter notebooks are JSON under the hood
}

# ── Cached singleton instances (one per parser type) ─────────────────────────
_INSTANCES: dict[type[BaseParser], BaseParser] = {}


def _get_instance(cls: type[BaseParser]) -> BaseParser:
    if cls not in _INSTANCES:
        _INSTANCES[cls] = cls()
    return _INSTANCES[cls]


class ParserFactory:
    """
    Returns the correct parser for a given file path.

    Parsers are singletons — they are stateless and safe to reuse.
    """

    def get_parser(self, file_path: str) -> BaseParser | None:
        """
        Look up the parser for a file by its extension.

        Args:
            file_path: Path to the file (only the extension is used).

        Returns:
            A concrete BaseParser instance, or None if unsupported.
        """
        _, ext = os.path.splitext(file_path)
        ext = ext.lower()

        cls = _EXTENSION_MAP.get(ext)
        if cls is None:
            logger.debug("ParserFactory: no parser for extension %r (%r)", ext, file_path)
            return None

        parser = _get_instance(cls)
        logger.debug(
            "ParserFactory: %s → %s", os.path.basename(file_path), parser.name
        )
        return parser

    def is_supported(self, file_path: str) -> bool:
        """Return True if a parser exists for this file's extension."""
        return self.get_parser(file_path) is not None

    @staticmethod
    def supported_extensions() -> list[str]:
        """Return all extensions currently mapped to a parser."""
        return sorted(_EXTENSION_MAP.keys())
