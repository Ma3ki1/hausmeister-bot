# Hausmeister-Bot — RPA-Demonstrator

Automatisierte Bearbeitung eingehender Mieter-Anfragen.
Praktikum **Information Systems II (536)**, HM Business School,
Sommersemester 2026.

---

## Was macht der Bot?

1. Liest eingehende Mieter-Mails (aus `data/test_emails.xlsx`).
2. Klassifiziert jede Mail nach **Kategorie** (Sanitär, Heizung, Elektro, …)
   und **Priorität** (1=niedrig, 2=mittel, 3=Notfall).
3. **Notfälle** (Gasgeruch, Rohrbruch, Brand, Stromschlag) → sofortige
   Sicherheits-Mail mit Notdienst-Nummern, keine Termin-Buchung.
4. **Vermieter-Fälle** (Schimmel, Malerarbeiten, defekte Fliesen) → Weiterleitung
   an die Hausverwaltung, der Hausmeister wird **nicht** geschickt.
5. **Selbsthilfe-Fälle** (tropfender Hahn, leichte Verstopfung) → automatische
   Antwort mit Anleitung, kein Termin.
6. **Vor-Ort-Fälle** → freier Slot im Kalender wird gesucht, Termin gebucht,
   Mieter bekommt Terminvorschlag.
7. **Termin-Verwaltung** (Absage / Verschiebung) → automatische Rückfrage.
8. Alles wird protokolliert: `data/tickets.xlsx`, `data/outbox.xlsx`,
   `data/calendar.xlsx`, `logs/run_*.log`.

---

## Setup (einmalig)

```bash
# 1) Dependencies installieren
pip install -r requirements.txt

# 2) Eingabe-Dateien erzeugen (keywords.xlsx, test_emails.xlsx, calendar.xlsx)
python seed_data.py
```

## Bot ausführen

```bash
python main.py
```

Output: bunte Konsolen-Tabelle mit Zusammenfassung + 4 Excel-Dateien aktualisiert.

## Dashboard ansehen

```bash
python dashboard.py
```

Zeigt die letzten Tickets und die nächsten Termine.

## Einzelne Module testen

```bash
python classifier.py          # 7 Testfälle durchklassifizieren
python responder.py           # Beispiel-Antwort generieren
python calendar_manager.py    # Aktuelle Termine + nächster freier Slot
```

---

## Projektstruktur

```
hausmeister-bot/
├── requirements.txt
├── README.md
├── seed_data.py            # erstellt keywords + test_emails + calendar
├── classifier.py           # Klassifikation (Kategorie + Priorität)
├── responder.py            # Templates für alle Antwort-Mails
├── calendar_manager.py     # Terminbuchung mit Prio-SLA
├── main.py                 # Hauptpipeline
├── dashboard.py            # Rich-Console-Übersicht
├── data/
│   ├── keywords.xlsx       # ~75 Regeln, vom Bot gelesen
│   ├── test_emails.xlsx    # 15 Beispiel-Mieter-Mails (Input)
│   ├── calendar.xlsx       # Terminkalender (wird vom Bot beschrieben)
│   ├── tickets.xlsx        # Ticket-Protokoll (Output)
│   └── outbox.xlsx         # generierte Antwort-Mails (Output)
└── logs/
    └── run_YYYYMMDD_HHMMSS.log
```

---

## Demo-Reihenfolge für die Präsentation

1. Excel-Tab `data/test_emails.xlsx` öffnen — die 15 Eingangs-Mails zeigen.
2. Im Terminal `python main.py` ausführen — die Live-Tabelle erscheint.
3. `data/outbox.xlsx` öffnen — Beispiel: Antwort auf Notfall (Gasgeruch) zeigt
   sofort 112 + Stadtwerke-Nummer; Antwort auf WC-Verstopfung enthält
   Selbsthilfe-Tipps.
4. `data/calendar.xlsx` öffnen — die neu gebuchten Termine sind drin
   (z.B. Heizung Lisa Wagner, Rauchmelder Peter Klein).
5. `data/tickets.xlsx` öffnen — vollständiges Audit-Protokoll mit
   Kategorie, Priorität, Template.
6. `python dashboard.py` als Closing zeigen.

---

## Wirtschaftlichkeit (Beispielrechnung)

Annahme: durchschnittlich **20 Anfragen pro Woche** an einen Hausmeister,
**12 Minuten** für Lesen + Antwort + Termin-Eintragung je Anfrage.

| Position                     | Wert                |
|------------------------------|---------------------|
| Anfragen pro Woche           | 20                  |
| Min/Anfrage manuell          | 12                  |
| Zeitaufwand/Woche            | 4 h                 |
| Personalkosten Hausmeister   | 35 €/h              |
| Einsparung/Woche             | **140 €**           |
| Einsparung/Jahr (50 Wochen)  | **≈ 7.000 €**       |
| Skalierung 10 Hausmeister    | **≈ 70.000 €/Jahr** |

Zusätzliche, nicht direkt monetäre Vorteile: schnellere Reaktionszeiten
(Sekunden statt Stunden), gleichbleibende Qualität, lückenloses Audit-Log.

---

## Limitationen

- **Keyword-basiert.** Kreativ formulierte Mails ("die Wand schwitzt") werden
  nicht erkannt. Nächster Schritt: LLM-Klassifikation (z.B. Gemini API).
- **Demo-Modus mit Excel** statt echtem IMAP. Für Produktivbetrieb müsste
  noch ein IMAP-Reader (z.B. mit `imapclient`) ergänzt werden.
- **DSGVO.** Mieter-Daten in lokaler Excel ist nicht produktionstauglich.
  Im realen Einsatz: verschlüsselte DB + Rollen-/Rechte-Konzept.
- **Adress-Stammdaten** sind aktuell hartcodiert. In echt: Anbindung an
  Hausverwaltungs-Software (z.B. Domus, Casavi).
- **Keine Eskalation per SMS.** Aktuell nur Mail-Antwort. Produktiv: bei
  Priorität 3 zusätzlich SMS/Push an Hausmeister-Handy.

---

## Beitragsnachweis (Beispiel — bitte anpassen)

| Teammitglied | Module                                   |
|--------------|------------------------------------------|
| Person A     | Use-Case-Recherche, Keyword-Regelwerk    |
| Person B     | `classifier.py`, Tests                   |
| Person C     | `responder.py`, Templates, Wortlaut      |
| Person D     | `calendar_manager.py`, `main.py`, Folien |
