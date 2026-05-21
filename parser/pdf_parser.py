"""
AskMyLaptop AI — PDF Parser
Uses PyMuPDF (fitz) for fast, accurate PDF text extraction.

Install: pip install pymupdf
"""

from __future__ import annotations

from logs.logger import get_logger
from parser.base_parser import BaseParser

logger = get_logger(__name__)


class PDFParser(BaseParser):
    """
    Extracts text from PDF files using PyMuPDF.

    Page text is joined with newlines.
    Handles:
      - Multi-page PDFs
      - Scanned PDFs (returns empty string — OCR is a future phase)
      - Password-protected PDFs (raises RuntimeError)
      - Corrupt PDFs (raises RuntimeError)
    """

    def extract_text(self, file_path: str) -> str:
        try:
            import fitz  # PyMuPDF
        except ImportError as exc:
            raise RuntimeError(
                "PyMuPDF is not installed. Run: pip install pymupdf"
            ) from exc

        try:
            doc = fitz.open(file_path)
        except Exception as exc:
            raise RuntimeError(f"Cannot open PDF {file_path!r}: {exc}") from exc

        if doc.is_encrypted:
            doc.close()
            raise RuntimeError(
                f"PDF is password-protected and cannot be parsed: {file_path!r}"
            )

        pages: list[str] = []
        for page_num, page in enumerate(doc, start=1):
            try:
                text = page.get_text("text")  # plain text, preserves layout
                if text.strip():
                    pages.append(text)
            except Exception as exc:
                logger.warning(
                    "PDFParser: error on page %d of %r: %s", page_num, file_path, exc
                )

        doc.close()
        result = "\n".join(pages)
        logger.debug(
            "PDFParser: extracted %d chars from %d page(s) of %r",
            len(result), len(pages), file_path,
        )
        return result
