"""
analysis.py
============
Bütçe uyarıları, tasarruf oranı ve trend analizleri gibi
iş mantığını içerir. db.py'deki ham verileri anlamlı içgörülere çevirir.
"""

from datetime import datetime
from calendar import monthrange


def current_month_range(reference_date=None):
    ref = reference_date or datetime.today()
    if isinstance(ref, str):
        ref = datetime.strptime(ref, "%Y-%m-%d")
    start = ref.replace(day=1).strftime("%Y-%m-%d")
    last_day = monthrange(ref.year, ref.month)[1]
    end = ref.replace(day=last_day).strftime("%Y-%m-%d")
    return start, end


def budget_status(db, reference_date=None):
    """Her kategori için bu ayki harcama / bütçe limiti karşılaştırması."""
    start, end = current_month_range(reference_date)
    budgets = db.get_budgets()
    spending = db.category_breakdown("expense", start, end)

    results = []
    for category, limit in budgets.items():
        spent = spending.get(category, 0.0)
        ratio = spent / limit if limit else 0
        if ratio >= 1.0:
            status = "AŞILDI"
        elif ratio >= 0.8:
            status = "UYARI"
        else:
            status = "NORMAL"
        results.append({
            "category": category,
            "limit": limit,
            "spent": spent,
            "remaining": max(0.0, limit - spent),
            "ratio": round(ratio, 3),
            "status": status,
        })
    return sorted(results, key=lambda x: x["ratio"], reverse=True)


def savings_rate(db, start_date=None, end_date=None):
    """Tasarruf oranı = (gelir - gider) / gelir"""
    summary = db.summary(start_date, end_date)
    if summary["income"] == 0:
        return 0.0
    return round(summary["balance"] / summary["income"], 4)


def top_expense_categories(db, n=5, start_date=None, end_date=None):
    breakdown = db.category_breakdown("expense", start_date, end_date)
    return list(breakdown.items())[:n]


def generate_text_report(db, reference_date=None):
    """Konsola yazdırılabilir, insan tarafından okunabilir tam rapor."""
    start, end = current_month_range(reference_date)
    summary = db.summary(start, end)
    rate = savings_rate(db, start, end)
    top_cats = top_expense_categories(db, 5, start, end)
    budgets = budget_status(db, reference_date)

    lines = []
    lines.append(f"📅 Dönem: {start} → {end}")
    lines.append("=" * 50)
    lines.append(f"💰 Toplam Gelir   : {summary['income']:,.2f} ₺")
    lines.append(f"💸 Toplam Gider   : {summary['expense']:,.2f} ₺")
    lines.append(f"📊 Bakiye         : {summary['balance']:,.2f} ₺")
    lines.append(f"🏦 Tasarruf Oranı : {rate:.1%}")
    lines.append("")
    lines.append("🏷️  En Çok Harcanan Kategoriler:")
    for cat, amt in top_cats:
        lines.append(f"   - {cat:<20s}: {amt:,.2f} ₺")
    lines.append("")
    if budgets:
        lines.append("🎯 Bütçe Durumu:")
        for b in budgets:
            emoji = {"NORMAL": "✅", "UYARI": "⚠️", "AŞILDI": "🚨"}[b["status"]]
            lines.append(
                f"   {emoji} {b['category']:<15s}: {b['spent']:,.2f} / {b['limit']:,.2f} ₺ "
                f"(%{b['ratio']*100:.0f}) - {b['status']}"
            )
    else:
        lines.append("🎯 Henüz bütçe tanımlanmamış. (budget-set komutu ile ekleyebilirsiniz)")

    return "\n".join(lines)
