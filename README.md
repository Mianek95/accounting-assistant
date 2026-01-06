# 📊 Accounting Assistant – Automatyzacja pracy biura rachunkowego

Lokalna aplikacja w Pythonie, która **automatyzuje przetwarzanie faktur PDF**, wykonuje **walidacje księgowe** i generuje **raport Excel gotowy do pracy w biurze rachunkowym**.

Projekt został zaprojektowany z myślą o **małych biurach rachunkowych (1–5 osób)** oraz księgowych obsługujących wielu klientów.

---

## 🎯 Co rozwiązuje ta aplikacja?

Biura rachunkowe tracą czas na:
- ręczne sprawdzanie faktur PDF
- kontrolę VAT i brutto
- wychwytywanie braków i błędów
- przygotowanie zestawień dla klientów

👉 **Accounting Assistant automatyzuje te czynności w jednym kroku.**

---

## ✅ Funkcjonalności (MVP)

- 📄 Parsowanie faktur PDF (bez OCR – szybkie i lokalne)
- 🔍 Walidacje księgowe:
  - VAT = netto × stawka
  - brutto = netto + VAT
  - brak wymaganych pól
  - duplikaty faktur
  - data poza miesiącem raportowym
- 📊 Raport Excel:
  - PODSUMOWANIE
  - FAKTURY
  - BŁĘDY
- 📁 Obsługa wielu klientów (folder = klient)
- ⚙️ Konfiguracja przez `config.yaml`
- 🔐 Przetwarzanie lokalne (RODO-safe)

---

## 📂 Struktura projektu

accounting_assistant/
│
├── input/
│ ├── klient_001/
│ │ └── faktura_01.pdf
│ └── klient_002/
│
├── output/
│ └── klient_001/
│ ├── parsed_invoices.csv
│ ├── validation_errors.csv
│ └── raport_2025_12.xlsx
│
├── src/
│ ├── main.py
│ ├── pdf_reader.py
│ ├── validators.py
│ └── report_excel.py
│
├── config.yaml
├── requirements.txt
└── README.md

JAK URUCHOMIĆ:

1. Pobieramy narzędzia do środowiska z pliku requirements.txt
    pip install -r requirements.txt

2. Przygotuj dane.
    * utwórz foldery klientów w katalogu "input/"
    * umieść faktury PDF do odpowiednich folderów
3. Uruchom aplikacje przy pomocy komend.
    cd src
    py main.py
4. Wynik
    * raporty i pliki kontrolne zostaną umieszczone w katalogu "output/"