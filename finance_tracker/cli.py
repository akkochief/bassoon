"""
cli.py
=======
Kişisel Finans Takip Uygulaması - Komut Satırı Arayüzü

Örnekler:
    python3 cli.py add income 2026-07-01 Maaş 25000 --note "Temmuz maaşı"
    python3 cli.py add expense 2026-07-03 Market 850.50
    python3 cli.py list --start 2026-07-01 --end 2026-07-31
    python3 cli.py budget-set Market 3000
    python3 cli.py report
    python3 cli.py chart pie
    python3 cli.py chart trend
    python3 cli.py chart budget
"""

import argparse
import os
import sys
from datetime import datetime

from db import FinanceDB
import analysis
import visualize

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def cmd_add(args, db):
    tx_id = db.add_transaction(args.date, args.type, args.category, args.amount, args.note or "")
    emoji = "💰" if args.type == "income" else "💸"
    print(f"{emoji} Kayıt eklendi (ID: {tx_id}) — {args.date} | {args.category} | {args.amount:,.2f} ₺")


def cmd_delete(args, db):
    ok = db.delete_transaction(args.id)
    print("🗑️  Silindi." if ok else "❌ Bu ID ile kayıt bulunamadı.")


def cmd_list(args, db):
    rows = db.list_transactions(args.start, args.end, args.category, args.type)
    if not rows:
        print("Kayıt bulunamadı.")
        return
    print(f"{'ID':<5}{'Tarih':<12}{'Tip':<10}{'Kategori':<15}{'Tutar':>12}  Not")
    print("-" * 70)
    for r in rows:
        tip = "Gelir" if r["type"] == "income" else "Gider"
        print(f"{r['id']:<5}{r['date']:<12}{tip:<10}{r['category']:<15}{r['amount']:>12,.2f}  {r['note']}")


def cmd_summary(args, db):
    s = db.summary(args.start, args.end)
    print(f"💰 Gelir  : {s['income']:,.2f} ₺")
    print(f"💸 Gider  : {s['expense']:,.2f} ₺")
    print(f"📊 Bakiye : {s['balance']:,.2f} ₺")
    print(f"🧾 Kayıt Sayısı: {s['count']}")


def cmd_report(args, db):
    print(analysis.generate_text_report(db, args.date))


def cmd_budget_set(args, db):
    db.set_budget(args.category, args.limit)
    print(f"🎯 Bütçe ayarlandı: {args.category} → {args.limit:,.2f} ₺ / ay")


def cmd_budget_status(args, db):
    results = analysis.budget_status(db, args.date)
    if not results:
        print("Henüz bütçe tanımlanmamış. 'budget-set' komutunu kullanın.")
        return
    for b in results:
        emoji = {"NORMAL": "✅", "UYARI": "⚠️", "AŞILDI": "🚨"}[b["status"]]
        print(f"{emoji} {b['category']:<15s}: {b['spent']:>10,.2f} / {b['limit']:>10,.2f} ₺ "
              f"(%{b['ratio']*100:5.1f}) - {b['status']}")


def cmd_chart(args, db):
    if args.kind == "pie":
        start = args.start or analysis.current_month_range()[0]
        end = args.end or analysis.current_month_range()[1]
        breakdown = db.category_breakdown("expense", start, end)
        visualize.plot_category_pie(breakdown, title=f"Harcama Dağılımı ({start} → {end})")
    elif args.kind == "trend":
        totals = db.monthly_totals()
        visualize.plot_monthly_trend(totals)
    elif args.kind == "budget":
        results = analysis.budget_status(db, args.date)
        visualize.plot_budget_status(results)
    else:
        print("Bilinmeyen grafik türü. Seçenekler: pie, trend, budget")


def build_parser():
    parser = argparse.ArgumentParser(description="Kişisel Finans Takip Uygulaması")
    parser.add_argument("--db", default=None, help="Veritabanı dosya yolu (opsiyonel)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Yeni gelir/gider kaydı ekle")
    p_add.add_argument("type", choices=["income", "expense"])
    p_add.add_argument("date", help="YYYY-MM-DD formatında tarih")
    p_add.add_argument("category", help="Kategori adı (örn: Market, Maaş, Kira)")
    p_add.add_argument("amount", type=float, help="Tutar")
    p_add.add_argument("--note", help="Opsiyonel not")
    p_add.set_defaults(func=cmd_add)

    p_del = sub.add_parser("delete", help="Kaydı sil")
    p_del.add_argument("id", type=int)
    p_del.set_defaults(func=cmd_delete)

    p_list = sub.add_parser("list", help="Kayıtları listele")
    p_list.add_argument("--start", help="Başlangıç tarihi (YYYY-MM-DD)")
    p_list.add_argument("--end", help="Bitiş tarihi (YYYY-MM-DD)")
    p_list.add_argument("--category")
    p_list.add_argument("--type", choices=["income", "expense"])
    p_list.set_defaults(func=cmd_list)

    p_sum = sub.add_parser("summary", help="Gelir/gider özeti göster")
    p_sum.add_argument("--start")
    p_sum.add_argument("--end")
    p_sum.set_defaults(func=cmd_summary)

    p_report = sub.add_parser("report", help="Bu ay için detaylı metin raporu üret")
    p_report.add_argument("--date", help="Referans tarih (varsayılan: bugün)")
    p_report.set_defaults(func=cmd_report)

    p_bset = sub.add_parser("budget-set", help="Kategori için aylık bütçe limiti belirle")
    p_bset.add_argument("category")
    p_bset.add_argument("limit", type=float)
    p_bset.set_defaults(func=cmd_budget_set)

    p_bstat = sub.add_parser("budget-status", help="Bu ayki bütçe durumunu göster")
    p_bstat.add_argument("--date")
    p_bstat.set_defaults(func=cmd_budget_status)

    p_chart = sub.add_parser("chart", help="Grafik oluştur (pie / trend / budget)")
    p_chart.add_argument("kind", choices=["pie", "trend", "budget"])
    p_chart.add_argument("--start")
    p_chart.add_argument("--end")
    p_chart.add_argument("--date")
    p_chart.set_defaults(func=cmd_chart)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    db = FinanceDB(args.db) if args.db else FinanceDB()
    args.func(args, db)


if __name__ == "__main__":
    main()
