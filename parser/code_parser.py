"""
AskMyLaptop AI — Code Parser
Handles source code files: .py .java .js .ts .jsx .tsx .html .css .sh .ps1 etc.

Phase 3 rule: extract raw source text only.
No AST analysis. No symbol extraction. No embeddings.
Those belong to later phases.
"""

from __future__ import annotations

from logs.logger import get_logger
from parser.base_parser import BaseParser

logger = get_logger(__name__)

_ENCODINGS = ("utf-8", "utf-8-sig", "latin-1", "cp1252")


class CodeParser(BaseParser):
    """
    Reads source code files as raw UTF-8 text.

    Unlike TextParser, CodeParser logs at a different level and may
    be extended in future phases to strip comments, extract docstrings,
    or build symbol indexes. For now it is intentionally simple.
    """

    def extract_text(self, file_path: str) -> str:
        for encoding in _ENCODINGS:
            try:
                with open(file_path, "r", encoding=encoding, errors="strict") as fh:
                    content = fh.read()
                logger.debug("CodeParser: decoded %r with %s", file_path, encoding)
                return content
            except (UnicodeDecodeError, LookupError):
                continue
            except OSError as exc:
                raise RuntimeError(f"Cannot open {file_path!r}: {exc}") from exc

        logger.warning(
            "CodeParser: all encodings failed for %r — using utf-8 with replacement",
            file_path,
        )
        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as fh:
                return fh.read()
        except OSError as exc:
            raise RuntimeError(f"Cannot open {file_path!r}: {exc}") from exc
