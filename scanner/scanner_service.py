"""
AskMyLaptop AI — Scanner Service
Orchestration layer: loads config → runs scanner → extracts metadata → persists to SQLite.

This is the single public interface that main.py or CLI callers should use.
"""

from __future__ import annotations

import time
from typing import Any

from config.config_manager import ConfigManager
from database.db_manager import DBManager
from logs.logger import get_logger
from scanner.metadata import extract_metadata
from scanner.scanner import scan_paths

logger = get_logger(__name__)


class ScanResult:
    """Holds statistics produced by a single scan run."""

    def __init__(self) -> None:
        self.total_discovered: int = 0
        self.inserted: int = 0
        self.updated: int = 0
        self.errors: int = 0
        self.elapsed_seconds: float = 0.0

    def __repr__(self) -> str:  # pragma: no cover
        return (
            f"ScanResult(discovered={self.total_discovered}, "
            f"inserted={self.inserted}, updated={self.updated}, "
            f"errors={self.errors}, elapsed={self.elapsed_seconds:.2f}s)"
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "total_discovered": self.total_discovered,
            "inserted": self.inserted,
            "updated": self.updated,
            "errors": self.errors,
            "elapsed_seconds": round(self.elapsed_seconds, 2),
        }


class ScannerService:
    """
    High-level scanning orchestrator.

    Pipeline:
        Load Config → Get Scan Paths → Walk Directories →
        Extract Metadata → Upsert to SQLite → Return ScanResult

    Usage:
        service = ScannerService()
        result = service.scan_all()
        print(result)
    """

    def __init__(
        self,
        config_manager: ConfigManager | None = None,
        db_manager: DBManager | None = None,
    ) -> None:
        self._config_manager = config_manager or ConfigManager()
        self._db = db_manager  # if None, created per scan run

    # ─────────────────────────────────────────────────────────────────────────
    # Public API
    # ─────────────────────────────────────────────────────────────────────────

    def scan_all(self) -> ScanResult:
        """
        Run a full scan of all configured directories.

        Returns:
            ScanResult with statistics about the scan.
        """
        result = ScanResult()
        start = time.perf_counter()

        logger.info("=" * 60)
        logger.info("Scan started")
        logger.info("=" * 60)

        # ── Load configuration ────────────────────────────────────────────────
        config = self._config_manager.load_config()
        if config is None:
            logger.error("No configuration found. Run: python setup.py")
            return result

        scan_dirs: list[str] = config.get("scan_paths", [])
        if not scan_dirs:
            logger.error("No scan_paths configured.")
            return result

        logger.info("Scanning %d root director(y/ies):", len(scan_dirs))
        for p in scan_dirs:
            logger.info("  • %s", p)

        # ── Open database ─────────────────────────────────────────────────────
        db = self._db or DBManager()

        try:
            # ── Walk & index ──────────────────────────────────────────────────
            for file_path in scan_paths(scan_dirs):
                result.total_discovered += 1

                meta = extract_metadata(file_path)
                if meta is None:
                    result.errors += 1
                    continue

                try:
                    action = db.upsert_file(meta)
                    if action == "inserted":
                        result.inserted += 1
                        logger.info("Indexed: %s", meta["filename"])
                    else:
                        result.updated += 1
                        logger.debug("Updated: %s", meta["filename"])
                except Exception as exc:  # noqa: BLE001
                    result.errors += 1
                    logger.error(
                        "DB error for %r: %s", file_path, exc, exc_info=True
                    )

                # Progress heartbeat every 500 files
                if result.total_discovered % 500 == 0:
                    logger.info(
                        "Progress: %d files discovered so far …",
                        result.total_discovered,
                    )

        finally:
            if self._db is None:
                # We created the db; close it
                db.close()

        result.elapsed_seconds = time.perf_counter() - start

        logger.info("=" * 60)
        logger.info("Scan completed in %.2fs", result.elapsed_seconds)
        logger.info(
            "  Discovered: %d | Inserted: %d | Updated: %d | Errors: %d",
            result.total_discovered,
            result.inserted,
            result.updated,
            result.errors,
        )
        logger.info("=" * 60)

        return result

    # ─────────────────────────────────────────────────────────────────────────
    # Reporting helpers (thin wrappers around DBManager)
    # ─────────────────────────────────────────────────────────────────────────

    def get_summary(self) -> dict[str, Any]:
        """Return a summary of what is currently indexed in SQLite."""
        db = self._db or DBManager()
        try:
            return db.get_summary()
        finally:
            if self._db is None:
                db.close()

    def find_file(self, name: str) -> list[dict[str, Any]]:
        """Search for indexed files by partial filename (case-insensitive)."""
        db = self._db or DBManager()
        try:
            return db.find_by_filename(name)
        finally:
            if self._db is None:
                db.close()

    def find_by_extension(self, ext: str) -> list[dict[str, Any]]:
        """Return all indexed files with the given extension."""
        db = self._db or DBManager()
        try:
            return db.find_by_extension(ext)
        finally:
            if self._db is None:
                db.close()
