# Gumroad Creator Hub v2 additive upgrade

## Scope and safety
This release is an isolated, additive browser-local v2 dashboard. It does not modify or replace the Flutter application, the legacy dashboards, the server, or their storage. It does not connect to Gumroad, send network requests, store API keys, or publish external content.

## Launch
Run the existing local server (for example, `node server.js --port 3000`) and open `/v2-dashboard.html`. A static host also works. The data is stored in browser localStorage under `gumroad_creator_hub_v2`; export backups regularly.

## Included
- Product inventory entry with basic validation.
- Manual sale records and revenue totals.
- Revenue goal tracking with progress.
- JSON backup export and validated import.
- Product and sale removal; deleting a product removes linked sale records with confirmation.
- Testable business-logic module and Node built-in tests.
- Honest status display: data is locally recorded, not verified Gumroad data.

## Tests
Run `node --test test/v2-dashboard.test.js`. Test suite covers validation, totals, sale/product linking and backup schema.

## Limitations
No live Gumroad API, authentication, server persistence, transaction verification, accounting/tax guarantees or multi-device sync. Local browser storage is not a substitute for encrypted backups.

## Repository audit observations
- Main contains 863 tree entries, including vendored `node_modules` and a nested `Gumroadhub` submodule.
- Existing product/sales API endpoints in `server.js` return placeholders and do not persist records.
- Existing creator dashboard displays randomly generated conversion/growth values and a fabricated ticker; v2 avoids presenting fabricated metrics.
- Repository documentation describes several platform capabilities, but those were not runtime-verified in this remote audit.
- No open pull requests were found at audit time; main was not protected and had one branch.

This upgrade branch is intentionally separate from `main` and intended for review through a pull request.
