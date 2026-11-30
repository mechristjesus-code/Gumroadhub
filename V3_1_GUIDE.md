# Creator Hub v3.1 — Ebook Quality Inspector

A read-only structural checker for PDF and EPUB files, designed for local/Termux workflows.

## Run

```sh
python scripts/ebook_quality_inspector.py "/path/to/book.epub"
python scripts/ebook_quality_inspector.py "/path/to/book.pdf" --json-out "./reports/book-quality.json"
python test/test_ebook_quality_inspector.py
```

The JSON report is created exclusively with restrictive local file permissions. If the report path already exists, the command refuses to overwrite it. A non-zero exit status indicates at least one structural error.

## Checks

- File existence, zero-byte files, SHA-256 integrity fingerprint, and format.
- EPUB ZIP integrity, required mimetype/container/package documents, title/creator/language metadata, manifest targets, and spine references.
- PDF signature and, when optional `pypdf` is installed, strict parsing, page count, encryption status, and title/author metadata.
- Per-file issue list, severity, and a transparent heuristic score.

## Optional PDF parser

PDF structural parsing uses the optional `pypdf` package. The tool never installs dependencies automatically. On Termux, install only if desired:

```sh
python -m pip install pypdf
```

Without it, the report clearly marks PDF parser availability as informational and performs only signature/hash checks.

## Safety and limitations

- Input files are opened read-only. No ebook text is extracted or judged.
- No source file is edited, repaired, renamed, moved, or deleted.
- The score is a triage heuristic, not a certification or content-quality rating.
- External hyperlinks are not fetched; this tool checks local EPUB manifest targets only.
- No publishing, Gumroad API, network upload, email, or automatic repair.
- A clean report is not legal, accessibility, editorial, or owner release approval.
