# BDD Acceptance Test Analyzer
**İrem Gülser | Bitirme Projesi | İYTE Bilgisayar Mühendisliği**
**Danışman: Prof. Dr. Tuğkan Tuğlular**

---

## Proje Hakkında
Bu araç, Gherkin BDD senaryolarını Event Sequence Graph (ESG) modeline dönüştürür,
eksik BDAT'ları tespit eder ve AI desteğiyle test otomasyonu sağlar.

Temel aldığı makale: *On the Composability of Behavior Driven Acceptance Tests* (Tuğlular, SOFTENG 2021)

---

## Kurulum (macOS)

```bash
# 1. Bağımlılıkları yükle
pip install -r requirements.txt

# 2. Playwright browser kurulumu
playwright install chromium

# 3. Çalıştır
python main.py tests/features/ecommerce.feature
```

---

## Proje Yapısı
```
bdat_project/
├── main.py                      ← Ana çalıştırıcı
├── src/
│   ├── parser/
│   │   ├── gherkin_parser.py   ← Hafta 3: Gherkin parse
│   │   └── event_extractor.py  ← Hafta 4: Event extraction
│   ├── graph/
│   │   └── esg_model.py        ← Hafta 5: ESG + Composition
│   ├── ai/                     ← Hafta 8: AI Analyzer
│   └── ui/                     ← Hafta 12: Popup UI
├── tests/features/
│   └── ecommerce.feature       ← Örnek BDD senaryoları
└── docs/
    └── mimari_dokuman.docx     ← Mimari doküman
```

---

## Mevcut Durum (30 Mart 2025 — Hafta 1–5)

| Bileşen | Durum |
|---------|-------|
| Gherkin Parser | ✅ Tamamlandı |
| Event Extractor | ✅ Tamamlandı |
| ESG Model + Tagged ESG | ✅ Tamamlandı |
| Elimination by Combination | ✅ Tamamlandı |
| AI Analyzer | 📅 Hafta 8 |
| Playwright Executor | 📅 Hafta 10 |
| Popup UI | 📅 Hafta 12 |

---

## Örnek Çıktı
```
✅ Feature: E-Commerce Shopping Flow
   5 senaryo parse edildi.

─── Senaryo → Event Dizisi ───
  [login01] login page → enter username → enter password → click login → atHome
  [cart01]  atHome → select product list → click on a product → productPage
  [cart02]  productPage → select amount → add to cart → shoppingCart
  [check01] shoppingCart → proceed checkout → enter details → confirm → orderConfirmed
  [acc03]   atHome → navigate to orders → see orders → orderDetail

⚠️  EKSİK BDAT SINYALI:
   → #orderConfirmed için eksik senaryo!
   → #orderDetail için eksik senaryo!
```
