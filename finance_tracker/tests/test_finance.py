"""
tests/test_finance.py
=======================
Çalıştırmak için:
    python3 -m unittest tests/test_finance.py -v
"""

import os
import sys
import unittest
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db import FinanceDB
import analysis


class TestFinanceDB(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.tmp.close()
        self.db = FinanceDB(self.tmp.name)

    def tearDown(self):
        os.unlink(self.tmp.name)

    def test_add_and_list_transaction(self):
        tx_id = self.db.add_transaction("2026-07-01", "income", "Maaş", 25000)
        self.assertIsInstance(tx_id, int)
        rows = self.db.list_transactions()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["category"], "Maaş")

    def test_invalid_type_raises(self):
        with self.assertRaises(ValueError):
            self.db.add_transaction("2026-07-01", "invalid", "X", 100)

    def test_invalid_amount_raises(self):
        with self.assertRaises(ValueError):
            self.db.add_transaction("2026-07-01", "income", "X", -50)

    def test_invalid_date_raises(self):
        with self.assertRaises(ValueError):
            self.db.add_transaction("01-07-2026", "income", "X", 50)

    def test_delete_transaction(self):
        tx_id = self.db.add_transaction("2026-07-01", "expense", "Market", 100)
        self.assertTrue(self.db.delete_transaction(tx_id))
        self.assertFalse(self.db.delete_transaction(tx_id))

    def test_summary(self):
        self.db.add_transaction("2026-07-01", "income", "Maaş", 10000)
        self.db.add_transaction("2026-07-02", "expense", "Market", 2000)
        s = self.db.summary()
        self.assertEqual(s["income"], 10000)
        self.assertEqual(s["expense"], 2000)
        self.assertEqual(s["balance"], 8000)

    def test_category_breakdown(self):
        self.db.add_transaction("2026-07-01", "expense", "Market", 500)
        self.db.add_transaction("2026-07-02", "expense", "Market", 300)
        self.db.add_transaction("2026-07-03", "expense", "Ulaşım", 100)
        breakdown = self.db.category_breakdown("expense")
        self.assertEqual(breakdown["Market"], 800)
        self.assertEqual(breakdown["Ulaşım"], 100)

    def test_budget_set_and_status(self):
        self.db.set_budget("Market", 1000)
        self.db.add_transaction("2026-07-01", "expense", "Market", 1200)
        results = analysis.budget_status(self.db, "2026-07-15")
        self.assertEqual(results[0]["status"], "AŞILDI")

    def test_savings_rate(self):
        self.db.add_transaction("2026-07-01", "income", "Maaş", 10000)
        self.db.add_transaction("2026-07-02", "expense", "Market", 2000)
        rate = analysis.savings_rate(self.db)
        self.assertAlmostEqual(rate, 0.8)


if __name__ == "__main__":
    unittest.main()
