"""
AskMyLaptop AI — Text / Markup Parser
Handles: .txt  .md  .rst  .csv  .json  .xml  .yaml  .yml  .toml  .ini  .cfg
"""

from __future__ import annotations

from logs.logger import get_logger
from parser.base_parser import BaseParser

logger = get_logger(__name__)

# Encoding fallback chain: try each in order until one succeeds
_ENCODINGS = ("utf-8", "utf-8-sig", "latin-1", "cp1252")


class TextParser(BaseParser):
    """
    Reads plain text / markup files.
    Tries multiple encodings before giving up.
    Does NOT interpret structure (Markdown, JSON hierarchy, etc.) —
    raw text is sufficient for Phase 3.
    """

    def extract_text(self, file_path: str) -> str:
        for encoding in _ENCODINGS:
            try:
                with open(file_path, "r", encoding=encoding, errors="strict") as fh:
                    content = fh.read()
                logger.debug("TextParser: decoded %r with %s", file_path, encoding)
                return content
            except (UnicodeDecodeError, LookupError):
                continue
            except OSError as exc:
                raise RuntimeError(f"Cannot open {file_path!r}: {exc}") from exc

        # All encodings failed — read with replacement characters
        logger.warning(
            "TextParser: all encodings failed for %r — using utf-8 with replacement",
            file_path,
        )
        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as fh:
                return fh.read()
        except OSError as exc:
            raise RuntimeError(f"Cannot open {file_path!r}: {exc}") from exc
