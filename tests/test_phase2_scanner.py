"""
Phase 2 unit tests — scanner module
Tests run without touching the real filesystem or a real SQLite DB.
"""

from __future__ import annotations

import os
import tempfile
import unittest

# ─────────────────────────────────────────────────────────────────────────────
# Filters
# ─────────────────────────────────────────────────────────────────────────────

from scanner.filters import should_skip_directory, should_skip_file


class TestFilters(unittest.TestCase):

    def test_skip_pycache(self):
        self.assertTrue(should_skip_directory("__pycache__"))

    def test_skip_git(self):
        self.assertTrue(should_skip_directory(".git"))

    def test_skip_node_modules(self):
        self.assertTrue(should_skip_directory("node_modules"))

    def test_skip_hidden_dir(self):
        self.assertTrue(should_skip_directory(".hidden"))

    def test_keep_documents_dir(self):
        self.assertFalse(should_skip_directory("Documents"))

    def test_skip_pyc_file(self):
        self.assertTrue(should_skip_file("something.pyc"))

    def test_skip_tmp_file(self):
        self.assertTrue(should_skip_file("data.tmp"))

    def test_skip_ds_store(self):
        self.assertTrue(should_skip_file(".DS_Store"))

    def test_keep_pdf(self):
        self.assertFalse(should_skip_file("resume.pdf"))

    def test_keep_python_source(self):
        self.assertFalse(should_skip_file("app.py"))

    def test_keep_markdown(self):
        self.assertFalse(should_skip_file("README.md"))


# ─────────────────────────────────────────────────────────────────────────────
# Metadata
# ─────────────────────────────────────────────────────────────────────────────

from scanner.metadata import extract_metadata


class TestMetadata(unittest.TestCase):

    def setUp(self):
        # Create a real temp file to stat
        self.tmp = tempfile.NamedTemporaryFile(
            suffix=".pdf", delete=False
        )
        self.tmp.write(b"fake pdf content")
        self.tmp.flush()
        self.tmp.close()

    def tearDown(self):
        try:
            os.unlink(self.tmp.name)
        except OSError:
            pass

    def test_returns_dict(self):
        meta = extract_metadata(self.tmp.name)
        self.assertIsNotNone(meta)

    def test_extension_lowercase(self):
        meta = extract_metadata(self.tmp.name)
        self.assertEqual(meta["extension"], ".pdf")

    def test_absolute_path_normalised(self):
        meta = extract_metadata(self.tmp.name)
        self.assertEqual(meta["absolute_path"], os.path.normpath(self.tmp.name))

    def test_size_bytes_positive(self):
        meta = extract_metadata(self.tmp.name)
        self.assertGreater(meta["size_bytes"], 0)

    def test_nonexistent_file_returns_none(self):
        meta = extract_metadata("/this/path/does/not/exist.pdf")
        self.assertIsNone(meta)


# ─────────────────────────────────────────────────────────────────────────────
# Scanner (walk_directory)
# ─────────────────────────────────────────────────────────────────────────────

from scanner.scanner import walk_directory


class TestWalkDirectory(unittest.TestCase):

    def setUp(self):
        # Build a tiny temp directory tree
        self.root = tempfile.mkdtemp()
        # Allowed files
        open(os.path.join(self.root, "file_a.txt"), "w").close()
        open(os.path.join(self.root, "file_b.pdf"), "w").close()
        # Subdir with one file
        subdir = os.path.join(self.root, "subdir")
        os.makedirs(subdir, exist_ok=True)
        open(os.path.join(subdir, "nested.py"), "w").close()
        # Skipped directory
        pycache = os.path.join(self.root, "__pycache__")
        os.makedirs(pycache, exist_ok=True)
        open(os.path.join(pycache, "hidden.pyc"), "w").close()
        # Skipped file
        open(os.path.join(self.root, "bad.pyc"), "w").close()

    def tearDown(self):
        import shutil
        shutil.rmtree(self.root, ignore_errors=True)

    def test_discovers_allowed_files(self):
        found = set(walk_directory(self.root))
        names = {os.path.basename(p) for p in found}
        self.assertIn("file_a.txt", names)
        self.assertIn("file_b.pdf", names)
        self.assertIn("nested.py", names)

    def test_skips_pyc_files(self):
        found = set(walk_directory(self.root))
        names = {os.path.basename(p) for p in found}
        self.assertNotIn("bad.pyc", names)

    def test_skips_pycache_directory(self):
        found = set(walk_directory(self.root))
        names = {os.path.basename(p) for p in found}
        self.assertNotIn("hidden.pyc", names)

    def test_nonexistent_root_yields_nothing(self):
        found = list(walk_directory("/this/does/not/exist"))
        self.assertEqual(found, [])


# ─────────────────────────────────────────────────────────────────────────────
# DBManager
# ─────────────────────────────────────────────────────────────────────────────

from database.db_manager import DBManager


class TestDBManager(unittest.TestCase):

    def setUp(self):
        # Use an in-memory SQLite database for isolation
        self.db = DBManager(db_path=":memory:")

    def tearDown(self):
        self.db.close()

    def _sample_meta(self, path: str = "/fake/resume.pdf") -> dict:
        return {
            "filename": os.path.basename(path),
            "extension": os.path.splitext(path)[1].lower(),
            "absolute_path": path,
            "size_bytes": 12345,
            "created_time": "2024-01-01T00:00:00+00:00",
            "modified_time": "2024-06-01T00:00:00+00:00",
            "parent_directory": "fake",
        }

    def test_upsert_insert(self):
        action = self.db.upsert_file(self._sample_meta())
        self.assertEqual(action, "inserted")

    def test_upsert_update_on_duplicate(self):
        meta = self._sample_meta()
        self.db.upsert_file(meta)
        meta["size_bytes"] = 99999
        action = self.db.upsert_file(meta)
        self.assertEqual(action, "updated")

    def test_count_files(self):
        self.db.upsert_file(self._sample_meta("/a/file1.pdf"))
        self.db.upsert_file(self._sample_meta("/a/file2.pdf"))
        self.assertEqual(self.db.count_files(), 2)

    def test_find_by_filename(self):
        self.db.upsert_file(self._sample_meta("/docs/resume.pdf"))
        results = self.db.find_by_filename("resume")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["filename"], "resume.pdf")

    def test_find_by_extension(self):
        self.db.upsert_file(self._sample_meta("/docs/a.pdf"))
        self.db.upsert_file(self._sample_meta("/docs/b.pdf"))
        self.db.upsert_file(self._sample_meta("/code/c.py"))
        pdfs = self.db.find_by_extension(".pdf")
        self.assertEqual(len(pdfs), 2)

    def test_summary(self):
        self.db.upsert_file(self._sample_meta("/a.pdf"))
        summary = self.db.get_summary()
        self.assertEqual(summary["total_files"], 1)
        self.assertGreater(summary["total_size_bytes"], 0)

    def test_delete_file(self):
        path = "/docs/remove_me.txt"
        self.db.upsert_file(self._sample_meta(path))
        self.assertEqual(self.db.count_files(), 1)
        deleted = self.db.delete_file(path)
        self.assertTrue(deleted)
        self.assertEqual(self.db.count_files(), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
