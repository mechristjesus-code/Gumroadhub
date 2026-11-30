import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "scripts" / "ebook_production_workspace.py"
SPEC = importlib.util.spec_from_file_location("production_workspace", SCRIPT)
workspace = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(workspace)

class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.old = Path.cwd()
        os.chdir(self.root)
        self.args = lambda **kw: type("Args", (), {"workspace": "workspace", **kw})()
        workspace.init_project(self.args(project="book-one", title="Book One", notes="Draft"))
        self.folder = self.root / "workspace/projects/book-one"

    def tearDown(self):
        os.chdir(self.old)
        self.temp.cleanup()

    def test_project_is_created_without_overwrite(self):
        original = (self.folder / "project.json").read_text()
        with self.assertRaises(FileExistsError):
            workspace.init_project(self.args(project="book-one", title="Changed"))
        self.assertEqual((self.folder / "project.json").read_text(), original)

    def test_rejects_traversal_slug(self):
        with self.assertRaises(workspace.WorkspaceError):
            workspace.init_project(self.args(project="../escape", title="Bad"))

    def test_register_and_snapshot_detects_modified_source(self):
        source = self.root / "manuscript.txt"
        source.write_text("original", encoding="utf-8")
        args = self.args(project="book-one", path="manuscript.txt", label="Manuscript")
        before = source.read_bytes()
        workspace.add_artifact(args)
        self.assertEqual(source.read_bytes(), before)
        self.assertEqual(workspace.snapshot(self.args(project="book-one")), 0)
        source.write_text("changed", encoding="utf-8")
        self.assertEqual(workspace.snapshot(self.args(project="book-one")), 2)
        self.assertEqual(source.read_text(), "changed")

    def test_rejects_artifact_outside_root(self):
        outside = self.root.parent / "outside-workspace-test.txt"
        outside.write_text("x", encoding="utf-8")
        try:
            with self.assertRaises(workspace.WorkspaceError):
                workspace.resolve_artifact(self.root, str(outside))
        finally:
            outside.unlink()

    def test_rejects_duplicate_artifact_path(self):
        (self.root / "cover.txt").write_text("cover")
        args = self.args(project="book-one", path="cover.txt", label="")
        workspace.add_artifact(args)
        with self.assertRaises(workspace.WorkspaceError):
            workspace.add_artifact(args)

    def test_status_change_is_recorded(self):
        args = self.args(project="book-one", status="IN_PROGRESS")
        self.assertEqual(workspace.set_status(args), 0)
        manifest = workspace.read_manifest(self.folder)
        self.assertEqual(manifest["status"], "IN_PROGRESS")
        events = (self.folder / "events.jsonl").read_text().splitlines()
        self.assertEqual(json.loads(events[-1])["event"], "STATUS_CHANGED")

    def test_snapshot_is_exclusive_and_append_only(self):
        self.assertEqual(workspace.snapshot(self.args(project="book-one")), 0)
        snapshots = list((self.folder / "snapshots").glob("*.json"))
        self.assertEqual(len(snapshots), 1)
        self.assertFalse(json.loads(snapshots[0].read_text())["source_files_modified"])

if __name__ == "__main__":
    unittest.main()
