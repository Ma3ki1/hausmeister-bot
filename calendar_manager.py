"""
calendar_manager.py
-------------------
Verwaltet die Termin-Datei data/calendar.xlsx.

Funktionen:
    init_calendar()           - legt leere Datei an (falls nicht vorhanden)
    list_open_appointments()  - alle geplanten Termine
    find_next_slot(prio)      - sucht naechsten freien 60-Min-Slot
    book(...)                 - bucht einen Termin
    cancel(termin_id)         - storniert
    reschedule(...)           - verschiebt

Arbeitszeiten: Mo-Fr, 8-16 Uhr, 1h-Slots.
Prioritaeten-SLA:
    Prio 3 (Notfall) -> Slot innerhalb 24 h (wir buchen aber meistens NICHT, Notdienst)
    Prio 2 (mittel)  -> Slot innerhalb 3 Werktagen
    Prio 1 (niedrig) -> Slot innerhalb 10 Werktagen
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Iterable

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

DATA_DIR = Path(__file__).parent / "data"
CALENDAR_PATH = DATA_DIR / "calendar.xlsx"

WORKDAY_START = 8        # Stunde
WORKDAY_END = 16         # Stunde (16 = letzter Slot 15-16)
SLOT_MINUTES = 60

HEADER = [
    "Termin_ID", "Datum", "Uhrzeit", "Dauer_Min", "Mieter",
    "Adresse", "Problem", "Kategorie", "Prioritaet", "Status",
]


@dataclass
class Appointment:
    termin_id: str
    datum: str       # "YYYY-MM-DD"
    uhrzeit: str     # "HH:MM"
    dauer: int
    mieter: str
    adresse: str
    problem: str
    kategorie: str
    prioritaet: int
    status: str

    def as_dt(self) -> datetime:
        return datetime.strptime(f"{self.datum} {self.uhrzeit}", "%Y-%m-%d %H:%M")


# ---------------------------------------------------------------------------
# IO
# ---------------------------------------------------------------------------
def init_calendar() -> None:
    """Erstellt eine leere Kalender-Datei, falls keine existiert."""
    if CALENDAR_PATH.exists():
        return
    DATA_DIR.mkdir(exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws.title = "Termine"
    ws.append(HEADER)

    fill = PatternFill("solid", fgColor="1F4E78")
    font = Font(bold=True, color="FFFFFF")
    for col in range(1, len(HEADER) + 1):
        c = ws.cell(row=1, column=col)
        c.fill = fill
        c.font = font
        c.alignment = Alignment(horizontal="center")
    ws.freeze_panes = "A2"
    wb.save(CALENDAR_PATH)


def _load_all() -> list[Appointment]:
    init_calendar()
    wb = load_workbook(CALENDAR_PATH)
    ws = wb.active
    items: list[Appointment] = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row or row[0] is None:
            continue
        items.append(
            Appointment(
                termin_id=str(row[0]),
                datum=str(row[1]),
                uhrzeit=str(row[2]),
                dauer=int(row[3] or 60),
                mieter=str(row[4] or ""),
                adresse=str(row[5] or ""),
                problem=str(row[6] or ""),
                kategorie=str(row[7] or ""),
                prioritaet=int(row[8] or 1),
                status=str(row[9] or "geplant"),
            )
        )
    return items


def _write_all(items: list[Appointment]) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Termine"
    ws.append(HEADER)
    fill = PatternFill("solid", fgColor="1F4E78")
    font = Font(bold=True, color="FFFFFF")
    for col in range(1, len(HEADER) + 1):
        c = ws.cell(row=1, column=col)
        c.fill = fill
        c.font = font
        c.alignment = Alignment(horizontal="center")
    for a in items:
        ws.append([
            a.termin_id, a.datum, a.uhrzeit, a.dauer, a.mieter,
            a.adresse, a.problem, a.kategorie, a.prioritaet, a.status,
        ])
    widths = {"A": 12, "B": 12, "C": 10, "D": 11, "E": 22, "F": 32,
              "G": 28, "H": 16, "I": 11, "J": 12}
    for col, w in widths.items():
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A2"
    wb.save(CALENDAR_PATH)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
def list_open_appointments() -> list[Appointment]:
    return [a for a in _load_all() if a.status == "geplant"]


def _next_workday(d: datetime) -> datetime:
    """Springt auf den naechsten Werktag (Mo-Fr), wenn d Wochenende."""
    while d.weekday() >= 5:   # 5=Sa, 6=So
        d += timedelta(days=1)
    return d


def _iter_slots(start: datetime, days_max: int) -> Iterable[datetime]:
    """Iteriert alle moeglichen Slots ab `start` ueber `days_max` Werktage."""
    cur = _next_workday(start.replace(minute=0, second=0, microsecond=0))
    cur = cur.replace(hour=max(cur.hour, WORKDAY_START))
    if cur.hour >= WORKDAY_END:
        cur = _next_workday(cur + timedelta(days=1)).replace(hour=WORKDAY_START)

    workdays_seen = 0
    while workdays_seen < days_max:
        if cur.weekday() < 5:
            for h in range(WORKDAY_START, WORKDAY_END):
                yield cur.replace(hour=h)
            workdays_seen += 1
        cur = (cur + timedelta(days=1)).replace(hour=WORKDAY_START)


def find_next_slot(prioritaet: int, after: datetime | None = None) -> datetime | None:
    """Sucht den naechsten freien Slot je nach Prio-SLA."""
    after = after or datetime.now()
    sla_workdays = {3: 1, 2: 3, 1: 10}.get(prioritaet, 10)

    belegt = {
        a.as_dt() for a in list_open_appointments()
    }
    for slot in _iter_slots(after, days_max=sla_workdays + 1):
        if slot < after:
            continue
        if slot not in belegt:
            return slot
    return None


def book(
    mieter: str,
    adresse: str,
    problem: str,
    kategorie: str,
    prioritaet: int,
    slot: datetime | None = None,
    dauer: int = SLOT_MINUTES,
) -> Appointment | None:
    """Bucht einen Termin. Gibt das Appointment-Objekt zurueck oder None."""
    if slot is None:
        slot = find_next_slot(prioritaet)
    if slot is None:
        return None

    items = _load_all()
    # neue ID generieren
    next_n = 1
    for a in items:
        if a.termin_id.startswith("T-"):
            try:
                next_n = max(next_n, int(a.termin_id[2:]) + 1)
            except ValueError:
                pass
    appt = Appointment(
        termin_id=f"T-{next_n:04d}",
        datum=slot.strftime("%Y-%m-%d"),
        uhrzeit=slot.strftime("%H:%M"),
        dauer=dauer,
        mieter=mieter,
        adresse=adresse,
        problem=problem,
        kategorie=kategorie,
        prioritaet=prioritaet,
        status="geplant",
    )
    items.append(appt)
    _write_all(items)
    return appt


def cancel(termin_id: str) -> bool:
    items = _load_all()
    found = False
    for a in items:
        if a.termin_id == termin_id and a.status == "geplant":
            a.status = "abgesagt"
            found = True
            break
    if found:
        _write_all(items)
    return found


def reschedule(termin_id: str, new_slot: datetime) -> bool:
    items = _load_all()
    found = False
    for a in items:
        if a.termin_id == termin_id and a.status == "geplant":
            a.datum = new_slot.strftime("%Y-%m-%d")
            a.uhrzeit = new_slot.strftime("%H:%M")
            found = True
            break
    if found:
        _write_all(items)
    return found


if __name__ == "__main__":
    init_calendar()
    print("Geplante Termine:")
    for a in list_open_appointments():
        print(f"  {a.termin_id}  {a.datum} {a.uhrzeit}  {a.mieter:20s} {a.problem}")
    print("\nNaechster freier Slot (Prio 2):", find_next_slot(2))
