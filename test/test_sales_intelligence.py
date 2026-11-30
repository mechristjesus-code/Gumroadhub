import importlib.util
import sqlite3
import tempfile
import unittest
from pathlib import Path

SPEC=importlib.util.spec_from_file_location("sales",Path(__file__).parents[1]/"scripts"/"sales_intelligence.py")
sales=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(sales)

class SalesLedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.db=Path(self.tmp.name)/"ledger.sqlite3"
        self.conn=sales.connect(self.db)
    def tearDown(self):
        self.conn.close(); self.tmp.cleanup()
    def test_fee_math_and_summary(self):
        sales.add_sale(self.conn,"Book", "9.99",2,"USD","10","2.9","2026-11-30","sale-1")
        r=sales.rows(self.conn)[0]
        self.assertEqual(r["gross_minor"],1998)
        self.assertEqual(r["platform_fee_minor"],200)
        self.assertEqual(r["processing_fee_minor"],58)
        self.assertEqual(r["net_minor"],1740)
        self.assertEqual(sales.summary(self.conn)[0]["units_sold"],2)
    def test_duplicate_sale_id_rejected(self):
        sales.add_sale(self.conn,"Book","5",sale_id="same")
        with self.assertRaises(sqlite3.IntegrityError):
            sales.add_sale(self.conn,"Book","5",sale_id="same")
    def test_invalid_values_rejected(self):
        for kwargs in ({"price":"-1"},{"price":"NaN"},{"price":"1","quantity":0},
                       {"price":"1","platform_fee":101},{"price":"1","currency":"USDD"},
                       {"price":"1","sale_date":"30-11-2026"}):
            args={"product":"Book","price":"1"}; args.update(kwargs)
            with self.assertRaises(ValueError): sales.add_sale(self.conn,**args)
    def test_csv_export_refuses_overwrite(self):
        sales.add_sale(self.conn,"Book","4.50")
        target=Path(self.tmp.name)/"sales.csv"
        sales.export_csv(self.conn,target)
        original=target.read_text()
        with self.assertRaises(FileExistsError): sales.export_csv(self.conn,target)
        self.assertEqual(target.read_text(),original)
    def test_product_name_is_required(self):
        with self.assertRaises(ValueError): sales.add_sale(self.conn," ","2")
    def test_multiple_currencies_stay_separate(self):
        sales.add_sale(self.conn,"Book","10",currency="USD")
        sales.add_sale(self.conn,"Book","10",currency="EUR")
        self.assertEqual({x["currency"] for x in sales.summary(self.conn)},{"EUR","USD"})

if __name__=="__main__": unittest.main()
