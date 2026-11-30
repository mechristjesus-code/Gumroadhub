# Creator Hub v3.4 — Local Creator Dashboard

A standalone, phone-friendly HTML dashboard for viewing three local exports together.

## Open on Android / Termux

From the repository root:

```sh
termux-open dashboard/creator_dashboard.html
```

If `termux-open` is unavailable, open the HTML file with your Android file manager/browser. No server or package installation is required.

## Load your files

1. **Quality:** choose a JSON report created by `scripts/ebook_quality_inspector.py --json-out ...`.
2. **Sales:** choose a CSV created by `python scripts/sales_intelligence.py export --csv ./sales-export.csv`.
3. **Approvals:** choose the local `data/release_approvals.jsonl` created by v3.3.

The dashboard validates expected formats, displays ebook structural issues, groups sales totals by currency, and shows recent local approval records. It never adds different currencies together. It does not change any source file or ledger.

## Privacy and limits

- Standalone HTML, CSS, and JavaScript; no third-party dependencies.
- No network requests, API calls, cookies, analytics, browser storage, or background sync.
- Files are read only after you select them. Data stays in page memory and can be cleared with **Clear dashboard data** or by closing the page.
- No file upload, publishing, Gumroad account connection, email, or automatic changes.
- Sales figures are based on manually entered ledger exports and fee estimates.
- Approval records are local records only, not legal clearance, proof of rights, or platform approval.
- This dashboard is a read-only view; it does not create or grant approvals.

## Test

```sh
python test/test_creator_dashboard.py
```
