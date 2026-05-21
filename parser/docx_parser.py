"""
AskMyLaptop AI — DOCX Parser
Uses python-docx to extract paragraphs from Word documents.

Install: pip install python-docx
"""

from __future__ import annotations

from logs.logger import get_logger
from parser.base_parser import BaseParser

logger = get_logger(__name__)


class DOCXParser(BaseParser):
    """
    Extracts text from .docx files paragraph by paragraph.

    Handles:
      - Plain paragraphs
      - Table cell text
      - Nested structures (headers, footers are skipped in Phase 3)
    """

    def extract_text(self, file_path: str) -> str:
        try:
            from docx import Document  # python-docx
        except ImportError as exc:
            raise RuntimeError(
                "python-docx is not installed. Run: pip install python-docx"
            ) from exc

        try:
            doc = Document(file_path)
        except Exception as exc:
            raise RuntimeError(
                f"Cannot open DOCX {file_path!r}: {exc}"
            ) from exc

        parts: list[str] = []

        # ── Body paragraphs ───────────────────────────────────────────────────
        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                parts.append(text)

        # ── Table cells ───────────────────────────────────────────────────────
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    text = cell.text.strip()
                    if text:
                        parts.append(text)

        result = "\n".join(parts)
        logger.debug(
            "DOCXParser: extracted %d chars from %r",
            len(result), file_path,
        )
        return result
