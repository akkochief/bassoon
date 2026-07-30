# 💰 Kişisel Finans Takip Uygulaması

Kendi seçtiğim proje: SQLite tabanlı, komut satırından yönetilen bir
**gelir-gider takip ve bütçe analiz** uygulaması. Gelir/gider kayıtlarını
tutar, kategoriye göre analiz eder, bütçe limitlerini takip edip aşım
durumunda uyarır ve sonuçları grafiklerle görselleştirir.

---

## 📁 Proje Yapısı

```
finance_tracker/
├── db.py                  # SQLite veri erişim katmanı (CRUD işlemleri)
├── analysis.py             # Bütçe durumu, tasarruf oranı, raporlama mantığı
├── visualize.py             # Pasta grafik / trend / bütçe grafikleri
├── cli.py                    # Komut satırı arayüzü (ana giriş noktası)
├── seed_demo_data.py           # 3 aylık gerçekçi örnek veri üretici
├── data/
│   └── finance.db               # SQLite veritabanı (ilk çalıştırmada oluşur)
├── outputs/                       # Üretilen grafikler buraya kaydedilir
├── tests/
│   └── test_finance.py               # 9 birim testi
├── requirements.txt
└── README.md
```

---

## ⚙️ Kurulum

```bash
cd finance_tracker
pip install -r requirements.txt   # sadece matplotlib gerekli, sqlite3 dahili
```

---

## 🚀 Hızlı Başlangıç

### 1) Örnek veriyle deneyin (opsiyonel ama önerilir)

```bash
python3 seed_demo_data.py
```
Bu, son 3 ay için ~60 gerçekçi işlem ve 7 kategori için bütçe limiti oluşturur.

### 2) Manuel kayıt ekleme

```bash
python3 cli.py add income 2026-07-01 Maaş 25000 --note "Temmuz maaşı"
python3 cli.py add expense 2026-07-03 Market 850.50
python3 cli.py add expense 2026-07-05 Kira 7000
```

### 3) Kayıtları listeleme

```bash
python3 cli.py list
python3 cli.py list --start 2026-07-01 --end 2026-07-31 --type expense
python3 cli.py list --category Market
```

### 4) Özet görme

```bash
python3 cli.py summary
```
```
💰 Gelir  : 27,693.47 ₺
💸 Gider  : 36,893.59 ₺
📊 Bakiye : -9,200.12 ₺
🧾 Kayıt Sayısı: 62
```

### 5) Detaylı aylık rapor

```bash
python3 cli.py report
```
```
📅 Dönem: 2026-07-01 → 2026-07-31
==================================================
💰 Toplam Gelir   : 27,693.47 ₺
💸 Toplam Gider   : 36,893.59 ₺
📊 Bakiye         : -9,200.12 ₺
🏦 Tasarruf Oranı : -33.2%

🏷️  En Çok Harcanan Kategoriler:
   - Kira                : 28,000.00 ₺
   - Eğlence             : 3,154.88 ₺
   ...

🎯 Bütçe Durumu:
   🚨 Eğlence        : 3,154.88 / 1,500.00 ₺ (%210) - AŞILDI
   ✅ Market         : 1,493.32 / 3,500.00 ₺ (%43) - NORMAL
   ...
```

### 6) Bütçe belirleme ve takip

```bash
python3 cli.py budget-set Market 3500
python3 cli.py budget-status
```

### 7) Grafik oluşturma

```bash
python3 cli.py chart pie      # outputs/category_breakdown.png
python3 cli.py chart trend    # outputs/monthly_trend.png
python3 cli.py chart budget   # outputs/budget_status.png
```

### 8) Kayıt silme

```bash
python3 cli.py delete 62
```

---

## 🗂️ Komut Referansı

| Komut | Açıklama |
|---|---|
| `add <income\|expense> <tarih> <kategori> <tutar> [--note ...]` | Yeni kayıt ekler |
| `delete <id>` | Kaydı siler |
| `list [--start] [--end] [--category] [--type]` | Kayıtları filtreli listeler |
| `summary [--start] [--end]` | Gelir/gider özetini gösterir |
| `report [--date]` | Detaylı aylık metin raporu üretir |
| `budget-set <kategori> <limit>` | Kategori için aylık bütçe belirler |
| `budget-status [--date]` | Bu ayki bütçe durumunu gösterir |
| `chart <pie\|trend\|budget> [--start] [--end] [--date]` | Grafik üretir |

---

## 🧠 Python İçinden Kullanım

```python
from db import FinanceDB
import analysis

db = FinanceDB()
db.add_transaction("2026-07-01", "income", "Maaş", 25000)
db.add_transaction("2026-07-03", "expense", "Market", 850.50)

print(db.summary())
# {'income': 25000, 'expense': 850.5, 'balance': 24149.5, 'count': 2}

print(analysis.savings_rate(db))
# 0.9660...

print(analysis.generate_text_report(db))
```

---

## 🔬 Mimari Notlar

- **`db.py`** — tüm SQL işlemlerini kapsüller; `transactions` (işlemler)
  ve `budgets` (bütçeler) olmak üzere iki tablo kullanır. Giriş
  doğrulaması (`type`, `amount`, `date` formatı) veritabanı katmanında
  yapılır, böylece hatalı veri asla kaydedilemez.
- **`analysis.py`** — ham veriden iş mantığı üretir: bütçe aşım durumu,
  tasarruf oranı, en çok harcanan kategoriler. `db.py`'ye bağımlıdır
  ama SQL bilmez; sadece onun API'sini kullanır.
- **`visualize.py`** — `matplotlib`'i `Agg` backend ile headless modda
  kullanır, böylece ekran olmayan sunucularda da çalışır.
- **`cli.py`** — `argparse` alt-komutlarıyla (subparsers) yapılandırılmış;
  her komut yukarıdaki iki modülü çağırıp sonucu formatlar.

---

## 🧪 Testleri Çalıştırma

```bash
python3 -m unittest tests/test_finance.py -v
```

9 test: giriş doğrulama, özet hesaplama, kategori kırılımı, bütçe durumu
ve tasarruf oranı hesaplamalarını kapsar. Testler geçici bir veritabanı
dosyası kullanır, gerçek verinizi etkilemez.

---

## 🛠️ Genişletme Fikirleri

- Excel/CSV içe-dışa aktarma (`xlsx` desteği eklenebilir).
- Aylık otomatik e-posta/PDF rapor gönderimi.
- Web arayüzü (Flask/FastAPI) ile tarayıcıdan erişim.
- Çoklu para birimi desteği.
- Tekrarlayan işlemler (örn. her ay otomatik kira/maaş kaydı).
- Kategori bazlı harcama tahmini (basit zaman serisi modeli).

---

## 📄 Lisans

Bu proje eğitim/örnek amaçlıdır. Dilediğiniz gibi kullanabilir,
değiştirebilir ve dağıtabilirsiniz.
