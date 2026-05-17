"""
booking_server.py
-----------------
Flask-Webserver fuer die Termin-Buchung durch Mieter.

Mieter erhalten per Mail einen Link:
    http://localhost:5050/buchen/TCK-0045

Dort sehen sie den Kalender des Hausmeisters (freie/belegte Slots)
und koennen direkt einen Wunschtermin buchen.

Starten:
    python3 booking_server.py
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta

from flask import Flask, jsonify, render_template_string, request

import calendar_manager
import google_calendar

app = Flask(__name__)

WORKDAY_START = 8
WORKDAY_END = 16


# ---------------------------------------------------------------------------
# HTML Template
# ---------------------------------------------------------------------------
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Hausmeister-Bot - Terminbuchung</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Inter', sans-serif;
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            color: #e2e8f0;
            min-height: 100vh;
        }
        .container {
            max-width: 900px;
            margin: 0 auto;
            padding: 2rem 1rem;
        }
        .header {
            text-align: center;
            margin-bottom: 2rem;
        }
        .header h1 {
            font-size: 1.8rem;
            font-weight: 700;
            background: linear-gradient(135deg, #38bdf8, #818cf8);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.5rem;
        }
        .header .ticket {
            display: inline-block;
            background: rgba(56, 189, 248, 0.15);
            border: 1px solid rgba(56, 189, 248, 0.3);
            padding: 0.3rem 1rem;
            border-radius: 999px;
            font-size: 0.85rem;
            color: #38bdf8;
        }
        .info-box {
            background: rgba(30, 41, 59, 0.8);
            border: 1px solid rgba(148, 163, 184, 0.2);
            border-radius: 12px;
            padding: 1.2rem;
            margin-bottom: 1.5rem;
            backdrop-filter: blur(10px);
        }
        .info-box p { color: #94a3b8; font-size: 0.9rem; line-height: 1.5; }
        .info-box strong { color: #e2e8f0; }

        .week-nav {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1rem;
        }
        .week-nav button {
            background: rgba(56, 189, 248, 0.15);
            border: 1px solid rgba(56, 189, 248, 0.3);
            color: #38bdf8;
            padding: 0.5rem 1.2rem;
            border-radius: 8px;
            cursor: pointer;
            font-size: 0.9rem;
            transition: all 0.2s;
        }
        .week-nav button:hover {
            background: rgba(56, 189, 248, 0.3);
        }
        .week-nav span {
            font-weight: 600;
            font-size: 1.1rem;
        }

        .calendar-grid {
            display: grid;
            grid-template-columns: 70px repeat(5, 1fr);
            gap: 2px;
            background: rgba(148, 163, 184, 0.1);
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid rgba(148, 163, 184, 0.15);
        }
        .cal-header {
            background: rgba(30, 41, 59, 0.9);
            padding: 0.7rem 0.3rem;
            text-align: center;
            font-weight: 600;
            font-size: 0.8rem;
            color: #94a3b8;
        }
        .cal-header.day-name {
            font-size: 0.75rem;
            color: #64748b;
        }
        .cal-header .day-date {
            display: block;
            font-size: 1rem;
            color: #e2e8f0;
            margin-top: 2px;
        }
        .time-label {
            background: rgba(30, 41, 59, 0.6);
            padding: 0.5rem 0.3rem;
            text-align: center;
            font-size: 0.75rem;
            color: #64748b;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .slot {
            padding: 0.4rem;
            text-align: center;
            font-size: 0.75rem;
            cursor: pointer;
            transition: all 0.2s;
            display: flex;
            align-items: center;
            justify-content: center;
            min-height: 44px;
        }
        .slot.free {
            background: rgba(34, 197, 94, 0.08);
            color: #22c55e;
        }
        .slot.free:hover {
            background: rgba(34, 197, 94, 0.25);
            transform: scale(1.02);
        }
        .slot.busy {
            background: rgba(239, 68, 68, 0.1);
            color: #64748b;
            cursor: not-allowed;
        }
        .slot.past {
            background: rgba(30, 41, 59, 0.4);
            color: #475569;
            cursor: not-allowed;
        }
        .slot.selected {
            background: rgba(56, 189, 248, 0.3) !important;
            color: #38bdf8 !important;
            border: 2px solid #38bdf8;
            font-weight: 700;
        }

        .book-section {
            margin-top: 1.5rem;
            text-align: center;
        }
        .book-btn {
            background: linear-gradient(135deg, #38bdf8, #818cf8);
            border: none;
            color: white;
            padding: 0.8rem 3rem;
            border-radius: 10px;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
            opacity: 0.4;
            pointer-events: none;
        }
        .book-btn.active {
            opacity: 1;
            pointer-events: auto;
        }
        .book-btn.active:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(56, 189, 248, 0.3);
        }
        .selected-info {
            margin-top: 0.8rem;
            font-size: 0.9rem;
            color: #94a3b8;
        }

        .success-box {
            background: rgba(34, 197, 94, 0.15);
            border: 1px solid rgba(34, 197, 94, 0.4);
            border-radius: 12px;
            padding: 2rem;
            text-align: center;
            margin-top: 1rem;
            display: none;
        }
        .success-box h2 {
            color: #22c55e;
            margin-bottom: 0.5rem;
        }
        .success-box p { color: #94a3b8; }

        .legend {
            display: flex;
            gap: 1.5rem;
            justify-content: center;
            margin-top: 1rem;
            font-size: 0.8rem;
            color: #64748b;
        }
        .legend-item { display: flex; align-items: center; gap: 0.4rem; }
        .legend-dot {
            width: 12px; height: 12px; border-radius: 3px;
        }
        .legend-dot.free { background: rgba(34, 197, 94, 0.3); }
        .legend-dot.busy { background: rgba(239, 68, 68, 0.2); }

        .form-group {
            margin-bottom: 1rem;
        }
        .form-group label {
            display: block;
            font-size: 0.85rem;
            color: #94a3b8;
            margin-bottom: 0.3rem;
        }
        .form-group input {
            width: 100%;
            padding: 0.6rem 1rem;
            background: rgba(30, 41, 59, 0.8);
            border: 1px solid rgba(148, 163, 184, 0.3);
            border-radius: 8px;
            color: #e2e8f0;
            font-size: 0.95rem;
            font-family: 'Inter', sans-serif;
            transition: border-color 0.2s;
        }
        .form-group input:focus {
            outline: none;
            border-color: #38bdf8;
        }
        .form-group input::placeholder { color: #475569; }
        .form-row {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 1rem;
        }

        @media (max-width: 600px) {
            .calendar-grid { grid-template-columns: 50px repeat(5, 1fr); }
            .cal-header .day-date { font-size: 0.85rem; }
            .form-row { grid-template-columns: 1fr; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔧 Hausmeister Thomas Klein</h1>
            <h2 style="font-size:1.1rem; font-weight:400; color:#94a3b8; margin-bottom:0.8rem;">
                Terminbuchung
            </h2>
            <span class="ticket">{{ ticket_id }}</span>
        </div>

        <div class="info-box">
            <p>
                Waehlen Sie einen <strong>freien Slot</strong> (gruen) im Kalender aus
                und klicken Sie auf <strong>"Termin buchen"</strong>.
                Der Termin wird automatisch im Kalender eingetragen und Sie erhalten
                eine Bestaetigung per Mail.
            </p>
        </div>

        <div class="week-nav">
            <button onclick="changeWeek(-1)">← Vorherige Woche</button>
            <span id="weekLabel"></span>
            <button onclick="changeWeek(1)">Naechste Woche →</button>
        </div>

        <div id="calendarGrid" class="calendar-grid"></div>

        <div class="legend">
            <div class="legend-item"><div class="legend-dot free"></div> Frei</div>
            <div class="legend-item"><div class="legend-dot busy"></div> Belegt</div>
        </div>

        <div class="book-section" id="bookSection">
            <div class="info-box" style="text-align:left; max-width:500px; margin:0 auto 1rem;">
                <div class="form-row">
                    <div class="form-group">
                        <label>Ihr Name</label>
                        <input type="text" id="mieterName" placeholder="z.B. Anna Schmidt">
                    </div>
                    <div class="form-group">
                        <label>Wohnungsnummer</label>
                        <input type="text" id="mieterWohnung" placeholder="z.B. 3. OG links">
                    </div>
                </div>
                <div class="form-group">
                    <label>Adresse</label>
                    <input type="text" id="mieterAdresse" placeholder="z.B. Hauptstr. 12, 80331 Muenchen">
                </div>
                <div class="form-group">
                    <label>Problem (kurz)</label>
                    <input type="text" id="mieterProblem" placeholder="z.B. Rohrbruch unter der Spuele">
                </div>
            </div>
            <button class="book-btn" id="bookBtn" onclick="bookSlot()">Termin buchen</button>
            <div class="selected-info" id="selectedInfo"></div>
        </div>

        <div class="success-box" id="successBox">
            <h2>✅ Termin gebucht!</h2>
            <p id="successDetails"></p>
        </div>
    </div>

    <script>
        const ticketId = "{{ ticket_id }}";
        let currentWeekOffset = 0;
        let selectedSlot = null;
        const DAYS = ['Mo', 'Di', 'Mi', 'Do', 'Fr'];
        const DAY_NAMES = ['Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag'];

        function getMonday(offset) {
            const d = new Date();
            const day = d.getDay();
            const diff = d.getDate() - day + (day === 0 ? -6 : 1) + (offset * 7);
            const monday = new Date(d.setDate(diff));
            monday.setHours(0,0,0,0);
            return monday;
        }

        function formatDate(d) {
            return d.toISOString().split('T')[0];
        }

        async function loadWeek() {
            const monday = getMonday(currentWeekOffset);
            const friday = new Date(monday);
            friday.setDate(friday.getDate() + 4);

            document.getElementById('weekLabel').textContent =
                `${monday.toLocaleDateString('de-DE', {day:'2-digit', month:'short'})} – ${friday.toLocaleDateString('de-DE', {day:'2-digit', month:'short', year:'numeric'})}`;

            const resp = await fetch(`/api/slots?start=${formatDate(monday)}&end=${formatDate(friday)}`);
            const data = await resp.json();
            renderCalendar(monday, data.busy_slots);
        }

        function renderCalendar(monday, busySlots) {
            const grid = document.getElementById('calendarGrid');
            grid.innerHTML = '';
            const now = new Date();

            // Header row
            grid.innerHTML += '<div class="cal-header"></div>';
            for (let d = 0; d < 5; d++) {
                const day = new Date(monday);
                day.setDate(day.getDate() + d);
                grid.innerHTML += `<div class="cal-header day-name">${DAYS[d]}<span class="day-date">${day.getDate()}.${day.getMonth()+1}</span></div>`;
            }

            // Time slots
            for (let h = 8; h < 16; h++) {
                grid.innerHTML += `<div class="time-label">${h}:00</div>`;
                for (let d = 0; d < 5; d++) {
                    const day = new Date(monday);
                    day.setDate(day.getDate() + d);
                    const slotTime = new Date(day);
                    slotTime.setHours(h, 0, 0, 0);
                    const key = `${formatDate(day)} ${String(h).padStart(2,'0')}:00`;
                    const isPast = slotTime < now;
                    const isBusy = busySlots.includes(key);

                    let cls = 'slot ';
                    let label = '';
                    if (isPast) { cls += 'past'; label = '—'; }
                    else if (isBusy) { cls += 'busy'; label = 'belegt'; }
                    else { cls += 'free'; label = 'frei'; }

                    const onClick = (!isPast && !isBusy) ? `onclick="selectSlot(this, '${key}')"` : '';
                    grid.innerHTML += `<div class="${cls}" ${onClick}>${label}</div>`;
                }
            }
        }

        function selectSlot(el, key) {
            document.querySelectorAll('.slot.selected').forEach(s => s.classList.remove('selected'));
            el.classList.add('selected');
            selectedSlot = key;

            const parts = key.split(' ');
            const [y, m, d] = parts[0].split('-');
            const dayIdx = new Date(parts[0]).getDay();
            const dayName = DAY_NAMES[dayIdx - 1] || '';

            document.getElementById('bookBtn').classList.add('active');
            document.getElementById('selectedInfo').textContent =
                `Ausgewaehlt: ${dayName}, ${d}.${m}.${y} um ${parts[1]} Uhr (60 Min.)`;
        }

        async function bookSlot() {
            if (!selectedSlot) return;
            const name = document.getElementById('mieterName').value.trim();
            const adresse = document.getElementById('mieterAdresse').value.trim();
            const wohnung = document.getElementById('mieterWohnung').value.trim();
            const problem = document.getElementById('mieterProblem').value.trim();
            if (!name || !adresse) {
                alert('Bitte Name und Adresse ausfuellen.');
                return;
            }
            const btn = document.getElementById('bookBtn');
            btn.textContent = 'Wird gebucht...';
            btn.style.pointerEvents = 'none';

            const vollAdresse = wohnung ? `${adresse}, ${wohnung}` : adresse;
            const resp = await fetch('/api/book', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({ ticket_id: ticketId, slot: selectedSlot, name: name, adresse: vollAdresse, problem: problem })
            });
            const data = await resp.json();

            if (data.success) {
                document.getElementById('bookSection').style.display = 'none';
                const box = document.getElementById('successBox');
                box.style.display = 'block';
                document.getElementById('successDetails').innerHTML =
                    `Ihr Termin am <strong>${data.datum}</strong> um <strong>${data.uhrzeit} Uhr</strong> wurde eingetragen.<br>` +
                    `Der Hausmeister Thomas Klein wird bei Ihnen vorbeikommen.<br><br>` +
                    `<em>Sie koennen dieses Fenster jetzt schliessen.</em>`;
                loadWeek();
            } else {
                btn.textContent = 'Termin buchen';
                btn.style.pointerEvents = 'auto';
                alert('Fehler: ' + (data.error || 'Unbekannt'));
            }
        }

        function changeWeek(dir) {
            currentWeekOffset += dir;
            selectedSlot = null;
            document.getElementById('bookBtn').classList.remove('active');
            document.getElementById('selectedInfo').textContent = '';
            loadWeek();
        }

        loadWeek();
    </script>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.route("/buchen/<ticket_id>")
def booking_page(ticket_id: str):
    return render_template_string(HTML_TEMPLATE, ticket_id=ticket_id)


@app.route("/api/slots")
def api_slots():
    """Gibt belegte Slots im Format ['2026-05-14 09:00', ...] zurueck."""
    start = request.args.get("start")
    end = request.args.get("end")

    appointments = calendar_manager.list_open_appointments()
    busy = []
    for a in appointments:
        key = f"{a.datum} {a.uhrzeit}"
        busy.append(key)
        # Bei laengeren Terminen auch Folge-Slots blockieren
        if a.dauer > 60:
            dt = a.as_dt()
            for extra in range(1, a.dauer // 60):
                next_dt = dt + timedelta(hours=extra)
                busy.append(f"{next_dt.strftime('%Y-%m-%d')} {next_dt.strftime('%H:%M')}")

    return jsonify({"busy_slots": busy})


@app.route("/api/book", methods=["POST"])
def api_book():
    """Bucht einen Slot fuer ein bestehendes Ticket."""
    data = request.get_json()
    ticket_id = data.get("ticket_id", "")
    slot_str = data.get("slot", "")
    mieter_name = data.get("name", "Mieter")
    adresse = data.get("adresse", "(keine Adresse)")
    problem = data.get("problem", ticket_id)

    try:
        slot_dt = datetime.strptime(slot_str, "%Y-%m-%d %H:%M")
    except ValueError:
        return jsonify({"success": False, "error": "Ungueltiges Datum"})

    # Pruefen ob Slot noch frei
    busy = {a.as_dt() for a in calendar_manager.list_open_appointments()}
    if slot_dt in busy:
        return jsonify({"success": False, "error": "Slot bereits belegt"})

    # In Excel-Kalender buchen
    appt = calendar_manager.book(
        mieter=mieter_name,
        adresse=adresse,
        problem=problem or f"Ticket {ticket_id}",
        kategorie="Vor-Ort-Termin",
        prioritaet=2,
        slot=slot_dt,
    )

    if not appt:
        return jsonify({"success": False, "error": "Buchung fehlgeschlagen"})

    # In Google Calendar eintragen (wenn verfuegbar)
    if google_calendar.is_available():
        try:
            google_calendar.insert_event(
                summary=f"Hausbesuch: {mieter_name}" + (f" - {problem}" if problem else ""),
                description=(
                    f"Mieter: {mieter_name}\n"
                    f"Adresse: {adresse}\n"
                    f"Problem: {problem or '(nicht angegeben)'}\n"
                    f"Ticket: {ticket_id}\n\n"
                    f"Gebucht über die Online-Terminbuchung"
                ),
                start=slot_dt,
                duration_min=60,
                location=adresse,
            )
        except Exception:
            pass  # Kein Abbruch wenn Google Calendar nicht klappt

    return jsonify({
        "success": True,
        "termin_id": appt.termin_id,
        "datum": appt.datum,
        "uhrzeit": appt.uhrzeit,
    })


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    calendar_manager.init_calendar()
    print("\n  Booking-Server gestartet!")
    print("  -> http://localhost:5000/buchen/TCK-0001\n")
    app.run(host="0.0.0.0", port=5050, debug=False)
