import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("approval", Path(__file__).parents[1] / "scripts" / "publishing_approval.py")
approval = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(approval)

class ApprovalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.quality_path = self.root / "quality.json"
        self.checklist_path = self.root / "checklist.json"
        self.ledger = self.root / "approvals.jsonl"
        self.quality = {
            "mode": "READ_ONLY_STRUCTURAL_INSPECTION",
            "results": [{
                "path": "book.epub", "sha256": "a" * 64,
                "status": "STRUCTURE_CHECKED", "issues": []
            }]
        }
        self.checklist = {key: True for key in approval.GATES}
        self.write_inputs()
    def tearDown(self):
        self.temp.cleanup()
    def write_inputs(self):
        self.quality_path.write_text(json.dumps(self.quality), encoding="utf-8")
        self.checklist_path.write_text(json.dumps(self.checklist), encoding="utf-8")
    def args(self, **extra):
        values = dict(product="my-ebook", quality_report=str(self.quality_path),
                      checklist=str(self.checklist_path), confirm="APPROVE my-ebook",
                      acknowledge_warnings=False, accept_limited_check=False,
                      ledger=str(self.ledger))
        values.update(extra)
        return type("Args", (), values)()
    def test_complete_owner_approval_is_recorded_without_publishing(self):
        self.assertEqual(approval.approve(self.args()), 0)
        record = json.loads(self.ledger.read_text().strip())
        self.assertEqual(record["event"], "OWNER_APPROVED_FOR_RELEASE_LOCAL_ONLY")
        self.assertFalse(record["publishing_performed"])
        self.assertEqual(record["quality_report_sha256"], approval.sha256_file(self.quality_path))
    def test_incomplete_checklist_is_blocked(self):
        self.checklist["rights"] = False
        self.write_inputs()
        with self.assertRaises(approval.ApprovalError):
            approval.approve(self.args())
        self.assertFalse(self.ledger.exists())
    def test_quality_errors_are_blocked(self):
        self.quality["results"][0]["status"] = "REVIEW_REQUIRED"
        self.write_inputs()
        with self.assertRaises(approval.ApprovalError):
            approval.approve(self.args())
    def test_warning_requires_explicit_acknowledgement(self):
        self.quality["results"][0]["issues"] = [{"severity": "warning", "code": "WARN"}]
        self.write_inputs()
        with self.assertRaises(approval.ApprovalError):
            approval.approve(self.args())
        self.assertEqual(approval.approve(self.args(acknowledge_warnings=True)), 0)
    def test_limited_check_requires_explicit_acceptance(self):
        self.quality["results"][0]["status"] = "LIMITED_CHECK"
        self.write_inputs()
        with self.assertRaises(approval.ApprovalError):
            approval.approve(self.args())
        self.assertEqual(approval.approve(self.args(accept_limited_check=True)), 0)
    def test_exact_confirmation_is_required(self):
        with self.assertRaises(approval.ApprovalError):
            approval.approve(self.args(confirm="yes"))
    def test_unrecognized_report_is_blocked(self):
        self.quality["mode"] = "OTHER"
        self.write_inputs()
        with self.assertRaises(approval.ApprovalError):
            approval.approve(self.args())
    def test_invalid_product_slug_is_blocked(self):
        with self.assertRaises(approval.ApprovalError):
            approval.approve(self.args(product="../book", confirm="APPROVE ../book"))

if __name__ == "__main__":
    unittest.main()
