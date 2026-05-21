"""
AskMyLaptop AI — Directory Scanner
Recursively walks configured directories and yields file paths.
Uses os.scandir() for efficient traversal without loading contents.
"""

from __future__ import annotations

import os
from collections.abc import Iterator

from logs.logger import get_logger
from scanner.filters import should_skip_directory, should_skip_file

logger = get_logger(__name__)


def walk_directory(root: str) -> Iterator[str]:
    """
    Recursively yield absolute file paths under *root*.

    - Skips directories listed in SKIP_DIRECTORIES (no recursion)
    - Skips files listed in SKIP_EXTENSIONS / SKIP_FILENAMES
    - Handles PermissionError gracefully (logs and continues)
    - Uses os.scandir() for performance (avoids os.walk() overhead)

    Args:
        root: Absolute path to the directory to scan.

    Yields:
        Absolute, normalised paths to each discovered file.
    """
    try:
        entries = list(os.scandir(root))
    except PermissionError as exc:
        logger.warning("Permission denied — skipping directory: %r  (%s)", root, exc)
        return
    except OSError as exc:
        logger.warning("Cannot scan directory %r: %s", root, exc)
        return

    for entry in entries:
        try:
            if entry.is_symlink():
                # Skip symlinks to prevent infinite loops
                continue

            if entry.is_dir(follow_symlinks=False):
                if should_skip_directory(entry.name):
                    logger.debug("Skipping directory: %s", entry.path)
                    continue
                # Recurse
                yield from walk_directory(entry.path)

            elif entry.is_file(follow_symlinks=False):
                if should_skip_file(entry.path):
                    logger.debug("Skipping file: %s", entry.path)
                    continue
                yield os.path.normpath(entry.path)

        except PermissionError as exc:
            logger.warning("Permission denied — skipping entry: %r  (%s)", entry.path, exc)
        except OSError as exc:
            logger.warning("OS error on entry %r: %s", entry.path, exc)


def scan_paths(paths: list[str]) -> Iterator[str]:
    """
    Walk multiple root directories and yield file paths from all of them.

    Args:
        paths: List of absolute directory paths from config scan_paths.

    Yields:
        Absolute file paths discovered across all roots.
    """
    for root in paths:
        root = os.path.normpath(root)
        if not os.path.isdir(root):
            logger.warning("Configured scan path is not a directory — skipping: %r", root)
            continue
        logger.info("Scanning directory: %s", root)
        yield from walk_directory(root)
