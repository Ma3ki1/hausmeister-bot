# 🏠 Hausmeister-Bot — Intelligentes Ticket-System für Hausverwaltungen

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0+-000000?logo=flask&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-412991?logo=openai&logoColor=white)
![Google Calendar](https://img.shields.io/badge/Google_Calendar-Sync-4285F4?logo=googlecalendar&logoColor=white)

Automatisierte Bearbeitung eingehender Mieter-Anfragen per E-Mail.
Praktikum **Information Systems II (536)**, HM Business School, Sommersemester 2026.

![Architektur](Hausmeister-Bot_Architektur.png)

---

## ✨ Features

### Hybrid-Klassifikation (Keyword + KI)
- **516 Keyword-Regeln** mit Wortstamm-Matching und Umlaut-Normalisierung
- **GPT-4o-mini Fallback** für Umgangssprache, Dialekt, Tippfehler und unbekannte Anfragen
- **14 Kategorien**: Sanitär, Heizung, Elektro, Türen/Fenster, Küche, Schimmel, Aufzug, Müll, Schädlinge, Schlüssel, Außenbereich, Termin, Vermieter, Notfall
- **3 Prioritätsstufen** mit SLA-basierter Terminvergabe

### Intelligente Antwort-Generierung
- **30+ professionelle Antwort-Templates** inkl. Notfall-Sofortmaßnahmen, Selbsthilfe-Tipps und Vermieter-Weiterleitung
- **KI-Personalisierung** (optional): GPT formuliert Templates empathischer und persönlicher um
- Automatische Einbindung von Notdienst-Nummern, Buchungslinks und Kontaktdaten

### Automatische Terminverwaltung
- **Excel-Kalender** mit SLA-basierter Slot-Suche (Notfall→24h, Mittel→3 Tage, Niedrig→10 Tage)
- **Webbasiertes Buchungsportal** (Flask) – Mieter wählen Termine per Link selbst aus
- **Google Calendar Synchronisation** – Termine erscheinen direkt im Kalender des Hausmeisters

### Notfall-Erkennung
- Gas, Feuer, Wasser, Strom, Aufzug, Einbruch, Aussperrung, medizinische Notfälle
- **Sofortige Antwort** mit konkreten Notruf-Nummern und Handlungsanweisungen
- Keine Terminbuchung bei Notfällen – nur Sofortmaßnahmen

### Protokollierung & Compliance
- Ticket-System mit Auto-ID (TCK-0001, TCK-0002, ...)
- Vollständiges Audit-Log: `tickets.xlsx`, `outbox.xlsx`, `logs/`
- DRY_RUN-Modus für sicheres Testen ohne echten E-Mail-Versand

---

## 🏗️ Systemarchitektur

```
📧 E-Mail Eingang (IMAP/Gmail)
       │
       ▼
🔍 Klassifikation ──────────────────────────────────┐
   ├─ 1. Stufe: 516 Keyword-Regeln (kostenlos)      │
   └─ 2. Stufe: GPT-4o-mini Fallback (bei Bedarf)   │
       │                                             │
       ▼                                             │
🎫 Ticket-System                                     │
   ├─ Auto-ID (TCK-xxxx)                            │
   ├─ Kategorie + Priorität                         │
   └─ Notfall? → Sofort-Antwort                     │
       │                                             │
       ▼                                             │
📅 Kalender (SLA-basiert)                            │
   ├─ Prio 3 (Notfall) → innerhalb 24h              │
   ├─ Prio 2 (Mittel)  → innerhalb 3 Werktagen      │
   └─ Prio 1 (Niedrig) → innerhalb 10 Werktagen     │
       │                                             │
       ▼                                             │
📝 Antwort-Mail                                      │
   ├─ Template auswählen (30+)                       │
   ├─ KI-Personalisierung (optional)                 │
   └─ Buchungslink einfügen                          │
       │                                             │
       ▼                                             │
📊 Protokoll                                         │
   ├─ tickets.xlsx    (Audit-Log)                    │
   ├─ outbox.xlsx     (Versendete Mails)             │
   ├─ calendar.xlsx   (Terminkalender)               │
   └─ logs/           (Detail-Logs)                  │
```

---

## 🚀 Setup

### 1. Dependencies installieren
```bash
pip install -r requirements.txt
```

### 2. Konfiguration
```bash
cp .env.example .env
# .env bearbeiten: Mail-Credentials, OpenAI API-Key eintragen
```

### 3. Daten generieren
```bash
python seed_data.py
```

### 4. Bot ausführen

```bash
# Demo-Modus (Test-Mails aus Excel)
python main.py

# Live-Modus (echte Mails per IMAP)
python main_live.py

# Watcher (prüft alle 15 Sek. auf neue Mails)
python watcher.py 15

# Dashboard (Terminal-Übersicht)
python dashboard.py

# Booking-Server (Web-Terminbuchung)
python booking_server.py
```

---

## 📁 Projektstruktur

```
hausmeister-bot/
├── main.py                 # Hauptpipeline (Demo-Modus)
├── main_live.py            # Live-Modus (IMAP)
├── watcher.py              # Polling-Watcher für Echtzeit
├── classifier.py           # Keyword + KI-Klassifikation
├── responder.py            # 30+ Antwort-Templates
├── ai_engine.py            # OpenAI GPT Integration
├── calendar_manager.py     # Excel-Kalender + SLA
├── booking_server.py       # Flask Web-Buchungsportal
├── google_calendar.py      # Google Calendar Sync
├── mailer.py               # IMAP/SMTP Mail-Handler
├── dashboard.py            # Terminal-Dashboard (Rich)
├── seed_data.py            # 516 Keywords + Test-Daten
├── requirements.txt
├── .env.example            # Konfigurations-Vorlage
├── data/
│   ├── keywords.xlsx       # 516 Klassifikations-Regeln
│   ├── test_emails.xlsx    # 26 Test-Mails
│   ├── calendar.xlsx       # Terminkalender
│   ├── tickets.xlsx        # Ticket-Protokoll (generiert)
│   └── outbox.xlsx         # Versendete Mails (generiert)
└── logs/
    └── *.log               # Detail-Logs je Durchlauf
```

---

## 💰 Wirtschaftlichkeit

| Position                     | Wert                |
|------------------------------|---------------------|
| Anfragen pro Woche           | 20                  |
| Min/Anfrage manuell          | 12                  |
| Zeitaufwand/Woche            | 4 h                 |
| Personalkosten Hausmeister   | 35 €/h              |
| Einsparung/Woche             | **140 €**           |
| Einsparung/Jahr (50 Wochen)  | **≈ 7.000 €**       |
| Skalierung 10 Hausmeister    | **≈ 70.000 €/Jahr** |

KI-Kosten (GPT-4o-mini): ca. 0,5–1 Cent/Mail → ~10 €/Jahr bei 20 Mails/Woche.

---

## 🔧 Konfiguration (.env)

| Variable | Beschreibung |
|---|---|
| `MAIL_USER` | Gmail-Adresse des Bots |
| `MAIL_PASS` | Gmail App-Passwort |
| `DRY_RUN` | `true` = kein Versand (Test), `false` = Live |
| `OPENAI_API_KEY` | OpenAI Key für KI (optional) |
| `AI_ENABLED` | KI-Fallback an/aus |
| `AI_PERSONALIZE` | Antwort-Personalisierung an/aus |

---

## 📊 Demo-Reihenfolge für die Präsentation

1. **Architekturfolie** zeigen (dieses Bild oben)
2. `python main.py` im Terminal ausführen → Live-Tabelle mit 26 Mails
3. `data/outbox.xlsx` öffnen → Notfall-Antwort mit 112-Nummer zeigen
4. `data/calendar.xlsx` öffnen → automatisch gebuchte Termine
5. `data/tickets.xlsx` öffnen → vollständiges Audit-Log
6. **Live-Demo**: echte Mail an den Bot senden → Antwort kommt in <30 Sek.
7. **Booking-Server** zeigen: `python booking_server.py` → Web-Kalender öffnen
8. `python dashboard.py` als Abschluss

---

## ⚠️ Limitationen & Ausblick

| Limitation | Mögliche Lösung |
|---|---|
| Keyword-basiert (Hauptklassifikation) | ✅ GPT-Fallback bereits integriert |
| Keine Anhang-/Bildverarbeitung | Computer Vision (GPT-4 Vision) |
| Kein Multi-Turn-Dialog | Konversations-Tracking per Thread-ID |
| Excel statt Datenbank | SQLite/PostgreSQL Migration |
| Nur E-Mail | WhatsApp Business API, SMS Gateway |
| Keine Mieter-Stammdaten | Anbindung an Hausverwaltungs-Software |
