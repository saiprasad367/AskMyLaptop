"""
AskMyLaptop AI — Parser Service
Orchestrates the full Phase 3 pipeline:

    files table (Phase 2)
        ↓
    files_needing_parse()
        ↓
    ParserFactory → select parser
        ↓
    parser.extract_text()
        ↓
    normalizer.normalize()
        ↓
    db.upsert_document()

Key behaviours:
  - Skips files whose modified_time hasn't changed since last extraction
  - Marks failed files with status='FAILED' (never crashes)
  - Logs every decision to logs/askmylaptop.log
"""

from __future__ import annotations

import time
from typing import Any

from database.db_manager import DBManager
from logs.logger import get_logger
from parser.normalizer import normalize
from parser.parser_factory import ParserFactory

logger = get_logger(__name__)


class ParseResult:
    """Statistics from a single parse run."""

    def __init__(self) -> None:
        self.total_candidates: int = 0
        self.parsed_ok: int = 0
        self.skipped_no_parser: int = 0
        self.skipped_unchanged: int = 0
        self.empty: int = 0
        self.failed: int = 0
        self.elapsed_seconds: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "total_candidates": self.total_candidates,
            "parsed_ok": self.parsed_ok,
            "skipped_no_parser": self.skipped_no_parser,
            "skipped_unchanged": self.skipped_unchanged,
            "empty": self.empty,
            "failed": self.failed,
            "elapsed_seconds": round(self.elapsed_seconds, 2),
        }

    def __repr__(self) -> str:  # pragma: no cover
        return (
            f"ParseResult(ok={self.parsed_ok}, skipped_no_parser={self.skipped_no_parser}, "
            f"skipped_unchanged={self.skipped_unchanged}, empty={self.empty}, "
            f"failed={self.failed}, elapsed={self.elapsed_seconds:.2f}s)"
        )


class ParserService:
    """
    High-level parsing orchestrator.

    Usage:
        service = ParserService()
        result  = service.parse_all()
        print(result)
    """

    def __init__(self, db_manager: DBManager | None = None) -> None:
        self._db = db_manager  # if None, created per run
        self._factory = ParserFactory()

    # ─────────────────────────────────────────────────────────────────────────
    # Public API
    # ─────────────────────────────────────────────────────────────────────────

    def parse_all(self) -> ParseResult:
        """
        Parse every file that has not yet been extracted (or has changed).

        Returns:
            ParseResult with per-category statistics.
        """
        result = ParseResult()
        start = time.perf_counter()

        logger.info("=" * 60)
        logger.info("Parser run started")
        logger.info("=" * 60)

        db = self._db or DBManager()
        try:
            pending = db.files_needing_parse()
            result.total_candidates = len(pending)
            logger.info("Files queued for parsing: %d", result.total_candidates)

            for file_row in pending:
                file_id = file_row["id"]
                file_path = file_row["absolute_path"]
                filename = file_row["filename"]

                # ── Select parser ─────────────────────────────────────────────
                parser = self._factory.get_parser(file_path)
                if parser is None:
                    logger.debug("No parser for: %s — skipping", filename)
                    db.upsert_document(
                        file_id=file_id,
                        extracted_text="",
                        status="SKIPPED",
                        parser_name="none",
                    )
                    result.skipped_no_parser += 1
                    continue

                # ── Extract ───────────────────────────────────────────────────
                try:
                    raw_text = parser.extract_text(file_path)
                except Exception as exc:  # noqa: BLE001
                    logger.error(
                        "Parser failed on %r: %s", file_path, exc
                    )
                    db.upsert_document(
                        file_id=file_id,
                        extracted_text="",
                        status="FAILED",
                        parser_name=parser.name,
                    )
                    result.failed += 1
                    continue

                # ── Normalize ─────────────────────────────────────────────────
                clean_text = normalize(raw_text)

                if not clean_text:
                    logger.debug("Empty extraction: %s", filename)
                    db.upsert_document(
                        file_id=file_id,
                        extracted_text="",
                        status="EMPTY",
                        parser_name=parser.name,
                    )
                    result.empty += 1
                    continue

                # ── Persist ───────────────────────────────────────────────────
                db.upsert_document(
                    file_id=file_id,
                    extracted_text=clean_text,
                    status="OK",
                    parser_name=parser.name,
                )
                result.parsed_ok += 1
                logger.info(
                    "Parsed [%s]: %s  (%d chars)",
                    parser.name, filename, len(clean_text),
                )

                # Progress heartbeat every 100 files
                if (result.parsed_ok + result.failed) % 100 == 0:
                    logger.info(
                        "Progress: OK=%d  FAILED=%d  SKIPPED=%d",
                        result.parsed_ok, result.failed, result.skipped_no_parser,
                    )

        finally:
            if self._db is None:
                db.close()

        result.elapsed_seconds = time.perf_counter() - start

        logger.info("=" * 60)
        logger.info("Parser run complete in %.2fs", result.elapsed_seconds)
        logger.info(
            "  OK=%d | EMPTY=%d | FAILED=%d | NO-PARSER=%d",
            result.parsed_ok, result.empty, result.failed, result.skipped_no_parser,
        )
        logger.info("=" * 60)

        return result

    # ─────────────────────────────────────────────────────────────────────────
    # Reporting helpers
    # ─────────────────────────────────────────────────────────────────────────

    def get_document_stats(self) -> dict[str, Any]:
        """Return aggregated statistics about the documents table."""
        db = self._db or DBManager()
        try:
            return db.document_stats()
        finally:
            if self._db is None:
                db.close()

    def search(self, keyword: str, limit: int = 20) -> list[dict[str, Any]]:
        """Basic keyword search across extracted text (SQL LIKE)."""
        db = self._db or DBManager()
        try:
            return db.search_text(keyword, limit=limit)
        finally:
            if self._db is None:
                db.close()
