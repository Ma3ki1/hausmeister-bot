"""
google_calendar.py
------------------
Optionale Anbindung an Google Calendar.

Wenn `credentials.json` (OAuth-Datei aus Google Cloud Console) und die
Pakete `google-api-python-client`, `google-auth-oauthlib` installiert
sind, wird jeder gebuchte Termin direkt in den Google Kalender geschrieben.

Faellt automatisch auf den lokalen Excel-Kalender zurueck, wenn:
  - Pakete fehlen
  - credentials.json fehlt
  - OAuth-Token abgelaufen ist und keine GUI verfuegbar ist
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from dateutil import tz as _tz

BASE = Path(__file__).parent
CRED_PATH  = BASE / "credentials.json"
TOKEN_PATH = BASE / "token.json"

SCOPES = ["https://www.googleapis.com/auth/calendar.events"]
CAL_ID = os.environ.get("GOOGLE_CALENDAR_ID", "primary")
TIMEZONE = os.environ.get("GOOGLE_CALENDAR_TZ", "Europe/Berlin")

# Welche Mail-Adressen sollen als Teilnehmer eingeladen werden?
# (zusaetzlich zum Mieter, falls aktiviert)
INVITE_HAUSMEISTER = os.environ.get("GOOGLE_INVITE_HAUSMEISTER", "")


def is_available() -> bool:
    """True, wenn Google-Calendar-Integration nutzbar ist."""
    if not CRED_PATH.exists():
        return False
    try:
        import google.auth                                         # noqa: F401
        from googleapiclient.discovery import build                # noqa: F401
        from google_auth_oauthlib.flow import InstalledAppFlow     # noqa: F401
        return True
    except ImportError:
        return False


def _get_service():
    """Liefert einen authentifizierten Calendar-API-Service zurueck."""
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    creds = None
    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(CRED_PATH), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")

    return build("calendar", "v3", credentials=creds, cache_discovery=False)


def insert_event(
    summary: str,
    description: str,
    start: datetime,
    duration_min: int = 60,
    location: str = "",
    attendees: list[str] | None = None,
) -> dict | None:
    """
    Legt einen Termin in Google Calendar an.
    Gibt das API-Result zurueck oder None bei Fehler.
    """
    if not is_available():
        return None
    try:
        service = _get_service()
    except Exception as e:
        print(f"[google_calendar] OAuth fehlgeschlagen: {e}")
        return None

    end = start + timedelta(minutes=duration_min)

    # Naive datetimes -> timezone-aware (Europe/Berlin)
    # Verhindert, dass Google Calendar den Termin am falschen Tag anzeigt.
    local_tz = _tz.gettz(TIMEZONE)
    if start.tzinfo is None:
        start = start.replace(tzinfo=local_tz)
    if end.tzinfo is None:
        end = end.replace(tzinfo=local_tz)

    body = {
        "summary":     summary,
        "description": description,
        "location":    location,
        "start": {"dateTime": start.isoformat(), "timeZone": TIMEZONE},
        "end":   {"dateTime": end.isoformat(),   "timeZone": TIMEZONE},
        "reminders": {
            "useDefault": False,
            "overrides": [
                {"method": "popup", "minutes": 30},
                {"method": "email", "minutes": 60},
            ],
        },
    }

    invitees = list(attendees or [])
    if INVITE_HAUSMEISTER:
        invitees.append(INVITE_HAUSMEISTER)
    if invitees:
        body["attendees"] = [{"email": a} for a in invitees]

    try:
        ev = service.events().insert(
            calendarId=CAL_ID,
            body=body,
            sendUpdates="all" if invitees else "none",
        ).execute()
        return ev
    except Exception as e:
        print(f"[google_calendar] Insert fehlgeschlagen: {e}")
        return None


# ---------------------------------------------------------------------------
# Selbsttest
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("Google-Calendar-Diagnose")
    print(f"  credentials.json: {'OK' if CRED_PATH.exists() else 'fehlt'}")
    print(f"  Pakete installiert: {is_available()}")
    print(f"  Kalender-ID: {CAL_ID}")
    print(f"  Zeitzone: {TIMEZONE}")
    if not is_available():
        print("\nFuer die Aktivierung: README abschnitt 'Google Calendar' lesen.")
        raise SystemExit(0)

    # Test-Termin in 1 Stunde anlegen
    test_start = datetime.now().replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
    result = insert_event(
        summary="TEST - Hausmeister-Bot",
        description="Automatisch erzeugt von google_calendar.py (Selbsttest).",
        start=test_start,
        duration_min=30,
        location="Hauptstr. 12, Muenchen",
    )
    if result:
        print(f"\nOK - Test-Termin angelegt: {result.get('htmlLink')}")
    else:
        print("\nKein Termin angelegt (siehe Fehlermeldung oben).")
