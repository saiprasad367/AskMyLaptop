"""
AskMyLaptop AI — Metadata Extractor
Collects structured metadata for a single file.
No file contents are read — only filesystem attributes.
"""

from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import TypedDict

from logs.logger import get_logger

logger = get_logger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# Data model
# ─────────────────────────────────────────────────────────────────────────────

class FileMetadata(TypedDict):
    """Structured representation of a single file's metadata."""
    filename: str           # basename,  e.g. "resume.pdf"
    extension: str          # lowercased, e.g. ".pdf"
    absolute_path: str      # full normalised OS path
    size_bytes: int         # file size in bytes
    created_time: str       # ISO-8601 UTC string
    modified_time: str      # ISO-8601 UTC string
    parent_directory: str   # name of the immediate parent folder


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def _epoch_to_iso(epoch: float) -> str:
    """Convert a POSIX timestamp to an ISO-8601 UTC string."""
    return datetime.fromtimestamp(epoch, tz=timezone.utc).isoformat()


# ─────────────────────────────────────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────────────────────────────────────

def extract_metadata(file_path: str) -> FileMetadata | None:
    """
    Extract filesystem metadata for the given file.

    Uses os.stat() — no file contents are read.

    Args:
        file_path: Absolute path to the file.

    Returns:
        A FileMetadata dict, or None if the file cannot be stat-ed.
    """
    try:
        stat = os.stat(file_path)
    except (OSError, PermissionError) as exc:
        logger.warning("Cannot stat file %r: %s", file_path, exc)
        return None

    filename = os.path.basename(file_path)
    _, ext = os.path.splitext(filename)
    parent_dir = os.path.basename(os.path.dirname(file_path))

    # On Windows, st_ctime is the creation time.
    # On Unix, st_ctime is the last metadata-change time.
    # We record both under the "created_time" key; it is informational only.
    created_time = _epoch_to_iso(stat.st_ctime)
    modified_time = _epoch_to_iso(stat.st_mtime)

    return FileMetadata(
        filename=filename,
        extension=ext.lower(),
        absolute_path=os.path.normpath(file_path),
        size_bytes=stat.st_size,
        created_time=created_time,
        modified_time=modified_time,
        parent_directory=parent_dir,
    )
