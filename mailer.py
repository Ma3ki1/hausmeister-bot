"""
mailer.py
---------
Echte Mail-Anbindung fuer den Live-Demo-Modus.

Liest ungelesene Mails per IMAP und sendet Antworten per SMTP.
Vorausgesetzt: Gmail-Konto mit aktiviertem App-Passwort.

Konfiguration ueber Datei `.env` (siehe .env.example).

Sicherheitsschalter:
    DRY_RUN=true   -> Mails werden NICHT versendet, sondern nur in
                      data/outbox.xlsx geschrieben (sicher zum Testen).
    DRY_RUN=false  -> echte SMTP-Versendung.
"""

from __future__ import annotations

import email
import imaplib
import os
import re
import smtplib
import ssl
from dataclasses import dataclass
from datetime import datetime
from email.header import decode_header, make_header
from email.message import EmailMessage
from pathlib import Path


# ---------------------------------------------------------------------------
# .env laden (ohne externes Paket)
# ---------------------------------------------------------------------------
def load_env(path: Path | None = None) -> None:
    path = path or Path(__file__).parent / ".env"
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v


load_env()


# ---------------------------------------------------------------------------
# Konfiguration
# ---------------------------------------------------------------------------
IMAP_HOST = os.environ.get("IMAP_HOST", "imap.gmail.com")
IMAP_PORT = int(os.environ.get("IMAP_PORT", "993"))
SMTP_HOST = os.environ.get("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", "465"))

MAIL_USER = os.environ.get("MAIL_USER", "")
MAIL_PASS = os.environ.get("MAIL_PASS", "")
MAIL_FROM_NAME = os.environ.get("MAIL_FROM_NAME", "Hausmeister Bot")

DRY_RUN = os.environ.get("DRY_RUN", "true").lower() in {"true", "1", "yes", "ja"}


# ---------------------------------------------------------------------------
# Datenklasse
# ---------------------------------------------------------------------------
@dataclass
class IncomingMail:
    uid: str
    message_id: str
    from_name: str
    from_email: str
    subject: str
    body: str
    received_at: datetime


# ---------------------------------------------------------------------------
# IMAP: Eingang
# ---------------------------------------------------------------------------
def _decode(value) -> str:
    if value is None:
        return ""
    try:
        return str(make_header(decode_header(value)))
    except Exception:
        return str(value)


def _extract_body(msg: email.message.Message) -> str:
    """Sucht den text/plain-Teil; fallback: HTML grob entstrippen."""
    if msg.is_multipart():
        for part in msg.walk():
            ctype = part.get_content_type()
            disp = str(part.get("Content-Disposition") or "")
            if ctype == "text/plain" and "attachment" not in disp:
                try:
                    payload = part.get_payload(decode=True) or b""
                    charset = part.get_content_charset() or "utf-8"
                    return payload.decode(charset, errors="replace")
                except Exception:
                    continue
        for part in msg.walk():
            if part.get_content_type() == "text/html":
                try:
                    payload = part.get_payload(decode=True) or b""
                    charset = part.get_content_charset() or "utf-8"
                    html = payload.decode(charset, errors="replace")
                    return re.sub(r"<[^>]+>", " ", html)
                except Exception:
                    continue
        return ""
    try:
        payload = msg.get_payload(decode=True) or b""
        charset = msg.get_content_charset() or "utf-8"
        return payload.decode(charset, errors="replace")
    except Exception:
        return str(msg.get_payload() or "")


def _split_from(value: str) -> tuple[str, str]:
    """'Name <mail@x.de>' -> ('Name', 'mail@x.de')"""
    m = re.match(r"(.*)<([^>]+)>", value or "")
    if m:
        return m.group(1).strip().strip('"'), m.group(2).strip()
    return ("", (value or "").strip())


def fetch_unseen() -> list[IncomingMail]:
    """Holt alle UNSEEN Mails aus INBOX und markiert sie als gelesen."""
    if not MAIL_USER or not MAIL_PASS:
        raise RuntimeError(
            "MAIL_USER / MAIL_PASS fehlen. Bitte .env-Datei pruefen."
        )

    out: list[IncomingMail] = []
    ctx = ssl.create_default_context()
    with imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT, ssl_context=ctx) as imap:
        imap.login(MAIL_USER, MAIL_PASS)
        imap.select("INBOX")
        status, data = imap.search(None, "UNSEEN")
        if status != "OK":
            return out
        uids = data[0].split()
        for uid in uids:
            status, msg_data = imap.fetch(uid, "(BODY.PEEK[])")
            if status != "OK" or not msg_data or msg_data[0] is None:
                continue
            raw = msg_data[0][1]
            msg = email.message_from_bytes(raw)

            from_name, from_email = _split_from(_decode(msg.get("From")))
            subject = _decode(msg.get("Subject"))
            body = _extract_body(msg).strip()
            message_id = msg.get("Message-ID", "").strip()

            received_at = datetime.now()
            try:
                received_at = email.utils.parsedate_to_datetime(msg.get("Date"))
            except Exception:
                pass

            out.append(IncomingMail(
                uid=uid.decode() if isinstance(uid, bytes) else str(uid),
                message_id=message_id,
                from_name=from_name or from_email.split("@")[0],
                from_email=from_email,
                subject=subject,
                body=body,
                received_at=received_at,
            ))
            # Nach dem Lesen als gelesen markieren
            imap.store(uid, '+FLAGS', r'(\Seen)')
    return out


# ---------------------------------------------------------------------------
# SMTP: Versand
# ---------------------------------------------------------------------------
def send_reply(
    to_email: str,
    subject: str,
    body: str,
    in_reply_to: str | None = None,
) -> dict:
    """
    Sendet eine Antwort. Bei DRY_RUN=true wird nur ein Eintrag in
    data/outbox.xlsx geschrieben (das uebernimmt der Aufrufer).

    Returns:
        {'sent': bool, 'reason': str}
    """
    if DRY_RUN:
        return {"sent": False, "reason": "DRY_RUN aktiv - Mail nur protokolliert."}

    if not MAIL_USER or not MAIL_PASS:
        return {"sent": False, "reason": "MAIL_USER / MAIL_PASS fehlen."}

    msg = EmailMessage()
    msg["From"] = f"{MAIL_FROM_NAME} <{MAIL_USER}>"
    msg["To"] = to_email
    msg["Subject"] = subject
    if in_reply_to:
        msg["In-Reply-To"] = in_reply_to
        msg["References"] = in_reply_to
    msg.set_content(body)

    ctx = ssl.create_default_context()
    with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, context=ctx) as smtp:
        smtp.login(MAIL_USER, MAIL_PASS)
        smtp.send_message(msg)
    return {"sent": True, "reason": "OK"}


# ---------------------------------------------------------------------------
# Diagnose-Modus
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("Konfiguration:")
    print(f"  IMAP_HOST = {IMAP_HOST}:{IMAP_PORT}")
    print(f"  SMTP_HOST = {SMTP_HOST}:{SMTP_PORT}")
    print(f"  MAIL_USER = {MAIL_USER or '(leer!)'}")
    print(f"  MAIL_PASS = {'(gesetzt)' if MAIL_PASS else '(leer!)'}")
    print(f"  DRY_RUN   = {DRY_RUN}")
    print()
    if not MAIL_USER:
        print("Bitte .env-Datei anlegen (Vorlage: .env.example).")
        raise SystemExit(1)
    try:
        mails = fetch_unseen()
        print(f"{len(mails)} ungelesene Mail(s) im Postfach.")
        for m in mails:
            print(f"  - {m.from_name} <{m.from_email}> | {m.subject}")
    except Exception as e:
        print(f"FEHLER beim Verbinden: {e}")
        raise
