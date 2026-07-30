"""
seed_demo_data.py
===================
Uygulamayı denemek için gerçekçi örnek veri üretir (3 aylık gelir/gider
kayıtları ve bütçe limitleri). Çalıştırınca data/finance.db dosyasını
oluşturur/doldurur.

Kullanım:
    python3 seed_demo_data.py
"""

import random
from datetime import date, timedelta
from db import FinanceDB

random.seed(42)

CATEGORIES_EXPENSE = {
    "Market": (150, 900),
    "Kira": (7000, 7000),
    "Faturalar": (300, 900),
    "Ulaşım": (50, 400),
    "Eğlence": (100, 800),
    "Sağlık": (0, 1200),
    "Giyim": (0, 1500),
    "Restoran": (100, 700),
}

CATEGORIES_INCOME = {
    "Maaş": (25000, 25000),
    "Ek Gelir": (0, 3000),
}


def random_amount(lo, hi):
    if lo == hi:
        return float(lo)
    return round(random.uniform(lo, hi), 2)


def seed(db: FinanceDB, months=3):
    today = date.today()
    months_list = []
    y, mo = today.year, today.month
    for i in range(months):
        months_list.append((y, mo))
        mo -= 1
        if mo == 0:
            mo = 12
            y -= 1
    months_list.reverse()

    count = 0
    for (y, mo) in months_list:
        # Maaş - ayın 1'i
        for cat, (lo, hi) in CATEGORIES_INCOME.items():
            amt = random_amount(lo, hi)
            if amt <= 0:
                continue
            d = date(y, mo, 1).strftime("%Y-%m-%d")
            db.add_transaction(d, "income", cat, amt, "Otomatik demo verisi")
            count += 1

        # Rastgele gider kayıtları (ay başına ~15-25 arası)
        for _ in range(random.randint(15, 25)):
            cat = random.choice(list(CATEGORIES_EXPENSE.keys()))
            lo, hi = CATEGORIES_EXPENSE[cat]
            amt = random_amount(lo, hi)
            if amt <= 0:
                continue
            day = random.randint(1, 28)
            d = date(y, mo, day).strftime("%Y-%m-%d")
            db.add_transaction(d, "expense", cat, amt, "Otomatik demo verisi")
            count += 1

    return count


def seed_budgets(db: FinanceDB):
    budgets = {
        "Market": 3500,
        "Faturalar": 2000,
        "Ulaşım": 1000,
        "Eğlence": 1500,
        "Restoran": 1500,
        "Giyim": 2000,
        "Sağlık": 1000,
    }
    for cat, limit in budgets.items():
        db.set_budget(cat, limit)
    return len(budgets)


if __name__ == "__main__":
    db = FinanceDB()
    n_tx = seed(db, months=3)
    n_budgets = seed_budgets(db)
    print(f"✅ {n_tx} işlem ve {n_budgets} bütçe kaydı eklendi.")
    print("Şimdi deneyebilirsiniz:")
    print("  python3 cli.py report")
    print("  python3 cli.py chart pie")
    print("  python3 cli.py chart trend")
    print("  python3 cli.py chart budget")
