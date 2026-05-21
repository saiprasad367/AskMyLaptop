"""
AskMyLaptop AI — Text Normalizer
Cleans raw extracted text so it is suitable for chunking and embedding.

Pipeline:
    Raw Text
      → Strip null / control characters
      → Normalize Unicode (NFC)
      → Collapse whitespace within lines
      → Remove excessive blank lines
      → Strip leading/trailing whitespace
      → Output
"""

from __future__ import annotations

import re
import unicodedata


# ── Regex patterns compiled once at import time ──────────────────────────────

# Remove null bytes explicitly
_NULL_BYTES_RE = re.compile(r"\x00")

# Remove remaining non-printable control chars (keep \n \r \t and printable range)
_CTRL_CHARS_RE = re.compile(r"[\x01-\x08\x0b\x0c\x0e-\x1f\x7f]")

# Collapse runs of spaces/tabs within a single line into one space
_INLINE_WHITESPACE_RE = re.compile(r"[ \t]+")

# Collapse 3+ consecutive blank lines into exactly 2
_EXCESS_BLANK_LINES_RE = re.compile(r"\n{3,}")


def normalize(text: str) -> str:
    """
    Normalize raw extracted text.

    Args:
        text: Raw string from a parser.

    Returns:
        Cleaned, normalized plain-text string.
    """
    if not text:
        return ""

    # 1. Unicode normalization (NFC — canonical decomposition then composition)
    text = unicodedata.normalize("NFC", text)

    # 2. Remove null bytes first, then other stray control characters
    text = _NULL_BYTES_RE.sub("", text)
    text = _CTRL_CHARS_RE.sub(" ", text)

    # 3. Normalize Windows-style line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # 4. Collapse inline whitespace (spaces/tabs) within each line
    lines = text.split("\n")
    lines = [_INLINE_WHITESPACE_RE.sub(" ", line) for line in lines]
    text = "\n".join(lines)

    # 5. Remove excessive blank lines (more than 2 consecutive → 2)
    text = _EXCESS_BLANK_LINES_RE.sub("\n\n", text)

    # 6. Strip leading/trailing whitespace from the whole document
    text = text.strip()

    return text
