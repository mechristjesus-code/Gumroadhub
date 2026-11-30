# Creator Hub v2.9 — Ebook Library Intelligence

This release adds a second-stage analyzer for the JSON manifest produced by `scripts/ebook_readonly_audit.py`.

## Findings
- Duplicate content groups by SHA-256.
- Case-insensitive filename collision groups.
- Unsupported or unknown extensions.
- Empty files, weak placeholder filenames, skipped hash-size limits, and audit errors.
- Format counts and a summary of flagged files.

## Safe workflow
1. Run the existing read-only audit against a library directory.
2. Save its manifest to a new path.
3. Run the intelligence analyzer against that manifest.
4. Review the JSON report. Decide manually what to rename, replace, or remove.

The analyzer reads only the manifest, not ebook contents. It never deletes, renames, moves, or edits source files. Duplicate detection is based on matching SHA-256 values. Filename and format flags are suggestions and require human review.

## Termux
```sh
python scripts/ebook_readonly_audit.py "$HOME/Ebooks" --output "$HOME/ebook-inventory.json"
python scripts/ebook_catalog_intelligence.py "$HOME/ebook-inventory.json" --output "$HOME/ebook-quality-report.json"
python -m unittest test/test_ebook_catalog_intelligence.py
```

Both output commands refuse to overwrite an existing report. Keep manifests private: paths and filenames can reveal personal information.
