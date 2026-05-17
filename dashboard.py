"""
dashboard.py
------------
Zeigt eine huebsche Live-Uebersicht ueber den aktuellen Stand:
- letzte 10 Tickets
- kommende 8 Termine
- Statistiken
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from openpyxl import load_workbook
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

BASE = Path(__file__).parent
DATA = BASE / "data"

TICKETS_PATH  = DATA / "tickets.xlsx"
CALENDAR_PATH = DATA / "calendar.xlsx"

console = Console()


def _prio_label(p) -> str:
    p = int(p) if p is not None else 1
    return {3: "[bold red]Notfall[/bold red]",
            2: "[yellow]mittel[/yellow]",
            1: "niedrig"}.get(p, str(p))


def show_tickets() -> None:
    if not TICKETS_PATH.exists():
        console.print("[red]Noch keine Tickets vorhanden.[/red] Bitte zuerst 'python main.py' starten.")
        return

    wb = load_workbook(TICKETS_PATH, read_only=True)
    ws = wb.active
    rows = [r for r in ws.iter_rows(min_row=2, values_only=True) if r and r[0]]
    rows.sort(key=lambda r: str(r[0]), reverse=True)
    rows = rows[:10]

    table = Table(title="Letzte 10 Tickets")
    table.add_column("ID", style="cyan")
    table.add_column("Absender")
    table.add_column("Betreff")
    table.add_column("Kategorie")
    table.add_column("Prio")
    table.add_column("Termin", justify="center")
    table.add_column("Template")
    for r in rows:
        tid, _, absender, _, betreff, kat, prio, _, _, termin_id, tpl, _ = r[:12]
        table.add_row(
            str(tid), str(absender)[:18], str(betreff)[:35],
            str(kat), _prio_label(prio),
            str(termin_id) if termin_id else "-",
            str(tpl),
        )
    console.print(table)


def show_calendar() -> None:
    if not CALENDAR_PATH.exists():
        console.print("[red]Kein Kalender vorhanden.[/red]")
        return
    wb = load_workbook(CALENDAR_PATH, read_only=True)
    ws = wb.active
    appts = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r or not r[0]:
            continue
        try:
            dt = datetime.strptime(f"{r[1]} {r[2]}", "%Y-%m-%d %H:%M")
        except Exception:
            continue
        appts.append((dt, r))

    appts = [a for a in appts if str(a[1][9]).lower() == "geplant" and a[0] >= datetime.now()]
    appts.sort(key=lambda a: a[0])
    appts = appts[:8]

    table = Table(title="Kommende Termine")
    table.add_column("ID", style="cyan")
    table.add_column("Datum")
    table.add_column("Zeit")
    table.add_column("Mieter")
    table.add_column("Problem")
    table.add_column("Kat.")
    table.add_column("Prio")
    for dt, r in appts:
        tid, datum, uhrzeit, _, mieter, _, problem, kat, prio, _ = r[:10]
        table.add_row(
            str(tid), str(datum), str(uhrzeit),
            str(mieter)[:18], str(problem)[:30],
            str(kat), _prio_label(prio),
        )
    console.print(table)


def main() -> None:
    console.print(Panel.fit("[bold cyan]Hausmeister-Bot Dashboard[/bold cyan]",
                            border_style="cyan"))
    show_tickets()
    console.print()
    show_calendar()


if __name__ == "__main__":
    main()
