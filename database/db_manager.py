"""
AskMyLaptop AI — Database Manager
Manages the local SQLite store (database/assistant.db).

Responsibilities:
  - Create schema on first run
  - Upsert file metadata records (INSERT OR REPLACE)
  - Basic query helpers for reporting
"""

from __future__ import annotations

import os
import sqlite3
from typing import Any, Iterator

from logs.logger import get_logger

logger = get_logger(__name__)

# ── Default DB path (relative to project root) ────────────────────────────────
_DB_DIR = os.path.join(os.path.dirname(__file__))
DEFAULT_DB_PATH = os.path.join(_DB_DIR, "assistant.db")

# ── DDL ───────────────────────────────────────────────────────────────────────
_CREATE_FILES_TABLE = """
CREATE TABLE IF NOT EXISTS files (
    id                INTEGER  PRIMARY KEY AUTOINCREMENT,
    filename          TEXT     NOT NULL,
    extension         TEXT     NOT NULL,
    absolute_path     TEXT     NOT NULL UNIQUE,
    size_bytes        INTEGER  NOT NULL DEFAULT 0,
    created_time      TEXT,
    modified_time     TEXT,
    parent_directory  TEXT,
    indexed_at        TEXT     NOT NULL DEFAULT (datetime('now', 'utc'))
);
"""

_CREATE_INDEX_PATH = """
CREATE INDEX IF NOT EXISTS idx_files_absolute_path
ON files (absolute_path);
"""

_CREATE_INDEX_EXT = """
CREATE INDEX IF NOT EXISTS idx_files_extension
ON files (extension);
"""


class DBManager:
    """
    Thin wrapper around sqlite3 for AskMyLaptop's metadata store.

    Usage:
        db = DBManager()
        db.upsert_file(metadata_dict)
        db.close()

    Or use as a context manager:
        with DBManager() as db:
            db.upsert_file(metadata_dict)
    """

    def __init__(self, db_path: str = DEFAULT_DB_PATH) -> None:
        self.db_path = db_path
        self._conn: sqlite3.Connection | None = None
        self._connect()
        self._create_schema()

    # ─────────────────────────────────────────────────────────────────────────
    # Connection management
    # ─────────────────────────────────────────────────────────────────────────

    def _connect(self) -> None:
        parent_dir = os.path.dirname(self.db_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        # Enable WAL mode for better concurrent performance
        self._conn.execute("PRAGMA journal_mode=WAL;")
        self._conn.execute("PRAGMA synchronous=NORMAL;")
        logger.debug("Connected to SQLite: %s", self.db_path)

    def _create_schema(self) -> None:
        assert self._conn is not None
        with self._conn:
            self._conn.execute(_CREATE_FILES_TABLE)
            self._conn.execute(_CREATE_INDEX_PATH)
            self._conn.execute(_CREATE_INDEX_EXT)
        logger.debug("Schema initialised (tables + indexes ready).")

    def close(self) -> None:
        if self._conn:
            self._conn.close()
            self._conn = None
            logger.debug("SQLite connection closed.")

    def __enter__(self) -> "DBManager":
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()

    # ─────────────────────────────────────────────────────────────────────────
    # Write operations
    # ─────────────────────────────────────────────────────────────────────────

    def upsert_file(self, meta: dict[str, Any]) -> str:
        """
        Insert a new file record, or update an existing one by absolute_path.

        Args:
            meta: A FileMetadata dict from scanner/metadata.py

        Returns:
            "inserted" or "updated"
        """
        assert self._conn is not None

        # Check whether the row already exists
        existing = self._conn.execute(
            "SELECT id FROM files WHERE absolute_path = ?",
            (meta["absolute_path"],),
        ).fetchone()

        if existing:
            self._conn.execute(
                """
                UPDATE files SET
                    filename         = ?,
                    extension        = ?,
                    size_bytes       = ?,
                    created_time     = ?,
                    modified_time    = ?,
                    parent_directory = ?,
                    indexed_at       = datetime('now', 'utc')
                WHERE absolute_path = ?
                """,
                (
                    meta["filename"],
                    meta["extension"],
                    meta["size_bytes"],
                    meta["created_time"],
                    meta["modified_time"],
                    meta["parent_directory"],
                    meta["absolute_path"],
                ),
            )
            self._conn.commit()
            return "updated"
        else:
            self._conn.execute(
                """
                INSERT INTO files
                    (filename, extension, absolute_path, size_bytes,
                     created_time, modified_time, parent_directory)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    meta["filename"],
                    meta["extension"],
                    meta["absolute_path"],
                    meta["size_bytes"],
                    meta["created_time"],
                    meta["modified_time"],
                    meta["parent_directory"],
                ),
            )
            self._conn.commit()
            return "inserted"

    def delete_file(self, absolute_path: str) -> bool:
        """Remove a file record by its absolute path. Returns True if deleted."""
        assert self._conn is not None
        cursor = self._conn.execute(
            "DELETE FROM files WHERE absolute_path = ?", (absolute_path,)
        )
        self._conn.commit()
        return cursor.rowcount > 0

    # ─────────────────────────────────────────────────────────────────────────
    # Read / query helpers
    # ─────────────────────────────────────────────────────────────────────────

    def count_files(self) -> int:
        """Return total number of indexed files."""
        assert self._conn is not None
        row = self._conn.execute("SELECT COUNT(*) FROM files").fetchone()
        return row[0] if row else 0

    def count_by_extension(self) -> list[dict[str, Any]]:
        """Return a list of {extension, count} sorted by count DESC."""
        assert self._conn is not None
        rows = self._conn.execute(
            """
            SELECT extension, COUNT(*) AS count
            FROM files
            GROUP BY extension
            ORDER BY count DESC
            """
        ).fetchall()
        return [dict(r) for r in rows]

    def find_by_filename(self, name: str) -> list[dict[str, Any]]:
        """Case-insensitive search by filename (supports partial match)."""
        assert self._conn is not None
        rows = self._conn.execute(
            "SELECT * FROM files WHERE LOWER(filename) LIKE ?",
            (f"%{name.lower()}%",),
        ).fetchall()
        return [dict(r) for r in rows]

    def find_by_extension(self, ext: str) -> list[dict[str, Any]]:
        """Return all files with the given extension (e.g. '.pdf')."""
        assert self._conn is not None
        rows = self._conn.execute(
            "SELECT * FROM files WHERE extension = ?",
            (ext.lower() if ext.startswith(".") else f".{ext.lower()}",),
        ).fetchall()
        return [dict(r) for r in rows]

    def all_files(self) -> Iterator[dict[str, Any]]:
        """Yield every indexed file record one at a time (memory-efficient)."""
        assert self._conn is not None
        cursor = self._conn.execute("SELECT * FROM files ORDER BY absolute_path")
        for row in cursor:
            yield dict(row)

    def get_summary(self) -> dict[str, Any]:
        """Return a high-level summary of the indexed file collection."""
        assert self._conn is not None
        total = self.count_files()
        by_ext = self.count_by_extension()
        total_size = self._conn.execute(
            "SELECT COALESCE(SUM(size_bytes), 0) FROM files"
        ).fetchone()[0]
        return {
            "total_files": total,
            "total_size_bytes": total_size,
            "by_extension": by_ext,
        }
