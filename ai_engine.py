"""
ai_engine.py
------------
KI-Integration fuer den Hausmeister-Bot.

Zwei Hauptfunktionen:
    ai_classify(subject, body)
        -> GPT-basierte Klassifikation als Fallback, wenn Keywords versagen.
    ai_personalize(template_body, mieter_name, mail_body, kategorie)
        -> Personalisiert die Template-Antwort mit empathischerem Ton.

Konfiguration ueber .env:
    OPENAI_API_KEY=sk-...
    AI_MODEL=gpt-4o-mini
    AI_ENABLED=true
    AI_PERSONALIZE=true
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path

logger = logging.getLogger("hausmeister-bot")

# ---------------------------------------------------------------------------
# .env laden (gleicher Ansatz wie mailer.py)
# ---------------------------------------------------------------------------
def _load_env() -> None:
    path = Path(__file__).parent / ".env"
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

_load_env()

# ---------------------------------------------------------------------------
# Konfiguration
# ---------------------------------------------------------------------------
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
AI_MODEL       = os.environ.get("AI_MODEL", "gpt-4o-mini")
AI_ENABLED     = os.environ.get("AI_ENABLED", "true").lower() in {"true", "1", "yes", "ja"}
AI_PERSONALIZE = os.environ.get("AI_PERSONALIZE", "true").lower() in {"true", "1", "yes", "ja"}


def is_available() -> bool:
    """Prueft ob die KI-Integration nutzbar ist."""
    if not AI_ENABLED:
        return False
    if not OPENAI_API_KEY:
        return False
    try:
        import openai  # noqa: F401
        return True
    except ImportError:
        return False


def _get_client():
    """Liefert einen OpenAI-Client."""
    from openai import OpenAI
    return OpenAI(api_key=OPENAI_API_KEY)


# ---------------------------------------------------------------------------
# System-Prompt: Alle Regeln des Hausmeisters
# ---------------------------------------------------------------------------
CLASSIFY_SYSTEM_PROMPT = """\
Du bist ein intelligenter Assistent fuer einen Hausmeister-Bot.
Deine Aufgabe: Analysiere die eingehende Mieter-Mail und klassifiziere sie.

ANTWORTE NUR MIT EINEM JSON-OBJEKT, KEIN ANDERER TEXT.

## Kategorien (waehle genau eine):
- "Notfall" -> Lebensgefahr, starker Wasserschaden, Gas, Feuer, Strom, Einbruch, Personengefahr
- "Sanitaer" -> WC, Abfluss, Wasserhahn, Dusche, Rohre (KEIN Notfall)
- "Heizung" -> Heizkoerper, Thermostat, Boiler, Warmwasser
- "Elektro" -> Steckdose, Sicherung, Lampe, Schalter, Rauchmelder
- "Tueren_Fenster" -> Tueren, Fenster, Schloss, Rollladen, Jalousie
- "Kueche" -> Herd, Ofen, Spuelmaschine, Dunstabzug, Kuecheneinbauten
- "Aufzug" -> Aufzug, Fahrstuhl, Lift
- "Muell" -> Muelltonnen, Sperrmuell, Container
- "Schaedlinge" -> Ratten, Maeuse, Kakerlaken, Wespen, Ungeziefer
- "Schluessel" -> Schluessel verloren, abgebrochen, Zylinder
- "Aussen" -> Treppenhaus, Garten, Balkon, Keller, Garage, Gemeinschaftsflaeche
- "Vermieter" -> Schimmel, Feuchtigkeit, Boden/Wand-Schaeden, Malerarbeiten, Vertrag, Nebenkosten, Nachbarschaft
- "Termin" -> Termin absagen, verschieben, bestaetigen, Fotos nachreichen, Zugang klaeren
- "Unbekannt" -> Wenn wirklich gar nicht zuordenbar

## Prioritaeten:
- 3 = NOTFALL (Lebensgefahr, starker Wasserschaden, Gas, Feuer)
- 2 = Mittel (funktioniert nicht, dringend, Einschraenkung im Alltag)
- 1 = Niedrig (tropft leicht, quietscht, kosmetisch)

## Templates (waehle das passendste):
NOTFALL: notfall_gas, notfall_wasser, notfall_feuer, notfall_strom, notfall_heizung_winter, notfall_aufzug, notfall_aussperrung, notfall_einbruch, notfall_schaedling, notfall_medizinisch
SELBSTHILFE: selbsthilfe_wc, selbsthilfe_abfluss, selbsthilfe_tropfen, selbsthilfe_heizung, selbsthilfe_elektro, selbsthilfe_waschmaschine, selbsthilfe_fenster, selbsthilfe_tuer, selbsthilfe_geruch, selbsthilfe_garten
VERMIETER: vermieter_zustaendig, vermieter_kaufmaennisch, nachbarschaft, vermieter_schimmel
TERMIN: termin_absage_bestaetigung, termin_verschiebung, termin_bestaetigung, foto_nachreichung, zugang_klaerung
SONSTIGE: info_anfrage, rauchmelder_hinweis, muell_hinweis, schaedlinge_hinweis, schluessel_hinweis, termin_vorschlag
FALLBACK: manuell_pruefen

## Regeln:
1. NOTFALL hat IMMER Vorrang!
2. Gas / Feuer / starker Wasseraustritt / Stromschlag = IMMER Notfall Prio 3
3. Schimmel / Feuchtigkeit / Boden- und Wandschaeden = Vermieter
4. Nebenkosten, Mietvertrag, Kuendigung = Vermieter (kaufmaennisch)
5. Nachbarn-Laerm, Ruhestoerung = Vermieter (Nachbarschaft)
6. WC verstopft = KEIN Notfall (Prio 2), AUSSER Wasser laeuft ueber
7. Termin-bezogene Mails (absagen, verschieben, bestaetigen) = Termin
8. Bei Vor-Ort-Bedarf: vor_ort_noetig = true

## JSON-Format (EXAKT dieses Schema):
{
    "kategorie": "...",
    "prioritaet": 1|2|3,
    "vor_ort_noetig": true|false,
    "ist_vermieter_zustaendig": true|false,
    "ist_notfall": true|false,
    "ist_termin_verwaltung": true|false,
    "template": "...",
    "matched_keywords": ["ki-analyse"],
    "confidence": "ki",
    "ki_begruendung": "Kurze Begruendung der Klassifikation"
}
"""

PERSONALIZE_SYSTEM_PROMPT = """\
Du bist der freundliche Hausmeister Thomas Klein.
Du schreibst gerade eine Antwort-Mail an einen Mieter.

Deine Aufgabe: Formuliere die gegebene Template-Antwort empathischer und persoenlicher um.

WICHTIGE REGELN:
1. Behalte ALLE Fakten, Telefonnummern, Adressen und Anweisungen EXAKT bei.
2. Aendere KEINE Notfall-Anweisungen (Schritte 1, 2, 3 etc.).
3. Mache den Ton waermer und persoenlicher.
4. Beziehe dich kurz auf das konkrete Problem des Mieters.
5. Verwende "Sie" (nicht "Du").
6. Halte die Mail ungefaehr gleich lang.
7. Beginne NICHT mit "Sehr geehrte/r" - verwende "Liebe/r" oder "Hallo".
8. Unterschreibe immer mit "Thomas Klein, Ihr Hausmeister".
9. Antworte NUR mit dem Mail-Text, keine Erklaerungen drumherum.
"""


# ---------------------------------------------------------------------------
# KI-Klassifikation
# ---------------------------------------------------------------------------
def ai_classify(subject: str, body: str) -> dict | None:
    """
    Klassifiziert eine Mail per GPT.
    Gibt ein dict im selben Format wie classifier.classify() zurueck,
    oder None bei Fehler.
    """
    if not is_available():
        return None

    try:
        client = _get_client()
        user_msg = (
            f"BETREFF: {subject}\n\n"
            f"MAIL-TEXT:\n{body[:2000]}"
        )

        response = client.chat.completions.create(
            model=AI_MODEL,
            messages=[
                {"role": "system", "content": CLASSIFY_SYSTEM_PROMPT},
                {"role": "user",   "content": user_msg},
            ],
            temperature=0.1,
            max_tokens=500,
            response_format={"type": "json_object"},
        )

        raw = response.choices[0].message.content.strip()
        result = json.loads(raw)

        # Sicherstellen, dass alle Pflichtfelder vorhanden sind
        required = {
            "kategorie", "prioritaet", "vor_ort_noetig",
            "ist_vermieter_zustaendig", "ist_notfall",
            "ist_termin_verwaltung", "template", "confidence",
        }
        if not required.issubset(result.keys()):
            logger.warning(f"[ai_engine] Unvollstaendige KI-Antwort: {result}")
            return None

        # Confidence-Marker setzen
        result["confidence"] = "ki"
        result.setdefault("matched_keywords", ["ki-analyse"])
        result.setdefault("ki_begruendung", "")

        begruendung = result.get("ki_begruendung", "")
        logger.info(
            f"[ai_engine] KI-Klassifikation: {result['kategorie']}/P{result['prioritaet']} "
            f"-> {result['template']} ({begruendung})"
        )
        return result

    except json.JSONDecodeError as e:
        logger.warning(f"[ai_engine] JSON-Parse-Fehler: {e}")
        return None
    except Exception as e:
        logger.warning(f"[ai_engine] API-Fehler: {e}")
        return None


# ---------------------------------------------------------------------------
# KI-Personalisierung
# ---------------------------------------------------------------------------
def ai_personalize(
    template_body: str,
    mieter_name: str,
    original_mail: str,
    kategorie: str,
) -> str | None:
    """
    Personalisiert eine Template-Antwort per GPT.
    Gibt den personalisierten Text zurueck, oder None bei Fehler.
    """
    if not is_available() or not AI_PERSONALIZE:
        return None

    try:
        client = _get_client()

        user_msg = (
            f"MIETER-NAME: {mieter_name}\n"
            f"KATEGORIE: {kategorie}\n\n"
            f"--- ORIGINAL-ANFRAGE DES MIETERS ---\n"
            f"{original_mail[:1000]}\n\n"
            f"--- TEMPLATE-ANTWORT (bitte umformulieren) ---\n"
            f"{template_body}"
        )

        response = client.chat.completions.create(
            model=AI_MODEL,
            messages=[
                {"role": "system", "content": PERSONALIZE_SYSTEM_PROMPT},
                {"role": "user",   "content": user_msg},
            ],
            temperature=0.7,
            max_tokens=1000,
        )

        result = response.choices[0].message.content.strip()
        if len(result) < 50:
            logger.warning("[ai_engine] Personalisierung zu kurz, verworfen.")
            return None

        logger.info("[ai_engine] Antwort erfolgreich personalisiert.")
        return result

    except Exception as e:
        logger.warning(f"[ai_engine] Personalisierungs-Fehler: {e}")
        return None


# ---------------------------------------------------------------------------
# Selbsttest
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table

    console = Console()

    console.print(Panel.fit(
        "[bold cyan]KI-Engine Diagnose[/bold cyan]",
        border_style="cyan",
    ))
    console.print(f"  OPENAI_API_KEY: {'[green](gesetzt)[/green]' if OPENAI_API_KEY else '[red](fehlt!)[/red]'}")
    console.print(f"  AI_MODEL:       {AI_MODEL}")
    console.print(f"  AI_ENABLED:     {AI_ENABLED}")
    console.print(f"  AI_PERSONALIZE: {AI_PERSONALIZE}")
    console.print(f"  Verfuegbar:     {'[green]ja[/green]' if is_available() else '[red]nein[/red]'}")
    console.print()

    if not is_available():
        console.print("[yellow]KI nicht verfuegbar. Bitte OPENAI_API_KEY in .env setzen "
                       "und 'pip install openai' ausfuehren.[/yellow]")
        raise SystemExit(0)

    # --- Test-Klassifikation ------------------------------------------------
    test_mails = [
        ("Ey der Heizer geht gar nich", "Hallo, mein Heizer macht nix mehr, is voll kalt hier!"),
        ("Irgendwas tropft", "Bei mir tropft es irgendwo, ich weiss nich genau wo das herkommt."),
        ("Nachbar nervt", "Der Typ ueber mir macht jede Nacht Party bis 3 Uhr, ich kann nicht schlafen!"),
        ("Fotos vom Schaden", "Anbei die Fotos die Sie angefragt haben. Siehe Anhang."),
        ("HILFE Wasser überall!!!", "Das Wasser kommt aus der Decke und hoert nicht auf, die ganze Kueche steht unter Wasser!!!"),
    ]

    table = Table(title="KI-Klassifikations-Test")
    table.add_column("Betreff", style="cyan", max_width=30)
    table.add_column("Kategorie")
    table.add_column("Prio", justify="center")
    table.add_column("Template", max_width=25)
    table.add_column("Begruendung", max_width=40)

    for subj, body in test_mails:
        r = ai_classify(subj, body)
        if r:
            prio_str = {3: "[red]3[/red]", 2: "[yellow]2[/yellow]", 1: "1"}.get(
                r["prioritaet"], str(r["prioritaet"]))
            table.add_row(
                subj[:30], r["kategorie"], prio_str,
                r["template"], r.get("ki_begruendung", "")[:40],
            )
        else:
            table.add_row(subj[:30], "[red]FEHLER[/red]", "-", "-", "-")

    console.print(table)

    # --- Test-Personalisierung ----------------------------------------------
    console.print("\n[bold]Personalisierungs-Test:[/bold]")
    demo_template = (
        "Sehr geehrte/r Anna,\n\n"
        "vielen Dank fuer Ihre Nachricht. Bevor wir einen Termin vereinbaren,\n"
        "koennen Sie in der Regel selbst Folgendes versuchen:\n\n"
        "  - Eine WC-Saugglocke (Poempel) benutzen.\n"
        "  - Vorsichtig eine Reinigungsspirale einsetzen.\n\n"
        "Sollte das nicht helfen, antworten Sie einfach auf diese Mail.\n\n"
        "Mit freundlichen Gruessen\nThomas Klein"
    )
    personalized = ai_personalize(
        demo_template, "Anna Schmidt",
        "Meine Toilette ist seit gestern total verstopft!", "Sanitaer"
    )
    if personalized:
        console.print(Panel(personalized, title="Personalisierte Antwort", border_style="green"))
    else:
        console.print("[red]Personalisierung fehlgeschlagen.[/red]")
