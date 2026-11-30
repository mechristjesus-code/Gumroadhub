# Creator Hub v3.3 — Publishing Approval Center

A local owner-controlled approval ledger. It turns a read-only v3.1 structural report plus the v2.7 seven-point owner checklist into a durable local approval event. It does **not** publish, upload, email, call Gumroad, or change an ebook.

## 1. Run the quality inspector first

```sh
python scripts/ebook_quality_inspector.py "/path/to/book.epub" --json-out "./reports/book-quality.json"
```

Use a new report path each time; the inspector refuses to overwrite an existing report.

## 2. Prepare the owner checklist

Create a JSON file such as `./reports/my-ebook-checklist.json` with all seven checks explicitly set to true:

```json
{
  "manuscript": true,
  "metadata": true,
  "cover": true,
  "format": true,
  "links": true,
  "rights": true,
  "pricing": true
}
```

These are owner attestations, not automated checks. Review manuscript, metadata, cover, formats, links/TOC, rights/sources/permissions, and pricing yourself.

## 3. Record explicit approval

```sh
python scripts/publishing_approval.py approve \
  --product my-ebook \
  --quality-report "./reports/book-quality.json" \
  --checklist "./reports/my-ebook-checklist.json" \
  --confirm "APPROVE my-ebook"
```

The exact confirmation phrase is required. Any structural errors block approval. Warnings require `--acknowledge-warnings` after manual review. Limited parser checks require `--accept-limited-check` after supplemental manual verification. Do not use either flag without actually performing that review.

Default local ledger: `data/release_approvals.jsonl`. Use `--ledger /path/to/file.jsonl` to choose another location. Existing records are appended; this tool has no edit/delete command.

## 4. View history

```sh
python scripts/publishing_approval.py history
python test/test_publishing_approval.py
```

## Safety boundary

- Local-only, owner-invoked, standard-library Python.
- Reads a quality report and checklist; fingerprints the report with SHA-256.
- Records product slug, UTC timestamp, checklist attestations, and whether warnings/limited checks were accepted.
- Does not modify source ebooks or quality reports.
- Does not publish, upload, email, access accounts, call APIs, or make network requests.
- A local approval record is not a legal clearance, accounting certification, platform acceptance, or proof of authorship.
- Publishing remains a separate action requiring a separate owner decision and workflow.
