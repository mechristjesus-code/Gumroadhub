# Gumroad Creator Hub v2.1 staged upgrade

## Inventory
Ebook inventory stores metadata only (title, author, file reference, format, stage, notes). It does not upload, read, or modify manuscript files.

## Publishing workflow
Stages: INGESTED → RESEARCH → OUTLINE → DRAFT → REVISED → PACKAGED → OWNER REVIEW → APPROVED. Approval is a record only and does not publish externally.

## Marketing prompts
The dashboard creates a prompt kit for an AI provider. Copy it to a provider of your choice. It does not call a provider, make factual claims, or send/publish content.

## Persistence and backups
Records persist in IndexedDB on that browser/device. Export JSON backups frequently. Import validates basic structure and asks before replacing records. Browser storage is not encrypted or synchronized.

## Gumroad integration stages
0. Disconnected.
1. Owner review of API documentation, permissions and scopes.
2. Server-side secret management; never put tokens in HTML or client-side code.
3. Read-only sync with logs and owner enablement.
4. Write actions individually approved, with audit trails and dry-run preview.
This release implements only a readiness acknowledgement. No network calls or tokens.

## Termux
Set repository path if needed with CREATOR_HUB_ROOT, then run the script. It runs a Python static server bound to 127.0.0.1. Install Python if needed. Does not alter git or access credentials.

## Limitations
No AI calls, no Gumroad API calls, no automatic file scanning, no publishing, email or social posting. File references are metadata, not uploads. IndexedDB is browser-local.
