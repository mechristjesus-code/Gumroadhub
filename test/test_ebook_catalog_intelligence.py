import importlib.util
import tempfile
import unittest
from pathlib import Path
spec = importlib.util.spec_from_file_location("catalog_intelligence", Path(__file__).parents[1] / "scripts" / "ebook_catalog_intelligence.py")
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

class CatalogIntelligenceTests(unittest.TestCase):
    def test_detects_duplicate_content_without_mutating_input(self):
        source = {"schema": 1, "files": [
            {"path":"a/book.pdf","name":"book.pdf","extension":".pdf","size_bytes":10,"sha256":"abc","audit_status":"HASHED_READ_ONLY"},
            {"path":"b/copy.pdf","name":"copy.pdf","extension":".pdf","size_bytes":10,"sha256":"abc","audit_status":"HASHED_READ_ONLY"}]}
        before = repr(source)
        result = mod.analyze(source)
        self.assertEqual(result["summary"]["duplicate_content_groups"], 1)
        self.assertEqual(repr(source), before)
        self.assertEqual(len(result["duplicate_content_groups"][0]["paths"]), 2)

    def test_flags_unknown_format_empty_file_and_placeholder_name(self):
        result = mod.analyze({"schema":1,"files":[{"path":"Untitled.xyz","name":"Untitled.xyz","extension":".xyz","size_bytes":0}]})
        flags = result["items"][0]["flags"]
        self.assertIn("UNSUPPORTED_OR_UNKNOWN_FORMAT", flags)
        self.assertIn("EMPTY_FILE", flags)
        self.assertIn("WEAK_FILENAME_METADATA", flags)

    def test_case_insensitive_filename_collisions(self):
        result = mod.analyze({"schema":1,"files":[{"path":"A/Book.PDF","name":"Book.PDF","extension":".pdf"},{"path":"B/book.pdf","name":"book.pdf","extension":".pdf"}]})
        self.assertEqual(result["summary"]["filename_collision_groups"], 1)

    def test_rejects_invalid_manifest(self):
        with self.assertRaises(ValueError): mod.analyze({"schema":2,"files":[]})

if __name__ == "__main__": unittest.main()
