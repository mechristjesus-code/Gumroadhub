# Creator Hub v2.2

- Metadata-only file chooser/catalog: no manuscript content read/upload and originals untouched.
- Product intelligence is manual: stage, price, and notes; not verified data.
- AI provider selector is a prompt scaffold only; no API requests, credentials or provider integrations.
- Campaign briefs saved as drafts.
- Persistent business memory and records in browser IndexedDB. Browser-local, not encrypted or synced; export backups.
- Gumroad integration remains disconnected; groundwork and local review notes only, no tokens/API/account changes.
- Import validates schema and confirms before replacing local data.

Termux: `CREATOR_HUB_ROOT=$HOME/Gumroadhub CREATOR_HUB_PORT=8088 bash termux/creator-hub-v2-2.sh` then visit `http://127.0.0.1:8088/v2-2-dashboard.html`.

No external publishing, campaign dispatch, API integration, or destructive original-file operations. Owner approval is required for external actions.