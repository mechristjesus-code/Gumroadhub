# Creator Hub v2.6 — Local Ebook Listing Studio

## Features
- Creates a first-pass product description from user-supplied ebook metadata.
- Builds a structured prompt for a local AI model to improve listing copy.
- Explicitly tells the model not to invent claims, testimonials, statistics, credentials, guarantees, or book contents.
- Offers copy controls with manual fallback when browser clipboard access is unavailable.

## Privacy and safety
- Runs entirely in the browser; no fetch, provider API, Gumroad connection, or network transmission.
- Does not save drafts automatically or modify the ebook manuscript.
- Drafts are not verified facts. Review every statement and ensure benefits match the actual ebook.
- No publishing, storefront updates, or account actions are performed.

## Use
Open the v2.6 operations dashboard using the existing localhost Termux launcher. Enter title, target audience, reader problem, outcomes, and optionally author/brand. Generate the draft and local-model prompt. Copy/paste the prompt into a local model manually if desired. Review the output before use.

## Tests
Run `node --test test/v2-6-listing-studio.test.js`.
