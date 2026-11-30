# Creator Hub v3.2 — Local Sales Intelligence

A local-only ledger for manually confirmed sales. Uses Python's standard library and SQLite; no account connection or API credentials are needed.

## Termux setup and use

```sh
cd ~/Gumroadhub
python scripts/sales_intelligence.py add --product "Digital Marketing Basics" --price 9.99 --quantity 1 --currency USD --platform-fee 10 --processing-fee 2.9
python scripts/sales_intelligence.py list
python scripts/sales_intelligence.py summary
python scripts/sales_intelligence.py export --csv ./sales-export.csv
python test/test_sales_intelligence.py
```

Default database: `data/sales_ledger.sqlite3`. Use `--db /your/path/ledger.sqlite3` to select another location.

## Accounting model

- Enter only sales you have independently confirmed; this tool does not fetch Gumroad transactions.
- Store unit price, quantity, currency, platform-fee percentage, and processing-fee percentage.
- Gross, estimated fees, and net are calculated in integer minor units (for example, cents).
- Summary groups currencies separately; it never adds USD to EUR.
- Optional sale IDs are unique to prevent accidental duplicate entries.

Fee percentages are estimates supplied by the owner, not live platform fee schedules. Refunds, taxes, chargebacks, discounts, and currency conversion are not currently modeled. Net is a simple estimate: gross less the two entered fee amounts.

## Privacy and safety

- No customer names, emails, addresses, payment details, or other customer PII are collected.
- Data stays in the local SQLite database unless the owner manually copies or exports it.
- CSV export creates a new file and refuses to overwrite an existing path.
- No network calls, Gumroad API, analytics beacon, publishing, email, or cloud sync.
- The ledger is append-only through this CLI; it has no edit/delete command. Back up the database securely.
- Keep database files and exports private; sales data can be commercially sensitive.
