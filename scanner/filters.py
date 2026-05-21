"""
AskMyLaptop AI — File Filters
Determines which files and directories should be skipped during scanning.
No file contents are read here — decisions are based on name/extension only.
"""

from __future__ import annotations

import os

# ─────────────────────────────────────────────────────────────────────────────
# Directories to skip entirely (never recurse into these)
# ─────────────────────────────────────────────────────────────────────────────
SKIP_DIRECTORIES: frozenset[str] = frozenset({
    # Version control
    ".git",
    ".svn",
    ".hg",
    # Python artefacts
    "__pycache__",
    ".venv",
    "venv",
    "env",
    ".env",
    "site-packages",
    # Node / JS
    "node_modules",
    ".next",
    ".nuxt",
    "dist",
    "build",
    # IDE / editor
    ".idea",
    ".vscode",
    # OS artefacts
    "$RECYCLE.BIN",
    "System Volume Information",
    ".Trash-1000",
    # Caches
    ".cache",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    # Jetro internal
    ".jetro",
})

# ─────────────────────────────────────────────────────────────────────────────
# File extensions to skip (not useful for knowledge retrieval)
# ─────────────────────────────────────────────────────────────────────────────
SKIP_EXTENSIONS: frozenset[str] = frozenset({
    # Compiled / binary artefacts
    ".pyc", ".pyo", ".pyd",
    ".class", ".o", ".obj", ".a", ".lib",
    ".dll", ".so", ".dylib", ".exe", ".bin",
    # Temp / lock files
    ".tmp", ".temp", ".lock", ".lck",
    # Logs (system-level; user logs may still be useful — keep by default)
    # ".log",   # intentionally left out so user log files are indexed
    # Package / archive internals
    ".whl", ".egg",
    # OS metadata
    ".ds_store", ".lnk", ".url",
    # Thumbnails
    ".thumbs", ".db",
})

# ─────────────────────────────────────────────────────────────────────────────
# Exact filenames to skip
# ─────────────────────────────────────────────────────────────────────────────
SKIP_FILENAMES: frozenset[str] = frozenset({
    ".DS_Store",
    "Thumbs.db",
    "desktop.ini",
    ".gitignore",
    ".gitattributes",
    "package-lock.json",
    "yarn.lock",
    "poetry.lock",
    "Pipfile.lock",
})

# ─────────────────────────────────────────────────────────────────────────────
# Public filter functions
# ─────────────────────────────────────────────────────────────────────────────

def should_skip_directory(dir_name: str) -> bool:
    """
    Return True if the directory should NOT be recursed into.

    Args:
        dir_name: The bare directory name (not a full path).
    """
    return dir_name in SKIP_DIRECTORIES or dir_name.startswith(".")


def should_skip_file(file_path: str) -> bool:
    """
    Return True if the file should NOT be indexed.

    Args:
        file_path: Full or relative path to the file.
    """
    filename = os.path.basename(file_path)
    _, ext = os.path.splitext(filename)

    if filename in SKIP_FILENAMES:
        return True

    if ext.lower() in SKIP_EXTENSIONS:
        return True

    return False


def is_supported_extension(file_path: str) -> bool:
    """
    Return True if the file has an extension that is likely to contain
    useful text content for future RAG phases.

    This does NOT filter during Phase 2 scanning — all non-skipped files
    are indexed. This is provided as a convenience for Phase 3+ callers.
    """
    _, ext = os.path.splitext(file_path)
    return ext.lower() in _SUPPORTED_EXTENSIONS


_SUPPORTED_EXTENSIONS: frozenset[str] = frozenset({
    # Documents
    ".pdf", ".docx", ".doc", ".odt",
    ".pptx", ".ppt", ".xlsx", ".xls",
    # Text
    ".txt", ".md", ".rst", ".csv",
    # Code
    ".py", ".js", ".ts", ".jsx", ".tsx",
    ".java", ".c", ".cpp", ".h", ".hpp",
    ".go", ".rs", ".rb", ".php",
    ".sh", ".bat", ".ps1",
    ".html", ".htm", ".css",
    ".yaml", ".yml", ".toml", ".ini", ".cfg",
    ".json", ".xml",
    # Notebooks
    ".ipynb",
})
