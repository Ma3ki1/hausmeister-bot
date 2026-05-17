"""
main.py
-------
Hauptpipeline des Hausmeister-Bots.

Ablauf:
  1) Lese eingehende Mails aus data/test_emails.xlsx
  2) Klassifiziere jede Mail (Kategorie, Prioritaet, Notfall?)
  3) Bei Vor-Ort-Bedarf: Termin im Kalender buchen
  4) Antwort-Mail aus Template bauen
  5) Antwort in data/outbox.xlsx schreiben (statt echt zu versenden)
  6) Ticket in data/tickets.xlsx protokollieren
  7) Alles in logs/run.log protokollieren
  8) Zusammenfassung im Terminal anzeigen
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
import responder

# ---------------------------------------------------------------------------
# Pfade
# ---------------------------------------------------------------------------
BASE = Path(__file__).parent
DATA = BASE / "data"
LOGS = BASE / "logs"
LOGS.mkdir(exist_ok=True)

EMAILS_PATH  = DATA / "test_emails.xlsx"
TICKETS_PATH = DATA / "tickets.xlsx"
OUTBOX_PATH  = DATA / "outbox.xlsx"
LOG_PATH     = LOGS / f"run_{datetime.now():%Y%m%d_%H%M%S}.log"

console = Console()


# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
def setup_logging() -> logging.Logger:
    logger = logging.getLogger("hausmeister-bot")
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s | %(levelname)-5s | %(message)s",
                            datefmt="%Y-%m-%d %H:%M:%S")
    fh = logging.FileHandler(LOG_PATH, encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(fh)
    return logger


# ---------------------------------------------------------------------------
# Excel-Helfer fuer Ergebnis-Dateien
# ---------------------------------------------------------------------------
TICKET_HEADER = [
    "Ticket_ID", "Empfangen_am", "Absender", "Mail", "Betreff",
    "Kategorie", "Prioritaet", "Vor_Ort", "Vermieter",
    "Termin_ID", "Antwort_Template", "Status",
]

OUTBOX_HEADER = [
    "Ticket_ID", "Erstellt_am", "An_Name", "An_Mail",
    "Betreff", "Body",
]


def _new_workbook(header: list[str]) -> Workbook:
    wb = Workbook()
    ws = wb.active
    ws.append(header)
    fill = PatternFill("solid", fgColor="1F4E78")
    font = Font(bold=True, color="FFFFFF")
    for col in range(1, len(header) + 1):
        c = ws.cell(row=1, column=col)
        c.fill = fill
        c.font = font
        c.alignment = Alignment(horizontal="center")
    ws.freeze_panes = "A2"
    return wb


def _ensure_workbook(path: Path, header: list[str]) -> None:
    if not path.exists():
        _new_workbook(header).save(path)


# ---------------------------------------------------------------------------
# Mail-Eingang lesen
# ---------------------------------------------------------------------------
def read_inbox() -> list[dict]:
    if not EMAILS_PATH.exists():
        raise FileNotFoundError(
            f"{EMAILS_PATH} fehlt. Bitte zuerst 'python seed_data.py' ausfuehren."
        )
    wb = load_workbook(EMAILS_PATH, read_only=True)
    ws = wb.active
    rows = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row or row[0] is None:
            continue
        empfangen, name, mail, betreff, body = row[:5]
        rows.append({
            "empfangen": empfangen,
            "absender_name": name or "",
            "absender_mail": mail or "",
            "betreff":  betreff or "",
            "body":     body or "",
        })
    return rows


# ---------------------------------------------------------------------------
# Pipeline
# ---------------------------------------------------------------------------
def run() -> dict:
    logger = setup_logging()
    console.print(Panel.fit(
        "[bold cyan]Hausmeister-Bot[/bold cyan]\n"
        "Automatisierte Bearbeitung eingehender Mieter-Anfragen",
        border_style="cyan",
    ))

    rules = classifier.load_rules()
    logger.info(f"Regeln geladen: {len(rules)}")

    inbox = read_inbox()
    logger.info(f"Eingangsmails gelesen: {len(inbox)}")

    # tickets.xlsx und outbox.xlsx werden bei jedem Lauf frisch geschrieben
    tickets_wb = _new_workbook(TICKET_HEADER)
    outbox_wb  = _new_workbook(OUTBOX_HEADER)
    tickets_ws = tickets_wb.active
    outbox_ws  = outbox_wb.active

    stats = {
        "gesamt": len(inbox), "notfaelle": 0, "termine_gebucht": 0,
        "vermieter_faelle": 0, "selbsthilfe": 0, "manuell": 0,
    }

    next_ticket = 1

    for mail in inbox:
        try:
            cls = classifier.classify(mail["betreff"], mail["body"], rules)

            termin = None
            termin_id = ""

            if cls["ist_notfall"]:
                stats["notfaelle"] += 1
            elif cls["ist_vermieter_zustaendig"]:
                stats["vermieter_faelle"] += 1
            elif cls["ist_termin_verwaltung"]:
                pass  # bewusst keine eigene Stat
            elif cls["vor_ort_noetig"]:
                slot = calendar_manager.find_next_slot(cls["prioritaet"])
                if slot:
                    appt = calendar_manager.book(
                        mieter=mail["absender_name"],
                        adresse="(Adresse aus Stammdaten)",
                        problem=mail["betreff"],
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
            else:
                stats["selbsthilfe"] += 1

            if cls["template"] == "manuell_pruefen":
                stats["manuell"] += 1

            antwort = responder.build_response(
                cls, mail["absender_name"], termin,
                original_mail=f"{mail['betreff']}\n{mail['body']}",
            )

            tid = f"TCK-{next_ticket:04d}"
            next_ticket += 1

            tickets_ws.append([
                tid,
                mail["empfangen"],
                mail["absender_name"],
                mail["absender_mail"],
                mail["betreff"],
                cls["kategorie"],
                cls["prioritaet"],
                "ja" if cls["vor_ort_noetig"] else "nein",
                "ja" if cls["ist_vermieter_zustaendig"] else "nein",
                termin_id,
                antwort["template_used"],
                "Antwort_versendet",
            ])

            outbox_ws.append([
                tid,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                mail["absender_name"],
                mail["absender_mail"],
                antwort["betreff"],
                antwort["body"],
            ])

            tag = "[NOTFALL]" if cls["ist_notfall"] else (
                  "[VERMIETER]" if cls["ist_vermieter_zustaendig"] else
                  "[TERMIN-VERWALT]" if cls["ist_termin_verwaltung"] else
                  "[TERMIN]" if termin_id else "[SELBSTHILFE]")
            logger.info(
                f"{tid} {tag} {mail['absender_name']:20s} | "
                f"{mail['betreff'][:40]:40s} -> "
                f"{cls['kategorie']}/P{cls['prioritaet']}/{antwort['template_used']}"
            )

        except Exception as e:
            logger.exception(f"Fehler bei Mail von {mail.get('absender_mail')}: {e}")

    tickets_wb.save(TICKETS_PATH)
    outbox_wb.save(OUTBOX_PATH)

    # --- Zusammenfassung in der Konsole -------------------------------------
    table = Table(title="\nZusammenfassung", title_style="bold cyan")
    table.add_column("Kennzahl", style="cyan")
    table.add_column("Wert", justify="right", style="bold")
    table.add_row("Eingehende Mails",       str(stats["gesamt"]))
    table.add_row("[red]Notfaelle[/red]",   str(stats["notfaelle"]))
    table.add_row("Termine gebucht",        str(stats["termine_gebucht"]))
    table.add_row("[yellow]An Vermieter weitergeleitet[/yellow]",
                  str(stats["vermieter_faelle"]))
    table.add_row("Mit Selbsthilfe beantwortet", str(stats["selbsthilfe"]))
    table.add_row("[magenta]Manuell zu pruefen[/magenta]",
                  str(stats["manuell"]))
    console.print(table)

    console.print(f"\n[green]Logfile:[/green]   {LOG_PATH}")
    console.print(f"[green]Tickets:[/green]    {TICKETS_PATH}")
    console.print(f"[green]Outbox:[/green]     {OUTBOX_PATH}")
    console.print(f"[green]Kalender:[/green]   {calendar_manager.CALENDAR_PATH}\n")
    return stats


if __name__ == "__main__":
    run()
