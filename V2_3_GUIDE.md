# Creator Hub v2.3 — Intelligent Ebook Operations

## Additions
- Read-only ebook audit utility: enumerates regular files, records metadata and SHA-256 hashes; does not rename, move, delete, edit or upload originals. Symlink directories are not followed. Files above configurable size limit are skipped. Manifest output refuses to overwrite an existing path.
- Production pipeline with validated stage transitions and owner-review stage.
- Manual campaign results ledger. Figures are user-entered, not verified by platform APIs.
- Local AI bridge remains manual/copy-paste; loopback mode is explicitly planned and disabled. No network requests or secrets.
- Approval request queue records proposed actions; it does not execute them.
- IndexedDB persistence with JSON export/import validation.

## Termux read-only library audit
`bash termux/ebook-audit-v2-3.sh "$HOME/storage/shared/Books" "$HOME/ebook-audit-$(date +%Y%m%d-%H%M%S).json"`
Choose a real library directory. The output must be a new filename. Default per-file hashing limit is 2 GiB; use the Python script directly with `--max-mb` to change it. Hashing reads file bytes but never changes them. The report contains paths and hashes; keep it private.

## Launch
Use the v2.2 localhost launcher on port 8088 and open `v2-3-dashboard.html` from the same server.

## Security boundaries
No cloud AI requests, Gumroad API, social/email dispatch, publishing, account changes, or credential storage. IndexedDB is local to browser and not encrypted/synced. Review manifests before sharing; they can reveal private filenames and directory structure.