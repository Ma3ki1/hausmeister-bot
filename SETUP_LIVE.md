# Live-Modus einrichten (echte Mail + Google Calendar)

Dieses Dokument fuehrt Schritt fuer Schritt durch die Konfiguration des
**Live-Modus**, in dem der Bot:
- echte Mails aus einem Gmail-Postfach liest
- echte Antworten verschickt
- Termine direkt in Google Calendar eintraegt

Damit ist eine 1:1-Live-Demo vor dem Professor moeglich:
*"Ich schicke jetzt eine Mail an den Hausmeister-Bot ... und Sie sehen, wie er
in wenigen Sekunden antwortet und einen Termin in den Kalender legt."*

---

## Teil 1 — Gmail-Konto vorbereiten (ca. 10 Minuten)

### 1.1 Demo-Adresse anlegen
Lege ein dediziertes Gmail-Konto an (nicht dein privates Postfach):
**Beispiel:** `hausmeister.bot.demo@gmail.com`

Geh dafuer auf `https://accounts.google.com/signup` und lege das Konto an.

### 1.2 Zwei-Faktor-Authentisierung aktivieren
Ohne 2FA gibt Google keine App-Passwoerter heraus.

1. Auf `https://myaccount.google.com/security` gehen
2. Unter **"So melden Sie sich bei Google an"** auf **"2-Step Verification"** klicken
3. Mit der Handynummer durchfuehren

### 1.3 App-Passwort generieren
Diesen langen Code braucht der Bot statt deines normalen Passworts.

1. Auf `https://myaccount.google.com/apppasswords` gehen
2. App-Name eintragen: `Hausmeister-Bot`
3. **"Erstellen"** klicken
4. Den 16-stelligen Code KOPIEREN — er wird nur einmal angezeigt

### 1.4 IMAP in Gmail aktivieren
1. Gmail oeffnen → Zahnrad oben rechts → **"Alle Einstellungen anzeigen"**
2. Tab **"Weiterleitung und POP/IMAP"**
3. Bei IMAP: **"IMAP aktivieren"** auswaehlen
4. **"Aenderungen speichern"** unten klicken

### 1.5 .env-Datei anlegen
Im Ordner `hausmeister-bot`:

```
cp .env.example .env
```

Dann `.env` im Editor oeffnen und ausfuellen:

```
MAIL_USER=hausmeister.bot.demo@gmail.com
MAIL_PASS=abcdabcdabcdabcd                # das App-Passwort, OHNE Leerzeichen
MAIL_FROM_NAME=Hausmeister Bot
DRY_RUN=true
```

> **WICHTIG:** Erstmal mit `DRY_RUN=true` testen. Dann werden keine echten
> Mails verschickt - du siehst nur, was der Bot senden WUERDE.

### 1.6 Verbindung testen

```
python3 mailer.py
```

Erwartete Ausgabe:
```
Konfiguration:
  IMAP_HOST = imap.gmail.com:993
  SMTP_HOST = smtp.gmail.com:465
  MAIL_USER = hausmeister.bot.demo@gmail.com
  MAIL_PASS = (gesetzt)
  DRY_RUN   = True

0 ungelesene Mail(s) im Postfach.
```

Wenn `FEHLER beim Verbinden: ... AUTHENTICATIONFAILED` kommt → App-Passwort
falsch oder IMAP nicht aktiviert. Die Schritte 1.3 und 1.4 nochmal pruefen.

### 1.7 Erste Test-Mail schicken
1. Schick von deinem privaten Postfach eine Mail an die Bot-Adresse.
2. Beispiel-Betreff: *"WC ist verstopft"*
3. Beispiel-Text: *"Hallo, meine Toilette ist verstopft."*

Dann im Terminal:
```
python3 main_live.py
```

Du solltest sehen:
- 1 ungelesene Mail
- Ticket TCK-0001
- Antwort wurde in `data/outbox.xlsx` geschrieben (DRY-RUN!)

`data/outbox.xlsx` oeffnen und nachsehen, was geantwortet WUERDE.

### 1.8 Echten Versand aktivieren

In `.env` umstellen:
```
DRY_RUN=false
```

Nochmal `python3 main_live.py` → die Antwort landet jetzt im privaten Postfach.

---

## Teil 2 — Google Calendar verbinden (ca. 15 Minuten)

Optional, aber sehr eindrucksvoll fuer die Demo. Wenn das eingerichtet ist,
erscheint jeder gebuchte Termin sofort in Google Calendar — sichtbar auf
Handy, Laptop, ueberall.

### 2.1 Google-Cloud-Projekt anlegen
1. Auf `https://console.cloud.google.com/` gehen (mit dem **Bot-Konto** anmelden).
2. Oben links auf das Projekt-Dropdown → **"Neues Projekt"**.
3. Name: `Hausmeister-Bot` → **Erstellen**.

### 2.2 Google Calendar API aktivieren
1. In der Cloud Console links auf **"APIs und Dienste"** → **"Bibliothek"**.
2. **"Google Calendar API"** suchen → anklicken → **"Aktivieren"**.

### 2.3 OAuth-Zustimmungsbildschirm
1. **"APIs und Dienste"** → **"OAuth-Zustimmungsbildschirm"**.
2. User Type **"Extern"** waehlen → **Erstellen**.
3. App-Name: `Hausmeister-Bot Demo`
4. Support-Mail: deine Bot-Mail
5. Entwickler-Mail: deine Bot-Mail
6. **"Speichern und fortfahren"** auf allen weiteren Seiten.
7. Beim Schritt **"Testnutzer"** unbedingt deine Bot-Mail eintragen.

### 2.4 OAuth-Client-ID erstellen (DESKTOP-App!)
1. **"APIs und Dienste"** → **"Anmeldedaten"** → **"+ Anmeldedaten erstellen"**.
2. **"OAuth-Client-ID"** waehlen.
3. Application Type: **"Desktop app"** (wichtig!).
4. Name: `Hausmeister-Bot`.
5. **Erstellen** → es oeffnet sich ein Popup → **"JSON HERUNTERLADEN"**.
6. Die Datei umbenennen in **`credentials.json`** und in den Ordner
   `~/Desktop/hausmeister-bot/` legen.

### 2.5 Python-Pakete installieren

```
pip3 install -r requirements.txt
```

### 2.6 Erste Authentifizierung
```
python3 google_calendar.py
```

- Es oeffnet sich automatisch ein Browser-Fenster.
- Mit dem **Bot-Konto** einloggen (nicht mit dem privaten!).
- Warnung "Diese App ist nicht verifiziert" → **"Erweitert"** →
  **"Hausmeister-Bot Demo (unsicher)"**.
- Berechtigung zum Lesen/Schreiben des Kalenders erlauben.
- Zurueck im Terminal: ein Test-Termin wird in 1 Stunde angelegt.
- Es wird automatisch ein File **`token.json`** erstellt (dein Login-Token,
  damit du das nicht jedes Mal machen musst).

### 2.7 Im Bot aktivieren
Nichts weiter zu tun: `main_live.py` und `watcher.py` erkennen automatisch,
ob `credentials.json` da ist, und nutzen dann Google Calendar zusaetzlich
zum Excel-Kalender.

Du kannst die `.env` noch um diese Zeilen erweitern (optional):

```
GOOGLE_CALENDAR_ID=primary
GOOGLE_CALENDAR_TZ=Europe/Berlin
# Optional: Hausmeister bekommt jeden Termin per Mail eingeladen
GOOGLE_INVITE_HAUSMEISTER=
```

---

## Teil 3 — Live-Demo durchfuehren

### 3.1 Watcher starten (Demo-Modus)
```
python3 watcher.py 10
```

Das prueft alle 10 Sekunden das Postfach.

### 3.2 Vor der Demo testen
Schick aus deinem Handy 1-2 Mails an die Bot-Adresse. Pruefe:
- Antwort kommt zurueck (privates Postfach)?
- Termin erscheint in Google Calendar?
- Ticket in `data/tickets.xlsx`?

### 3.3 Drehbuch fuer die Praesentation
1. Du oeffnest am Beamer:
   - Antigravity mit dem laufenden `watcher.py`
   - Dein privates Mail-Postfach (im Browser)
   - Google Calendar (im Browser, gross)
2. Du sagst: *"Ich spiele jetzt einen Mieter. Ich schicke aus meinem
   Handy folgende Mail an den Hausmeister-Bot."*
3. Aus dem Handy schicken:
   - Mail 1 (Standard): *"Spüle in der Küche verstopft"*
   - Mail 2 (Notfall): *"Es riecht stark nach Gas im Treppenhaus!"*
   - Mail 3 (Vermieter): *"Schimmel an der Decke entdeckt."*
4. Innerhalb von 10 Sekunden zeigt der Watcher die Verarbeitung.
5. Antwortmail erscheint im privaten Postfach.
6. Beim ersten Fall: Termin erscheint in Google Calendar.

### 3.4 Notnagel: Backup-Demo
Falls das Internet zickt: `python3 main.py` (Excel-Modus) laeuft immer,
weil er keine Internet-Verbindung braucht. Damit zeigst du dieselbe Logik
auf 15 vorgefertigten Beispiel-Mails.

---

## Teil 4 — Aufraeumen vor / nach der Demo

```bash
# Test-Tickets und Outbox zuruecksetzen (vor der Praesentation):
rm -f data/tickets.xlsx data/outbox.xlsx logs/*.log

# Wieder mit frischen Daten starten:
python3 seed_data.py
```

> Hinweis: Termine, die in Google Calendar gelandet sind, bleiben dort -
> die musst du manuell loeschen, falls du nochmal von null starten willst.

---

## Sicherheits-Checkliste

- [ ] `.env` NIE in Git committen (`.gitignore` blockt das schon).
- [ ] `credentials.json` und `token.json` NIE in Git committen.
- [ ] App-Passwort niemals teilen oder in Screenshots zeigen.
- [ ] Nach dem Praktikum: App-Passwort widerrufen unter
      `https://myaccount.google.com/apppasswords`.
- [ ] Nach dem Praktikum: OAuth-Token widerrufen unter
      `https://myaccount.google.com/permissions`.
