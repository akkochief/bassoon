"""
db.py
======
SQLite tabanlı veri erişim katmanı. Gelir/gider kayıtları, kategoriler
ve bütçeler için tüm CRUD işlemlerini içerir.
"""

import sqlite3
import os
from datetime import datetime
from contextlib import contextmanager

DEFAULT_DB_PATH = os.path.join(os.path.dirname(__file__), "data", "finance.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    type TEXT NOT NULL CHECK(type IN ('income', 'expense')),
    category TEXT NOT NULL,
    amount REAL NOT NULL CHECK(amount > 0),
    note TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS budgets (
    category TEXT PRIMARY KEY,
    monthly_limit REAL NOT NULL CHECK(monthly_limit > 0)
);

CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(date);
CREATE INDEX IF NOT EXISTS idx_transactions_category ON transactions(category);
"""


class FinanceDB:
    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._init_schema()

    @contextmanager
    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_schema(self):
        with self._connect() as conn:
            conn.executescript(SCHEMA)

    # ------------------------------------------------------------------
    # Transactions (Gelir / Gider kayıtları)
    # ------------------------------------------------------------------

    def add_transaction(self, date: str, type_: str, category: str,
                         amount: float, note: str = "") -> int:
        if type_ not in ("income", "expense"):
            raise ValueError("type 'income' veya 'expense' olmalıdır.")
        if amount <= 0:
            raise ValueError("amount sıfırdan büyük olmalıdır.")
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            raise ValueError("date 'YYYY-MM-DD' formatında olmalıdır.")

        with self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO transactions (date, type, category, amount, note) "
                "VALUES (?, ?, ?, ?, ?)",
                (date, type_, category, amount, note),
            )
            return cur.lastrowid

    def delete_transaction(self, tx_id: int) -> bool:
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM transactions WHERE id = ?", (tx_id,))
            return cur.rowcount > 0

    def list_transactions(self, start_date=None, end_date=None,
                           category=None, type_=None):
        query = "SELECT * FROM transactions WHERE 1=1"
        params = []
        if start_date:
            query += " AND date >= ?"
            params.append(start_date)
        if end_date:
            query += " AND date <= ?"
            params.append(end_date)
        if category:
            query += " AND category = ?"
            params.append(category)
        if type_:
            query += " AND type = ?"
            params.append(type_)
        query += " ORDER BY date DESC, id DESC"

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]

    # ------------------------------------------------------------------
    # Budgets (Bütçe limitleri)
    # ------------------------------------------------------------------

    def set_budget(self, category: str, monthly_limit: float):
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO budgets (category, monthly_limit) VALUES (?, ?) "
                "ON CONFLICT(category) DO UPDATE SET monthly_limit = excluded.monthly_limit",
                (category, monthly_limit),
            )

    def get_budgets(self):
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM budgets").fetchall()
            return {r["category"]: r["monthly_limit"] for r in rows}

    # ------------------------------------------------------------------
    # Özet / Raporlama sorguları
    # ------------------------------------------------------------------

    def summary(self, start_date=None, end_date=None):
        rows = self.list_transactions(start_date, end_date)
        income = sum(r["amount"] for r in rows if r["type"] == "income")
        expense = sum(r["amount"] for r in rows if r["type"] == "expense")
        return {
            "income": income,
            "expense": expense,
            "balance": income - expense,
            "count": len(rows),
        }

    def category_breakdown(self, type_="expense", start_date=None, end_date=None):
        rows = self.list_transactions(start_date, end_date, type_=type_)
        breakdown = {}
        for r in rows:
            breakdown[r["category"]] = breakdown.get(r["category"], 0) + r["amount"]
        return dict(sorted(breakdown.items(), key=lambda x: x[1], reverse=True))

    def monthly_totals(self, type_=None):
        query = "SELECT strftime('%Y-%m', date) as month, type, SUM(amount) as total FROM transactions"
        params = []
        if type_:
            query += " WHERE type = ?"
            params.append(type_)
        query += " GROUP BY month, type ORDER BY month"
        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]
