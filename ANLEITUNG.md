# Hausmeister-Bot — Master-Anleitung von 0 bis Demo

Diese Anleitung fuehrt dich **Schritt fuer Schritt von Null bis zur fertigen
Live-Demo** vor dem Professor. Geh sie einfach von oben nach unten durch.
Nichts ueberspringen. Am Ende kannst du eine echte Mail an deinen Bot
schicken und der antwortet automatisch + traegt einen Termin in Google
Calendar ein.

**Realistisch eingeplante Zeit:** 60–90 Minuten reine Arbeit, plus 10 Minuten
fuer Google-Account-Verifikationen. Du kannst alles in einer Session machen.

---

## Inhaltsverzeichnis

- **Phase 0** — Voraussetzungen checken (5 Min)
- **Phase 1** — Python und Pakete installieren (10 Min)
- **Phase 2** — Excel-Demo testen (offline, kein Internet noetig, 5 Min)
- **Phase 3** — Gmail-Konto einrichten + App-Passwort (15 Min)
- **Phase 4** — Live-Modus mit echten Mails testen (10 Min)
- **Phase 5** — Google Calendar verbinden (20 Min)
- **Phase 6** — Master-Demo durchspielen (15 Min)
- **Phase 7** — Folien fuer die Praesentation (optional)
- **Phase 8** — Troubleshooting / haeufige Fehler

---

## Phase 0 — Voraussetzungen

Du brauchst:
- [ ] Einen Mac (Anleitung ist fuer macOS, Windows geht aehnlich)
- [ ] **Antigravity** installiert
- [ ] Den Ordner `~/Desktop/hausmeister-bot` (ist schon da, wenn du der
      bisherigen Anleitung gefolgt bist)
- [ ] Internet-Verbindung (fuer Pakete, Mail, Calendar)
- [ ] Ein **neues Google-Konto** fuer den Bot — z.B.
      `hausmeister.bot.demo@gmail.com`. NICHT dein privates Konto nehmen.

> Warum ein eigenes Konto? Damit du es nach dem Praktikum sauber wieder
> loeschen oder Zugriff entziehen kannst, ohne deine privaten Daten zu
> riskieren.

---

## Phase 1 — Python + Pakete

### 1.1 Pruefen, ob Python schon da ist
Antigravity oeffnen → unten Terminal oeffnen (Menue **Terminal → New
Terminal** oder `Ctrl + ` ` ).

Tippen:
```
python3 --version
```

- **Antwort `Python 3.12.4` o.ae.** → super, weiter mit 1.2
- **Antwort `command not found`** → Python installieren:
  - Browser: `https://www.python.org/downloads/`
  - Grossen gelben Button klicken, Installer ausfuehren
  - Terminal schliessen + neu oeffnen
  - Nochmal `python3 --version` pruefen

### 1.2 In den Bot-Ordner wechseln
```
cd ~/Desktop/hausmeister-bot
```

### 1.3 Alle Pakete installieren
```
pip3 install -r requirements.txt
```

Das dauert 30–60 Sekunden und installiert:
- `openpyxl` (Excel)
- `rich` (huebsche Konsolen-Ausgabe)
- `python-dateutil`
- `google-api-python-client`, `google-auth-oauthlib` (fuer Calendar)

Bei Fehler `pip3: command not found`:
```
python3 -m pip install -r requirements.txt
```

### 1.4 Test-Daten neu erzeugen
```
python3 seed_data.py
```

Sollte ausgeben:
```
  -> data/keywords.xlsx  (211 Keywords)
  -> data/test_emails.xlsx  (26 Test-Mails)
  -> data/calendar.xlsx  (3 vorbelegte Termine)
```

---

## Phase 2 — Excel-Demo (offline)

Hier testest du, dass die Logik prinzipiell laeuft, OHNE dass du dich um
Mail oder Internet kuemmern musst. Wenn das hier funktioniert, ist der
Kern fertig.

### 2.1 Bot laufen lassen
```
python3 main.py
```

Erwartete Ausgabe: bunte Tabelle mit:
- Eingehende Mails: 26
- Notfaelle: 4
- Termine gebucht: 15
- An Vermieter weitergeleitet: 3
- Mit Selbsthilfe beantwortet: 2
- Manuell zu pruefen: 0

### 2.2 Output anschauen
Im Finder oeffnen:
- `~/Desktop/hausmeister-bot/data/outbox.xlsx` — die generierten Antworten
- `~/Desktop/hausmeister-bot/data/tickets.xlsx` — Audit-Protokoll
- `~/Desktop/hausmeister-bot/data/calendar.xlsx` — neue Termine

Sieh dir **mindestens diese 3 Antworten** an:
- Familie Yilmaz (Gasgeruch) → sofortige 112-Mail
- Anna Schmidt (WC verstopft) → Saugglocke-Tipp, kein Termin
- Lisa Wagner (Heizung) → Terminvorschlag mit Datum

**Wenn das alles passt: Kern funktioniert. Weiter zu Phase 3.**

---

## Phase 3 — Gmail-Konto einrichten

### 3.1 Konto anlegen (falls noch nicht da)
1. Browser: `https://accounts.google.com/signup`
2. Vorname / Name eingeben
3. Adresse: `hausmeister.bot.demo@gmail.com` (oder beliebig anderes)
4. Sicheres Passwort waehlen → notieren
5. Handynummer + Geburtsdatum eingeben → Konto erstellen

### 3.2 Zwei-Faktor-Authentisierung aktivieren
*Ohne 2FA verweigert Google App-Passwoerter.*

1. Mit dem Bot-Konto auf `https://myaccount.google.com/security` gehen
2. **"2-Step Verification"** anklicken → **"Get started"**
3. Handynummer eingeben → SMS-Code bestaetigen → fertig

### 3.3 App-Passwort generieren
*Das ist der lange Code, den der Bot statt deines Passworts nutzt.*

1. `https://myaccount.google.com/apppasswords`
2. App-Name eingeben: `Hausmeister-Bot`
3. **"Erstellen"** klicken
4. Es erscheint ein 16-Zeichen-Code (vier 4er-Gruppen, getrennt durch Leerzeichen)
5. **KOPIEREN** — der wird nur einmal angezeigt
6. **Wichtig:** Die Leerzeichen kannst du beim Einfuegen ignorieren

### 3.4 IMAP in Gmail aktivieren
*Damit der Bot ueberhaupt Mails lesen kann.*

1. Bei Gmail einloggen (mit dem Bot-Konto)
2. Zahnrad oben rechts → **"Alle Einstellungen anzeigen"**
3. Tab **"Weiterleitung und POP/IMAP"**
4. Bei "IMAP-Zugriff": **"IMAP aktivieren"** auswaehlen
5. Unten: **"Aenderungen speichern"**

### 3.5 .env-Datei anlegen
Im Antigravity-Terminal:
```
cd ~/Desktop/hausmeister-bot
cp .env.example .env
```

Dann `.env` in Antigravity oeffnen (Explorer-Liste links) und ausfuellen:

```
MAIL_USER=hausmeister.bot.demo@gmail.com
MAIL_PASS=abcdabcdabcdabcd
MAIL_FROM_NAME=Hausmeister Bot

IMAP_HOST=imap.gmail.com
IMAP_PORT=993
SMTP_HOST=smtp.gmail.com
SMTP_PORT=465

DRY_RUN=true
```

> **DRY_RUN=true** ist sicher: keine echten Mails gehen raus, aber alles
> wird protokolliert. Erst nach erfolgreichem Test auf `false` stellen.

### 3.6 Verbindung testen
```
python3 mailer.py
```

Erwartete Ausgabe:
```
Konfiguration:
  IMAP_HOST = imap.gmail.com:993
  ...
  MAIL_USER = hausmeister.bot.demo@gmail.com
  MAIL_PASS = (gesetzt)
  DRY_RUN   = True

0 ungelesene Mail(s) im Postfach.
```

- **Fehler `AUTHENTICATIONFAILED`** → App-Passwort falsch oder IMAP nicht
  aktiviert. Schritt 3.3 und 3.4 nochmal pruefen.
- **Fehler `Name or service not known`** → kein Internet.

---

## Phase 4 — Live-Modus mit echten Mails

### 4.1 Erste Test-Mail von deinem privaten Postfach
Aus deinem privaten Mail-Konto (egal welches) schick eine Mail an die
Bot-Adresse:

- **An:** `hausmeister.bot.demo@gmail.com`
- **Betreff:** `WC verstopft`
- **Body:** `Hallo, meine Toilette ist seit gestern verstopft.`

Senden.

### 4.2 Bot abholen lassen
```
python3 main_live.py
```

Erwartete Ausgabe:
- "Ungelesene Mails: 1"
- Tabelle mit Ticket TCK-XXXX, Anna Schmidt, WC verstopft, Sanitaer P2
- Aktion: Selbsthilfe-Mail
- Vermerkt: "DRY-RUN (kein Versand)"

### 4.3 Outbox kontrollieren
Oeffne `data/outbox.xlsx` — da steht die Antwort, die der Bot SENDEN WUERDE.
Pruefe ob die Antwort sinnvoll ist.

### 4.4 Echten Versand aktivieren
In `.env`:
```
DRY_RUN=false
```

Datei speichern. Erneut:
```
python3 main_live.py
```

Diesmal:
- Tabelle zeigt "VERSENDET"
- In deinem privaten Postfach landet die Antwort

### 4.5 Watcher fuer kontinuierlichen Betrieb
```
python3 watcher.py 10
```

Das laeuft jetzt dauerhaft und prueft alle 10 Sekunden auf neue Mails.
Stoppen mit **Strg+C**.

Schick aus deinem Handy eine Mail an `hausmeister.bot.demo@gmail.com` —
innerhalb von 10 Sekunden kommt die Antwort zurueck.

---

## Phase 5 — Google Calendar verbinden

Nach dieser Phase erscheinen gebuchte Termine automatisch im Google
Kalender deines Bot-Kontos. Sichtbar auf jedem Geraet.

### 5.1 Google-Cloud-Projekt
1. Browser: `https://console.cloud.google.com/`
2. Mit dem **Bot-Konto** anmelden (nicht privat!)
3. Oben links Projekt-Dropdown → **"Neues Projekt"**
4. Name: `Hausmeister-Bot` → **Erstellen**
5. Warten, bis das Projekt aktiv ist (oben links taucht es auf)

### 5.2 Calendar API aktivieren
1. Links Menue → **"APIs und Dienste"** → **"Bibliothek"**
2. **"Google Calendar API"** suchen → anklicken → **"Aktivieren"**
3. Warten, bis "API aktiviert" angezeigt wird

### 5.3 OAuth-Zustimmungsbildschirm einrichten
1. Links → **"APIs und Dienste"** → **"OAuth-Zustimmungsbildschirm"**
2. User Type: **"Extern"** → **Erstellen**
3. **App-Informationen:**
   - App-Name: `Hausmeister-Bot Demo`
   - User-Support-E-Mail: deine Bot-Mail
   - Entwicklerkontakt-E-Mail: deine Bot-Mail
4. **"Speichern und fortfahren"**
5. Naechste Seiten einfach durchklicken (Scopes/Optionen kannst du leer lassen)
6. Bei **"Testnutzer"**:
   - **"+ Add Users"** → deine Bot-Mail eintragen
   - **"Speichern und fortfahren"**

### 5.4 OAuth-Client-ID erstellen
*Wichtig: Application Type muss **Desktop app** sein!*

1. Links → **"APIs und Dienste"** → **"Anmeldedaten"**
2. Oben: **"+ Anmeldedaten erstellen"** → **"OAuth-Client-ID"**
3. Application Type: **"Desktop app"** auswaehlen
4. Name: `Hausmeister-Bot`
5. **"Erstellen"**
6. Popup erscheint mit der Client-ID → Button **"JSON HERUNTERLADEN"** klicken
7. Datei wird heruntergeladen, z.B. `client_secret_xxxx.json`

### 5.5 credentials.json in den Bot-Ordner
1. Im Finder die heruntergeladene Datei umbenennen in **`credentials.json`**
2. Verschieben nach `~/Desktop/hausmeister-bot/`
3. Pruefen mit Terminal:
   ```
   ls ~/Desktop/hausmeister-bot/credentials.json
   ```
   sollte den Pfad zurueckgeben.

### 5.6 Erste Autorisierung
```
python3 google_calendar.py
```

Was passiert:
1. Es oeffnet sich automatisch ein Browser-Tab.
2. Mit dem **Bot-Konto** einloggen.
3. Warnung **"Google hat diese App nicht verifiziert"** erscheint.
   - **"Erweitert"** klicken
   - **"Hausmeister-Bot Demo (unsicher)"** klicken
4. Berechtigung **"Kalender bearbeiten"** zulassen
5. Browser zeigt: "The authentication flow has completed."
6. Zurueck im Terminal: ein Test-Termin wird in 1 Stunde angelegt.
7. **Pruefen:** `https://calendar.google.com/` im Bot-Konto öffnen — der Test-Termin steht da.

Im Bot-Ordner ist jetzt zusaetzlich eine Datei **`token.json`**. Die
solltest du NICHT loeschen — sie speichert deinen Login.

### 5.7 Integration testen
```
python3 main_live.py
```

Im Panel oben siehst du jetzt: **"Google Calendar aktiv"**.

Schick aus deinem Handy testweise:
- **Betreff:** "Heizung wird nicht warm"
- **Body:** "Hi, die Heizung im Wohnzimmer ist seit gestern kalt."

Nach `python3 main_live.py`:
- Antwort kommt im privaten Postfach an
- **Im Google Kalender erscheint ein neuer Termin!**
- Auch in `data/calendar.xlsx`

---

## Phase 6 — Master-Demo durchspielen

### 6.1 Vorbereitung (Tag vor Praesentation)
- [ ] `pip3 install -r requirements.txt` erneut, um sicherzustellen
- [ ] `python3 seed_data.py` einmal laufen
- [ ] `python3 main_live.py` einmal laufen (loescht Test-Mails aus dem Postfach)
- [ ] Postfach leer? (alle alten Mails geloescht oder als gelesen markiert)
- [ ] Google Calendar leer? (eventuelle Test-Termine loeschen)
- [ ] `.env`: `DRY_RUN=false`

### 6.2 Direkt vor der Praesentation
1. Geraet: Laptop mit dem Bot, Handy mit dem privaten Mail-Konto
2. Browser-Tabs vorbereiten:
   - Tab 1: Gmail des Bot-Kontos (im Eingang sieht man, was reinkommt)
   - Tab 2: Gmail deines privaten Postfachs (zeigt die Antworten)
   - Tab 3: `https://calendar.google.com/` mit Bot-Konto
3. Antigravity oeffnen, Terminal-Panel vorbereiten

### 6.3 Demo-Drehbuch (5 Minuten)

**Folie:** *"Wir zeigen jetzt live, wie unser Bot Mieter-Anfragen beantwortet."*

**Aktion 1 — Watcher starten**
```
python3 watcher.py 10
```
Auf Beamer projizieren. Im Panel erkennt man: Mailbox angezeigt,
LIVE-VERSAND aktiv, Google Calendar aktiv.

**Aktion 2 — Standardfall (Selbsthilfe)**
*"Ich spiele einen Mieter. Ich schicke aus meinem Handy folgende Mail."*

Vom Handy:
- An: hausmeister.bot.demo@gmail.com
- Betreff: **Wasserhahn tropft**
- Body: *"Hallo, mein Kuechenhahn tropft seit ein paar Tagen."*

Auf Beamer warten — nach ~10 Sek erscheint im Terminal:
```
TCK-0001 | Marki Ebert | Wasserhahn tropft | Sanitaer | 1 | Selbsthilfe-Mail
```

Auf dem privaten Postfach (Tab 2) zeigt sich die eingehende Antwort mit
Selbsthilfe-Tipps.

**Aktion 3 — Vor-Ort-Termin (mit Google Calendar)**

Handy:
- Betreff: **Heizung wird nicht warm**
- Body: *"Die Heizung im Schlafzimmer ist seit gestern kalt."*

Nach ~10 Sek:
- Antwort mit Terminvorschlag im Postfach
- Wechsel zu Tab 3 (Google Calendar) → **neuer Termin** erscheint live

**Aktion 4 — Notfall**

Handy:
- Betreff: **GASGERUCH IM TREPPENHAUS**
- Body: *"Es riecht stark nach Gas."*

Nach ~10 Sek: Sofortige Notfall-Mail mit 112 und Gas-Notdienst.
KEIN Termin im Kalender — Notdienst uebernimmt.

**Aktion 5 — Vermieter-Fall**

Handy:
- Betreff: **Schimmel im Bad**
- Body: *"Ich habe an der Decke Schimmel entdeckt."*

Antwort: Hinweis auf Hausverwaltung. Bot schickt den Hausmeister NICHT raus.

**Abschluss**
Stoppe den Watcher mit Strg+C, oeffne `data/tickets.xlsx` → komplettes
Audit-Protokoll der letzten Minuten.

### 6.4 Backup-Plan
Falls Internet oder Gmail nicht funktioniert:
```
python3 main.py
```
Das laeuft komplett offline auf den 26 vorgefertigten Mails und zeigt
dieselbe Logik. Niemals ohne Backup auf eine Demo gehen.

---

## Phase 7 — Folien

Soll ich dir die 6 Folien als fertige .pptx-Datei machen? Dann
schreib einfach: **"Mach mir die Folien"**.

Die Folien sollten enthalten:
1. **Titel** — Hausmeister-Bot RPA-Demonstrator, Team
2. **Use Case** — Problem, Ausgangslage, warum geeignet
3. **Wirtschaftlichkeit** — siehe README.md → 7.000 €/Jahr pro Hausmeister
4. **Human Path vs. Robo Path** — Vergleich Tabelle
5. **Demo-Screenshots** — Terminal-Output, Outbox, Calendar
6. **Limitationen + Ausblick** — Keyword-basiert, DSGVO, naechster Schritt LLM

---

## Phase 8 — Troubleshooting

### "command not found: python"
→ Auf macOS gibt es nur `python3`. Immer `python3` und `pip3` benutzen.

### "AUTHENTICATIONFAILED" beim Mail-Login
→ Wahrscheinlich falsches App-Passwort. Neu generieren unter
`https://myaccount.google.com/apppasswords` und in `.env` eintragen.

### "Module not found: openpyxl"
```
pip3 install --break-system-packages openpyxl rich python-dateutil google-api-python-client google-auth-oauthlib
```

### "Bot reagiert nicht auf neue Mails"
- IMAP in Gmail wirklich aktiviert? (Phase 3.4)
- Pruefen ob neue Mail wirklich UNGELESEN ist (Gmail zeigt fett)
- Pruefen ob `python3 mailer.py` 0 statt 1 Mails sagt → dann hat das
  Postfach die Mail noch nicht. 15 Sek warten.

### Google Calendar Authentifizierung schlaegt fehl
- credentials.json muss Application Type **"Desktop app"** sein
- Beim OAuth-Bildschirm muss deine Bot-Mail als **Testnutzer** eingetragen sein
- Bei Fehler: `token.json` loeschen und nochmal `python3 google_calendar.py`

### "Mail kommt nicht von der richtigen Adresse beim Versand"
→ In `.env`: `MAIL_USER=` ist die Absenderadresse. Pruefen.

### "Es kommt eine alte Mail nicht durch"
→ Antigravity erkennt sie als "gelesen". Im Gmail-Postfach manuell auf
"als ungelesen markieren" → erneut versuchen.

### Watcher reagiert traege
→ `python3 watcher.py 5` (alle 5 Sekunden statt 15).

---

## Dateien im Projekt

```
hausmeister-bot/
├── ANLEITUNG.md           <- diese Datei
├── README.md              <- Kurzfassung
├── SETUP_LIVE.md          <- detailliertes Setup (Backup-Info)
├── requirements.txt       <- Pakete
├── .env.example           <- Vorlage fuer Zugangsdaten
├── .env                   <- DEINE Zugangsdaten (nie teilen!)
├── .gitignore
│
├── seed_data.py           <- Test-Daten + Keywords erzeugen
├── classifier.py          <- 211 Keywords, robuste Wortstamm-Logik
├── responder.py           <- 24 Antwort-Templates
├── calendar_manager.py    <- Excel-Kalender mit Prio-SLA
├── google_calendar.py     <- Google-Kalender-Anbindung (optional)
├── mailer.py              <- IMAP-Lesen + SMTP-Senden
│
├── main.py                <- Offline-Demo (Excel-basiert)
├── main_live.py           <- Live-Bot (echte Mails + Calendar)
├── watcher.py             <- Endlos-Modus, alle X Sek pruefen
├── dashboard.py           <- huebsche Live-Uebersicht
│
├── credentials.json       <- Google OAuth (selbst herunterladen!)
├── token.json             <- wird beim ersten Calendar-Auth erzeugt
│
├── data/
│   ├── keywords.xlsx       <- 211 Regeln (vom Bot gelesen)
│   ├── test_emails.xlsx    <- 26 Beispiel-Mails
│   ├── calendar.xlsx       <- lokaler Kalender (Excel-Backup)
│   ├── tickets.xlsx        <- Audit-Protokoll (vom Bot geschrieben)
│   └── outbox.xlsx         <- generierte Antworten
│
└── logs/
    └── run_*.log           <- Logfiles pro Lauf
```

---

## Schnell-Referenz (was wann ausfuehren)

| Zweck | Befehl |
|---|---|
| Daten neu erzeugen | `python3 seed_data.py` |
| Offline-Demo | `python3 main.py` |
| Klassifikator testen | `python3 classifier.py` |
| Kalender pruefen | `python3 calendar_manager.py` |
| Mail-Verbindung testen | `python3 mailer.py` |
| Google-Calendar testen | `python3 google_calendar.py` |
| Live-Bot einmal laufen lassen | `python3 main_live.py` |
| Live-Bot dauerhaft (Watcher) | `python3 watcher.py 10` |
| Dashboard | `python3 dashboard.py` |

---

## Sicherheits-Hygiene

Nach dem Praktikum:
- App-Passwort widerrufen: `https://myaccount.google.com/apppasswords`
- OAuth-App entfernen: `https://myaccount.google.com/permissions`
- Falls das Bot-Konto nicht mehr gebraucht wird: loeschen unter
  `https://myaccount.google.com/yourdata`

**Nie machen:**
- `.env`, `credentials.json`, `token.json` in Git oder Cloud hochladen
- App-Passwort in Screenshots zeigen
- Bot-Login mit anderen teilen

---

Bei Fragen: Frag einfach im Chat. Viel Erfolg bei der Praesentation!
