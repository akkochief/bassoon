"""
visualize.py
=============
Finansal verileri grafiklerle görselleştirir. Ekran gerektirmeden
(headless) doğrudan dosyaya kaydeder.
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "outputs")


def plot_category_pie(breakdown: dict, title="Kategoriye Göre Harcama",
                       filename="category_breakdown.png"):
    if not breakdown:
        print("⚠️  Grafik oluşturulamadı: veri yok.")
        return None

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    labels = list(breakdown.keys())
    values = list(breakdown.values())

    plt.figure(figsize=(7, 7))
    colors = plt.cm.Set3.colors
    plt.pie(values, labels=labels, autopct="%1.1f%%", startangle=90,
            colors=colors[:len(labels)])
    plt.title(title, fontsize=14, fontweight="bold")
    plt.tight_layout()

    path = os.path.join(OUTPUT_DIR, filename)
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"📊 Grafik kaydedildi: {path}")
    return path


def plot_monthly_trend(monthly_totals: list, filename="monthly_trend.png",
                        title="Aylık Gelir / Gider Trendi"):
    if not monthly_totals:
        print("⚠️  Grafik oluşturulamadı: veri yok.")
        return None

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    months = sorted(set(r["month"] for r in monthly_totals))
    income_by_month = {m: 0 for m in months}
    expense_by_month = {m: 0 for m in months}

    for r in monthly_totals:
        if r["type"] == "income":
            income_by_month[r["month"]] = r["total"]
        else:
            expense_by_month[r["month"]] = r["total"]

    incomes = [income_by_month[m] for m in months]
    expenses = [expense_by_month[m] for m in months]

    plt.figure(figsize=(9, 5))
    plt.plot(months, incomes, marker="o", label="Gelir", color="#2ecc71", linewidth=2)
    plt.plot(months, expenses, marker="o", label="Gider", color="#e74c3c", linewidth=2)
    plt.fill_between(months, incomes, alpha=0.1, color="#2ecc71")
    plt.fill_between(months, expenses, alpha=0.1, color="#e74c3c")

    plt.title(title, fontsize=14, fontweight="bold")
    plt.xlabel("Ay")
    plt.ylabel("Tutar (₺)")
    plt.xticks(rotation=45)
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    path = os.path.join(OUTPUT_DIR, filename)
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"📊 Grafik kaydedildi: {path}")
    return path


def plot_budget_status(budget_results: list, filename="budget_status.png",
                        title="Bütçe Durumu (Bu Ay)"):
    if not budget_results:
        print("⚠️  Grafik oluşturulamadı: bütçe tanımlanmamış.")
        return None

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    categories = [b["category"] for b in budget_results]
    spent = [b["spent"] for b in budget_results]
    limits = [b["limit"] for b in budget_results]
    colors = {
        "NORMAL": "#2ecc71", "UYARI": "#f39c12", "AŞILDI": "#e74c3c"
    }
    bar_colors = [colors[b["status"]] for b in budget_results]

    plt.figure(figsize=(8, max(4, len(categories) * 0.6)))
    y_pos = range(len(categories))
    plt.barh(y_pos, limits, color="#ecf0f1", label="Bütçe Limiti")
    plt.barh(y_pos, spent, color=bar_colors, label="Harcanan")
    plt.yticks(y_pos, categories)
    plt.xlabel("Tutar (₺)")
    plt.title(title, fontsize=14, fontweight="bold")
    plt.legend()
    plt.tight_layout()

    path = os.path.join(OUTPUT_DIR, filename)
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"📊 Grafik kaydedildi: {path}")
    return path
