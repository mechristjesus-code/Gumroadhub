# Creator Hub v2.8 — Release Quality Report

## New features
The dashboard now summarizes the seven-point v2.7 release checklist across every ebook in the production pipeline.

For each ebook it displays:
- Current production stage.
- Completed checklist count out of seven.
- Missing QA items.
- Whether all checklist items are complete and the item is ready for owner review.

It also displays overall completion totals and supports local CSV and JSON report export.

## Important distinctions
- This is a read-only report; it does not write to IndexedDB.
- A complete checklist means ready for owner review only. It does not grant approval or publish.
- CSV values are quoted and formula-leading characters are prefixed to reduce spreadsheet formula injection risk.
- Exported reports contain product names and IDs; review them before sharing.

## Use
Open the v2.8 dashboard from the existing localhost Termux launcher. Refresh the report after changing checklist items. Export CSV for spreadsheet review or JSON for structured archiving.

## Tests
Run `node --test test/v2-8-release-report.test.js`.
