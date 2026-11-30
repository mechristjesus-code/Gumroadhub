# Creator Hub v2.4 — Encrypted Local Backups

## What this adds
- Optional client-side backup encryption using Web Crypto AES-256-GCM.
- PBKDF2-SHA-256 key derivation with 310,000 iterations and a fresh random 16-byte salt.
- Fresh random 12-byte AES-GCM IV for every encryption.
- Passphrase is supplied at the moment of use and is never stored by this module.
- Versioned envelope validation and decryption failure handling.
- Node tests for round-trip, weak passphrases, unique salt/IV, tampering and unsupported versions.

## Use
Load `v2-4-secure-backup.js` in the browser. Call:
```js
const encrypted = await CreatorHubSecureBackup.encryptText(
  JSON.stringify(yourBackupObject),
  passphrase
);
// Save the encrypted envelope as JSON.
const restoredText = await CreatorHubSecureBackup.decryptText(
  encryptedEnvelope,
  passphrase
);
const restoredObject = JSON.parse(restoredText);
```

Use a unique passphrase of at least 12 characters; a longer randomly generated passphrase is recommended. Losing it means the encrypted backup cannot be recovered. Keep a separate safe copy of the passphrase. The module deliberately does not retain or transmit it.

## Security boundaries
- Encryption happens in the browser/runtime where this module is called. It does not encrypt existing IndexedDB records automatically.
- This is an optional encrypted export/import primitive, not full-disk encryption or protection against malware, compromised browsers, screenshots, or someone who can access an unlocked session.
- Do not place passphrases in source code, URL parameters, logs, GitHub issues, or committed configuration.
- Existing unencrypted backups and records are unchanged.
- No Gumroad API, cloud AI, publishing, uploads, or account actions are added.

## Tests
Run `node --test test/v2-4.test.js` in Node.js 20 or later.
