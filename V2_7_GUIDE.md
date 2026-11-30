# Creator Hub v2.7 — Per-Ebook Release Readiness

## What's new
The operations dashboard adds a seven-point release checklist for every ebook in the production pipeline:
1. Final manuscript reviewed.
2. Title, author, and description verified.
3. Cover artwork reviewed.
4. PDF / EPUB / Kindle files checked.
5. Table of contents and links tested.
6. Rights, sources, and permissions checked.
7. Price and product details reviewed.

## Data and behavior
- Checklist state is stored as `releaseChecks` inside the existing local IndexedDB operations record.
- Existing production stages are not automatically advanced.
- Completing all checks does not grant owner approval and does not publish.
- The existing operations validator tolerates the additional property; older backups without it remain valid.
- No network requests, Gumroad integration, external AI, or account actions are introduced.
- Product titles and IDs are escaped before rendering.

## Use
Open the v2.7 dashboard using the existing Termux localhost launcher. Add or select an ebook in the production pipeline. Mark each verified checklist item; changes save locally. Use the existing owner approval queue separately when the product is ready for owner review.

## Tests
Run `node --test test/v2-7-release-readiness.test.js`.
