# Creator Hub v3.5 — Local Ebook Production Workspace

A Termux-friendly, Python-standard-library workspace for tracking ebook production without editing manuscripts or publishing.

## Quick start

From the repository root:

```sh
python scripts/ebook_production_workspace.py init --project my-ebook --title "My Ebook"
python scripts/ebook_production_workspace.py list
python scripts/ebook_production_workspace.py show --project my-ebook
python scripts/ebook_production_workspace.py status --project my-ebook --status IN_PROGRESS
```

## Register existing files and create a snapshot

Artifact paths must resolve to regular files inside the current working directory. Registering records a relative path and SHA-256 fingerprint; it does not copy, rename, edit, or delete the file.

```sh
python scripts/ebook_production_workspace.py add-artifact --project my-ebook --path ebooks/my-ebook.pdf --label "Release PDF"
python scripts/ebook_production_workspace.py snapshot --project my-ebook
```

A snapshot records project status, artifact paths, current SHA-256 values, and whether each file still matches its registered fingerprint. If a file changes, snapshot exits with status 2 and records the mismatch. Snapshot JSON files are created exclusively and never overwritten.

## Local data layout

Default workspace: `data/production_workspace/`

- `projects/<project-id>/project.json` — current project metadata and artifact registry
- `projects/<project-id>/events.jsonl` — append-only activity events
- `projects/<project-id>/snapshots/*.json` — immutable fingerprint snapshots

Project IDs are restricted to safe lowercase slugs. Project creation refuses existing IDs. The workspace does not read manuscript contents beyond hashing the selected file.

## Safety and limits

- Python standard library only; no network, APIs, telemetry, or cloud sync.
- Source ebooks and manuscripts are never modified by this tool.
- Artifact paths outside the current working directory and symlink artifacts are rejected.
- The tool stores metadata and hashes, not file backups. A matching hash indicates byte-for-byte consistency with the registered artifact, not editorial quality or rights clearance.
- Status changes are local workflow metadata, not publishing approval.
- No Gumroad login, uploads, sales, email, or automatic publishing.
- Use separate versioned filenames for revised artifacts; duplicate registered paths are rejected.

## Tests

```sh
python test/test_ebook_production_workspace.py
```
