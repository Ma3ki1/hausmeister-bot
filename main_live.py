"""
main_live.py
------------
Live-Modus des Hausmeister-Bots:
  1) Verbindet sich zum echten Mail-Postfach (IMAP)
  2) Holt alle ungelesenen Mails
  3) Klassifiziert + bucht ggf. Termin
  4) Versendet eine echte Antwort-Mail (SMTP)
  5) Protokolliert alles in data/tickets.xlsx und data/outbox.xlsx

DRY_RUN-Schalter in .env steuert, ob wirklich gesendet wird.

Aufruf einmalig:
    python3 main_live.py

Aufruf in Schleife (alle 15s) -> siehe watcher.py
"""

from __future__ import annotations

import logging
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

import calendar_manager
import classifier
import google_calendar
import mailer
import responder

BASE = Path(__file__).parent
DATA = BASE / "data"
LOGS = BASE / "logs"
DATA.mkdir(exist_ok=True)
LOGS.mkdir(exist_ok=True)

TICKETS_PATH = DATA / "tickets.xlsx"
OUTBOX_PATH  = DATA / "outbox.xlsx"
LOG_PATH     = LOGS / f"live_{datetime.now():%Y%m%d_%H%M%S}.log"

console = Console()

TICKET_HEADER = [
    "Ticket_ID", "Empfangen_am", "Absender", "Mail", "Betreff",
    "Kategorie", "Prioritaet", "Vor_Ort", "Vermieter",
    "Termin_ID", "Antwort_Template", "Versand_Status",
]
OUTBOX_HEADER = [
    "Ticket_ID", "Erstellt_am", "An_Name", "An_Mail",
    "Betreff", "Body", "Versendet",
]


# ---------------------------------------------------------------------------
def setup_logging() -> logging.Logger:
    logger = logging.getLogger("hausmeister-bot-live")
    logger.setLevel(logging.INFO)
    if logger.handlers:
        return logger
    fmt = logging.Formatter("%(asctime)s | %(levelname)-5s | %(message)s",
                            datefmt="%Y-%m-%d %H:%M:%S")
    fh = logging.FileHandler(LOG_PATH, encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(fh)
    return logger


def _new_workbook(header: list[str]) -> Workbook:
    wb = Workbook()
    ws = wb.active
    ws.append(header)
    fill = PatternFill("solid", fgColor="1F4E78")
    font = Font(bold=True, color="FFFFFF")
    for col in range(1, len(header) + 1):
        c = ws.cell(row=1, column=col)
        c.fill = fill; c.font = font
        c.alignment = Alignment(horizontal="center")
    ws.freeze_panes = "A2"
    return wb


def _ensure_workbook(path: Path, header: list[str]) -> None:
    if not path.exists():
        _new_workbook(header).save(path)


def _next_ticket_id(ws) -> int:
    n = 1
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r and r[0] and str(r[0]).startswith("TCK-"):
            try:
                n = max(n, int(str(r[0])[4:]) + 1)
            except ValueError:
                pass
    return n


# ---------------------------------------------------------------------------
def run_once() -> dict:
    logger = setup_logging()

    mode = "[bold red]LIVE-VERSAND[/bold red]" if not mailer.DRY_RUN \
           else "[yellow]DRY-RUN (kein Versand)[/yellow]"
    gcal = "[green]Google Calendar aktiv[/green]" if google_calendar.is_available() \
           else "[grey50]Excel-Kalender (Google Calendar nicht aktiv)[/grey50]"
    console.print(Panel.fit(
        f"[bold cyan]Hausmeister-Bot LIVE-MODUS[/bold cyan]\n"
        f"Mailbox:  {mailer.MAIL_USER or '(nicht gesetzt!)'}\n"
        f"Modus:    {mode}\n"
        f"Kalender: {gcal}",
        border_style="cyan",
    ))

    if not mailer.MAIL_USER or not mailer.MAIL_PASS:
        console.print("[red]FEHLER:[/red] .env-Datei fehlt oder unvollstaendig.")
        console.print("Bitte .env.example nach .env kopieren und ausfuellen.")
        return {}

    rules = classifier.load_rules()
    logger.info(f"Regeln geladen: {len(rules)}")

    try:
        inbox = mailer.fetch_unseen()
    except Exception as e:
        logger.exception("IMAP-Fehler")
        console.print(f"[red]IMAP-Fehler:[/red] {e}")
        return {}

    console.print(f"Ungelesene Mails: [bold]{len(inbox)}[/bold]")
    if not inbox:
        return {"gesamt": 0}

    _ensure_workbook(TICKETS_PATH, TICKET_HEADER)
    _ensure_workbook(OUTBOX_PATH,  OUTBOX_HEADER)
    tickets_wb = load_workbook(TICKETS_PATH)
    outbox_wb  = load_workbook(OUTBOX_PATH)
    tickets_ws = tickets_wb.active
    outbox_ws  = outbox_wb.active
    next_ticket = _next_ticket_id(tickets_ws)

    stats = {"gesamt": len(inbox), "notfaelle": 0, "termine_gebucht": 0,
             "vermieter_faelle": 0, "selbsthilfe": 0, "versendet": 0,
             "fehler": 0}

    live_table = Table(title="Verarbeitung")
    live_table.add_column("Ticket", style="cyan")
    live_table.add_column("Absender")
    live_table.add_column("Betreff")
    live_table.add_column("Kategorie")
    live_table.add_column("Prio", justify="center")
    live_table.add_column("Aktion")

    for mail in inbox:
        try:
            cls = classifier.classify(mail.subject, mail.body, rules)

            termin = None
            termin_id = ""

            if cls["ist_notfall"]:
                stats["notfaelle"] += 1
            elif cls["ist_vermieter_zustaendig"]:
                stats["vermieter_faelle"] += 1
            elif cls["vor_ort_noetig"] and not cls["ist_termin_verwaltung"]:
                slot = calendar_manager.find_next_slot(cls["prioritaet"])
                if slot:
                    appt = calendar_manager.book(
                        mieter=mail.from_name,
                        adresse="(Adresse aus Stammdaten)",
                        problem=mail.subject,
                        kategorie=cls["kategorie"],
                        prioritaet=cls["prioritaet"],
                        slot=slot,
                    )
                    if appt:
                        termin = {
                            "datum":   appt.datum,
                            "uhrzeit": appt.uhrzeit,
                            "dauer":   appt.dauer,
                        }
                        termin_id = appt.termin_id
                        stats["termine_gebucht"] += 1

                        # Zusaetzlich in Google Calendar eintragen (wenn aktiv)
                        if google_calendar.is_available():
                            try:
                                ev = google_calendar.insert_event(
                                    summary=f"[{cls['kategorie']}] {mail.subject}",
                                    description=(
                                        f"Ticket: {termin_id}\n"
                                        f"Mieter: {mail.from_name} <{mail.from_email}>\n\n"
                                        f"Anfrage:\n{mail.body[:500]}"
                                    ),
                                    start=appt.as_dt(),
                                    duration_min=appt.dauer,
                                    location="(Adresse aus Stammdaten)",
                                    attendees=[mail.from_email],
                                )
                                if ev:
                                    logger.info(f"  Google Calendar: {ev.get('htmlLink')}")
                                    stats.setdefault("google_termine", 0)
                                    stats["google_termine"] += 1
                            except Exception as e:
                                logger.warning(f"Google Calendar Insert fehlgeschlagen: {e}")
            else:
                stats["selbsthilfe"] += 1

            tid = f"TCK-{next_ticket:04d}"; next_ticket += 1

            antwort = responder.build_response(
                cls, mail.from_name, termin, ticket_id=tid,
                original_mail=f"{mail.subject}\n{mail.body}",
            )

            result = mailer.send_reply(
                to_email=mail.from_email,
                subject=f"Re: {mail.subject}",
                body=antwort["body"],
                in_reply_to=mail.message_id or None,
            )

            versand_status = "VERSENDET" if result["sent"] else f"DRY-RUN ({result['reason']})"
            if result["sent"]:
                stats["versendet"] += 1

            tickets_ws.append([
                tid,
                mail.received_at.strftime("%Y-%m-%d %H:%M:%S"),
                mail.from_name, mail.from_email, mail.subject,
                cls["kategorie"], cls["prioritaet"],
                "ja" if cls["vor_ort_noetig"] else "nein",
                "ja" if cls["ist_vermieter_zustaendig"] else "nein",
                termin_id, antwort["template_used"], versand_status,
            ])
            outbox_ws.append([
                tid,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                mail.from_name, mail.from_email,
                f"Re: {mail.subject}", antwort["body"],
                "ja" if result["sent"] else "nein (DRY_RUN)",
            ])

            prio_str = {3: "[red]3[/red]", 2: "[yellow]2[/yellow]", 1: "1"}.get(
                cls["prioritaet"], str(cls["prioritaet"]))
            aktion = ("NOTFALL-Mail" if cls["ist_notfall"] else
                      "Vermieter-Hinweis" if cls["ist_vermieter_zustaendig"] else
                      f"Termin {termin_id}" if termin_id else
                      "Selbsthilfe-Mail")
            live_table.add_row(tid, mail.from_name[:18],
                               mail.subject[:30], cls["kategorie"],
                               prio_str, aktion)

            logger.info(f"{tid} {mail.from_email} | {mail.subject[:40]} -> "
                        f"{cls['kategorie']}/P{cls['prioritaet']} | "
                        f"{antwort['template_used']} | {versand_status}")

        except Exception as e:
            stats["fehler"] += 1
            logger.exception(f"Fehler bei {mail.from_email}: {e}")
            console.print(f"[red]Fehler:[/red] {mail.from_email}: {e}")

    tickets_wb.save(TICKETS_PATH)
    outbox_wb.save(OUTBOX_PATH)

    console.print(live_table)
    summary = Table(title="\nZusammenfassung", title_style="bold cyan")
    summary.add_column("Kennzahl", style="cyan")
    summary.add_column("Wert", justify="right", style="bold")
    summary.add_row("Verarbeitete Mails", str(stats["gesamt"]))
    summary.add_row("[red]Notfaelle[/red]", str(stats["notfaelle"]))
    summary.add_row("Termine gebucht", str(stats["termine_gebucht"]))
    summary.add_row("[yellow]Vermieter-Faelle[/yellow]", str(stats["vermieter_faelle"]))
    summary.add_row("Selbsthilfe-Mails", str(stats["selbsthilfe"]))
    summary.add_row("[green]Tatsaechlich versendet[/green]", str(stats["versendet"]))
    if stats["fehler"]:
        summary.add_row("[red]Fehler[/red]", str(stats["fehler"]))
    console.print(summary)
    console.print(f"\nLog: {LOG_PATH}\n")
    return stats


if __name__ == "__main__":
    run_once()
