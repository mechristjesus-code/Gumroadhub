import re
import unittest
from pathlib import Path

DASHBOARD = Path(__file__).parents[1] / "dashboard" / "creator_dashboard.html"
SOURCE = DASHBOARD.read_text(encoding="utf-8")

class DashboardSafetyTests(unittest.TestCase):
    def test_dashboard_is_standalone_and_mobile_friendly(self):
        self.assertIn('name="viewport"', SOURCE)
        self.assertIn("Local Creator Dashboard", SOURCE)
        self.assertIn("max-width:1100px", SOURCE)
    def test_three_local_imports_are_present(self):
        for element_id in ("qualityFile", "salesFile", "approvalFile"):
            self.assertIn('id="' + element_id + '"', SOURCE)
    def test_no_external_scripts_or_stylesheets(self):
        self.assertNotRegex(SOURCE, r'<script[^>]+src\\s*=')
        self.assertNotRegex(SOURCE, r'<link[^>]+href=["\']https?://')
        self.assertNotRegex(SOURCE, r'@import\\s+url')
    def test_no_network_or_persistent_browser_storage(self):
        for forbidden in ("fetch(", "XMLHttpRequest", "WebSocket(", "localStorage", "sessionStorage", "sendBeacon(", "indexedDB"):
            self.assertNotIn(forbidden, SOURCE)
    def test_file_data_uses_text_content_not_html_injection(self):
        self.assertIn("e.textContent=String(text??'')", SOURCE)
        self.assertIn("file.text()", SOURCE)
        self.assertNotIn("innerHTML", SOURCE)
    def test_sales_are_grouped_by_currency(self):
        self.assertIn("groups[c]", SOURCE)
        self.assertIn("different currencies are never combined", SOURCE)
        self.assertIn("gross_minor", SOURCE)
        self.assertIn("net_minor", SOURCE)
    def test_clear_control_resets_memory_and_inputs(self):
        self.assertIn("Dashboard data cleared from page memory.", SOURCE)
        self.assertIn("qualityData=salesData=approvalData=null", SOURCE)
    def test_approval_dashboard_only_accepts_local_approval_events(self):
        self.assertIn("OWNER_APPROVED_FOR_RELEASE_LOCAL_ONLY", SOURCE)
        self.assertIn("not legal clearance or platform authorization", SOURCE)

if __name__ == "__main__":
    unittest.main()
