# Creator Hub v2.5 — Dashboard Encrypted Backup Integration

## Dashboard integration
The v2.3 operations dashboard now loads the v2.4 encryption utility and exposes:
- Export encrypted operations backup.
- Choose and decrypt an encrypted backup.
- Validate the restored v2.3 schema before saving.
- Ask for explicit confirmation before replacing current operations data.
- Clear the passphrase field after each operation.
- Reject files larger than 25 MiB before parsing.

## Launch
Use the existing v2.2 localhost Termux launcher and open `v2-3-dashboard.html`. The dashboard now identifies itself as v2.5.

## Restore safety
A restore replaces the current v2.3 operations record after validation and explicit confirmation. Export a current backup first if you may need it. A cancelled or invalid restore does not write data. Reload the page after a successful restore so all panels refresh.

## Privacy
The passphrase is not saved, logged, or transmitted by the integration. Use a long unique passphrase and store it separately. Existing plaintext export remains available; this change does not automatically encrypt legacy exports or other IndexedDB databases.

## Tests
`node --test test/v2-5-ui.test.js` verifies script ordering, encryption usage, validation, confirmation, passphrase clearing, and file-size guard. The encryption behavior itself is tested by the v2.4 suite.
