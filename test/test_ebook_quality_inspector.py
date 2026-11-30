import importlib.util
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("inspector", Path(__file__).parents[1] / "scripts" / "ebook_quality_inspector.py")
inspector = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(inspector)

def make_epub(path, broken=False):
    container = b'''<?xml version="1.0"?><container><rootfiles><rootfile full-path="OEBPS/book.opf"/></rootfiles></container>'''
    manifest_href = "missing.xhtml" if broken else "chapter.xhtml"
    opf = ('''<package xmlns="http://www.idpf.org/2007/opf"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>Sample</dc:title><dc:creator>Author</dc:creator><dc:language>en</dc:language></metadata><manifest><item id="c" href="''' + manifest_href + '''" media-type="application/xhtml+xml"/></manifest><spine><itemref idref="c"/></spine></package>''').encode()
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", container)
        z.writestr("OEBPS/book.opf", opf)
        if not broken:
            z.writestr("OEBPS/chapter.xhtml", "<html/>")

class InspectorTests(unittest.TestCase):
    def test_valid_epub_has_hash_and_metadata(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "book.epub"; make_epub(p)
            r = inspector.inspect_file(p)
            self.assertEqual(r["metadata"]["title"], "Sample")
            self.assertEqual(len(r["sha256"]), 64)
            self.assertFalse(any(i["severity"] == "error" for i in r["issues"]))

    def test_missing_manifest_target_is_error(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "book.epub"; make_epub(p, True)
            r = inspector.inspect_file(p)
            self.assertIn("EPUB_MANIFEST_TARGET_MISSING", [i["code"] for i in r["issues"]])

    def test_invalid_zip_is_reported(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.epub"; p.write_bytes(b"not a zip")
            r = inspector.inspect_file(p)
            self.assertIn("EPUB_UNREADABLE", [i["code"] for i in r["issues"]])

    def test_empty_file_and_no_overwrite_report(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "empty.epub"; p.write_bytes(b"")
            r = inspector.inspect_file(p)
            self.assertIn("FILE_EMPTY", [i["code"] for i in r["issues"]])
            report = Path(d) / "report.json"
            inspector.write_report({"ok": True}, report)
            with self.assertRaises(FileExistsError):
                inspector.write_report({"ok": False}, report)
            self.assertTrue(json.loads(report.read_text())["ok"])

    def test_missing_file_is_reported(self):
        with tempfile.TemporaryDirectory() as d:
            r = inspector.inspect_file(Path(d) / "absent.pdf")
            self.assertIn("FILE_NOT_FOUND", [i["code"] for i in r["issues"]])

if __name__ == "__main__":
    unittest.main()
