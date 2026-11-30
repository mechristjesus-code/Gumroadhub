#!/usr/bin/env python3
"""Local-only, manually entered ebook sales ledger. Standard library only."""
import argparse
import csv
import json
import os
import sqlite3
import sys
import uuid
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

DEFAULT_DB = Path("data/sales_ledger.sqlite3")
SCHEMA = """
CREATE TABLE IF NOT EXISTS sales (
 sale_id TEXT PRIMARY KEY,
 recorded_at TEXT NOT NULL,
 sale_date TEXT NOT NULL,
 product TEXT NOT NULL,
 quantity INTEGER NOT NULL CHECK(quantity > 0),
 currency TEXT NOT NULL CHECK(length(currency) = 3),
 unit_price_minor INTEGER NOT NULL CHECK(unit_price_minor >= 0),
 gross_minor INTEGER NOT NULL CHECK(gross_minor >= 0),
 platform_fee_minor INTEGER NOT NULL CHECK(platform_fee_minor >= 0),
 processing_fee_minor INTEGER NOT NULL CHECK(processing_fee_minor >= 0),
 net_minor INTEGER NOT NULL CHECK(net_minor >= 0),
 platform_fee_bps INTEGER NOT NULL CHECK(platform_fee_bps BETWEEN 0 AND 10000),
 processing_fee_bps INTEGER NOT NULL CHECK(processing_fee_bps BETWEEN 0 AND 10000)
);
CREATE INDEX IF NOT EXISTS idx_sales_date ON sales(sale_date);
CREATE INDEX IF NOT EXISTS idx_sales_product ON sales(product);
"""

def money_to_minor(value):
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError("Money values must be valid decimal amounts.")
    if not amount.is_finite() or amount < 0:
        raise ValueError("Money values must be finite and non-negative.")
    return int((amount * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))

def rate_to_bps(value):
    try:
        rate = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError("Fee rates must be valid percentages.")
    if not rate.is_finite() or rate < 0 or rate > 100:
        raise ValueError("Fee rates must be between 0 and 100 percent.")
    return int((rate * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))

def connect(path):
    db = Path(path)
    db.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db))
    conn.execute("PRAGMA foreign_keys=ON")
    conn.executescript(SCHEMA)
    return conn

def add_sale(conn, product, price, quantity=1, currency="USD", platform_fee=0, processing_fee=0, sale_date=None, sale_id=None):
    product = product.strip()
    if not product or len(product) > 200:
        raise ValueError("Product name is required and must be at most 200 characters.")
    if isinstance(quantity, bool) or int(quantity) != quantity or int(quantity) < 1 or int(quantity) > 1000000:
        raise ValueError("Quantity must be a whole number between 1 and 1,000,000.")
    currency = currency.upper()
    if len(currency) != 3 or not currency.isalpha() or not currency.isascii():
        raise ValueError("Currency must be a three-letter ISO-style code.")
    if sale_date is None:
        sale_date = datetime.now(timezone.utc).date().isoformat()
    try:
        datetime.strptime(sale_date, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Sale date must use YYYY-MM-DD.")
    unit = money_to_minor(price)
    gross = unit * int(quantity)
    p_bps, f_bps = rate_to_bps(platform_fee), rate_to_bps(processing_fee)
    p_fee = (gross * p_bps + 5000) // 10000
    f_fee = (gross * f_bps + 5000) // 10000
    net = gross - p_fee - f_fee
    if net < 0:
        raise ValueError("Combined fees cannot exceed the gross sale amount.")
    sid = sale_id or str(uuid.uuid4())
    if not isinstance(sid, str) or not sid.strip() or len(sid) > 100:
        raise ValueError("Sale ID must be a non-empty string of at most 100 characters.")
    conn.execute("""INSERT INTO sales VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (sid, datetime.now(timezone.utc).isoformat(), sale_date, product, int(quantity), currency,
         unit, gross, p_fee, f_fee, net, p_bps, f_bps))
    conn.commit()
    return sid

def rows(conn, limit=100):
    cur = conn.execute("""SELECT sale_id,sale_date,product,quantity,currency,unit_price_minor,gross_minor,
        platform_fee_minor,processing_fee_minor,net_minor,platform_fee_bps,processing_fee_bps
        FROM sales ORDER BY sale_date DESC, recorded_at DESC LIMIT ?""", (limit,))
    return [dict(zip([x[0] for x in cur.description], row)) for row in cur.fetchall()]

def summary(conn):
    cur = conn.execute("""SELECT currency, COUNT(*), SUM(quantity), SUM(gross_minor),
        SUM(platform_fee_minor), SUM(processing_fee_minor), SUM(net_minor)
        FROM sales GROUP BY currency ORDER BY currency""")
    return [{"currency":r[0],"transactions":r[1],"units_sold":r[2],"gross_minor":r[3],
             "platform_fees_minor":r[4],"processing_fees_minor":r[5],"net_minor":r[6]} for r in cur.fetchall()]

def export_csv(conn, destination):
    target = Path(destination)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    fd = os.open(str(target), flags, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["sale_id","sale_date","product","quantity","currency","unit_price_minor","gross_minor",
                         "platform_fee_minor","processing_fee_minor","net_minor","platform_fee_bps","processing_fee_bps"])
        for row in rows(conn, limit=1000000):
            writer.writerow([row[k] for k in ["sale_id","sale_date","product","quantity","currency","unit_price_minor",
                "gross_minor","platform_fee_minor","processing_fee_minor","net_minor","platform_fee_bps","processing_fee_bps"]])

def build_parser():
    p=argparse.ArgumentParser(description="Local-only manual sales ledger; amounts are stored in minor currency units.")
    p.add_argument("--db",default=str(DEFAULT_DB),help="Local SQLite database path (default: data/sales_ledger.sqlite3)")
    sub=p.add_subparsers(dest="command",required=True)
    a=sub.add_parser("add",help="Record one manually confirmed sale")
    a.add_argument("--product",required=True); a.add_argument("--price",required=True,help="Unit price, e.g. 9.99")
    a.add_argument("--quantity",type=int,default=1); a.add_argument("--currency",default="USD")
    a.add_argument("--platform-fee",default="0",help="Percentage, e.g. 10")
    a.add_argument("--processing-fee",default="0",help="Percentage, e.g. 2.9")
    a.add_argument("--date",help="Sale date YYYY-MM-DD; defaults to UTC today")
    a.add_argument("--sale-id",help="Optional unique reference for duplicate prevention")
    sub.add_parser("list",help="List recent recorded sales")
    sub.add_parser("summary",help="Summarize gross, fees, and net by currency")
    e=sub.add_parser("export",help="Export ledger rows to a new CSV file")
    e.add_argument("--csv",required=True,dest="destination")
    return p

def main(argv=None):
    args=build_parser().parse_args(argv)
    try:
        with connect(args.db) as conn:
            if args.command=="add":
                sid=add_sale(conn,args.product,args.price,args.quantity,args.currency,args.platform_fee,args.processing_fee,args.date,args.sale_id)
                print(json.dumps({"recorded":True,"sale_id":sid,"database":args.db}))
            elif args.command=="list":
                print(json.dumps(rows(conn),indent=2))
            elif args.command=="summary":
                print(json.dumps(summary(conn),indent=2))
            else:
                export_csv(conn,args.destination)
                print(json.dumps({"exported":True,"path":args.destination}))
    except (ValueError,sqlite3.IntegrityError,sqlite3.Error,OSError) as exc:
        print("ERROR: "+str(exc),file=sys.stderr)
        return 2
    return 0

if __name__=="__main__":
    raise SystemExit(main())
