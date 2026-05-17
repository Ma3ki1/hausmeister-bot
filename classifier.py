"""
classifier.py
-------------
Robuster Klassifikator fuer den Hausmeister-Bot.

- Liest Keyword-Regeln aus data/keywords.xlsx
- Erkennt Variationen: "tropft", "tropfender", "tropfen", "tropfte"
  werden alle erkannt, wenn das Keyword "tropf" ist.
- Mehrwort-Keywords ("rohr platzt") matchen, auch wenn Fuellwoerter
  dazwischen stehen ("das rohr ist gerade geplatzt").
- Umlaute und Akzente werden normalisiert.

API:
    rules = load_rules()
    result = classify(subject, body, rules)
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from openpyxl import load_workbook

DATA_DIR = Path(__file__).parent / "data"
KEYWORDS_PATH = DATA_DIR / "keywords.xlsx"


# ---------------------------------------------------------------------------
# Regelwerk
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Rule:
    keyword: str
    kategorie: str
    prioritaet: int
    vor_ort_noetig: bool
    template: str


def normalize(text: str) -> str:
    """Lowercase, Umlaute -> ae/oe/ue/ss, Akzente entfernen, Whitespace zusammenziehen."""
    if not text:
        return ""
    text = str(text).lower()
    text = (text.replace("ä", "ae").replace("ö", "oe")
                .replace("ü", "ue").replace("ß", "ss"))
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"[^a-z0-9]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def load_rules(path: Path | None = None) -> list[Rule]:
    path = path or KEYWORDS_PATH
    wb = load_workbook(path, read_only=True)
    ws = wb.active
    rules: list[Rule] = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row or row[0] is None:
            continue
        keyword, kategorie, prio, vor_ort, template = row[:5]
        rules.append(Rule(
            keyword=normalize(str(keyword)),
            kategorie=str(kategorie),
            prioritaet=int(prio),
            vor_ort_noetig=bool(vor_ort),
            template=str(template),
        ))
    return rules


# ---------------------------------------------------------------------------
# Matching
# ---------------------------------------------------------------------------
def _word_in_text(stem: str, text: str) -> bool:
    """
    Wortstamm-Match (Praefix). Beispiele:
      stem='tropf' -> matched 'tropft', 'tropfender', 'tropfen', 'tropfte'
      stem='rohrbruch' -> matched 'rohrbruch' und 'rohrbruchschaden'
    """
    return bool(re.search(r"\b" + re.escape(stem) + r"\w*", text))


def _keyword_in_text(keyword: str, text: str) -> bool:
    """Alle Bestandteile eines Mehrwort-Keywords muessen als Stems vorkommen."""
    parts = keyword.split()
    return all(_word_in_text(p, text) for p in parts)


def _match_rules(text: str, rules: Iterable[Rule]) -> list[Rule]:
    return [r for r in rules if _keyword_in_text(r.keyword, text)]


# ---------------------------------------------------------------------------
# Klassifikation
# ---------------------------------------------------------------------------
def classify(subject: str, body: str, rules: list[Rule]) -> dict:
    text = normalize(f"{subject} {body}")
    matches = _match_rules(text, rules)

    # --- Notfall hat IMMER Vorrang ----------------------------------------
    notfall = [m for m in matches if m.kategorie == "Notfall"]
    if notfall:
        chosen = sorted(notfall, key=lambda r: -len(r.keyword))[0]
        return {
            "kategorie":                "Notfall",
            "prioritaet":               3,
            "vor_ort_noetig":           chosen.vor_ort_noetig,
            "ist_vermieter_zustaendig": False,
            "ist_notfall":              True,
            "ist_termin_verwaltung":    False,
            "template":                 chosen.template,
            "matched_keywords":         [m.keyword for m in notfall],
            "confidence":               "hoch",
        }

    # --- Termin-Verwaltung (nur wenn keine andere Kategorie matched) ------
    termin = [m for m in matches if m.kategorie == "Termin"]
    other = [m for m in matches if m.kategorie not in {"Termin"}]
    if termin and not other:
        chosen = sorted(termin, key=lambda r: -len(r.keyword))[0]
        return {
            "kategorie":                "Termin",
            "prioritaet":               1,
            "vor_ort_noetig":           False,
            "ist_vermieter_zustaendig": False,
            "ist_notfall":              False,
            "ist_termin_verwaltung":    True,
            "template":                 chosen.template,
            "matched_keywords":         [m.keyword for m in termin],
            "confidence":               "hoch",
        }

    # --- Vermieter-Faelle -------------------------------------------------
    vermieter = [m for m in matches if m.kategorie == "Vermieter"]
    if vermieter:
        chosen = sorted(vermieter, key=lambda r: -len(r.keyword))[0]
        return {
            "kategorie":                "Vermieter",
            "prioritaet":               1,
            "vor_ort_noetig":           False,
            "ist_vermieter_zustaendig": True,
            "ist_notfall":              False,
            "ist_termin_verwaltung":    False,
            "template":                 chosen.template,
            "matched_keywords":         [m.keyword for m in vermieter],
            "confidence":               "hoch",
        }

    # --- Keine Treffer -> KI-Fallback versuchen ----------------------------
    if not matches:
        # Versuche KI-Klassifikation als Fallback
        try:
            import ai_engine
            if ai_engine.is_available():
                ai_result = ai_engine.ai_classify(subject, body)
                if ai_result:
                    return ai_result
        except Exception:
            pass  # KI nicht verfuegbar -> normaler Fallback

        return {
            "kategorie":                "Unbekannt",
            "prioritaet":               1,
            "vor_ort_noetig":           False,
            "ist_vermieter_zustaendig": False,
            "ist_notfall":              False,
            "ist_termin_verwaltung":    False,
            "template":                 "manuell_pruefen",
            "matched_keywords":         [],
            "confidence":               "niedrig",
        }

    # --- Sonstige: Kategorie mit den meisten Treffern ---------------------
    cnt: dict[str, list[Rule]] = {}
    for m in matches:
        cnt.setdefault(m.kategorie, []).append(m)
    chosen_cat = max(cnt, key=lambda k: len(cnt[k]))
    cat_matches = cnt[chosen_cat]

    prio = max(m.prioritaet for m in cat_matches)
    vor_ort = any(m.vor_ort_noetig for m in cat_matches)
    chosen = sorted(cat_matches, key=lambda r: (-r.prioritaet, -len(r.keyword)))[0]

    return {
        "kategorie":                chosen_cat,
        "prioritaet":               prio,
        "vor_ort_noetig":           vor_ort,
        "ist_vermieter_zustaendig": False,
        "ist_notfall":              False,
        "ist_termin_verwaltung":    False,
        "template":                 chosen.template,
        "matched_keywords":         [m.keyword for m in cat_matches],
        "confidence":               "hoch" if len(cat_matches) >= 2 else "mittel",
    }


# ---------------------------------------------------------------------------
# Selbsttest
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    rules = load_rules()
    print(f"Geladen: {len(rules)} Regeln\n")

    proben = [
        ("WC verstopft", "Meine Toilette ist seit gestern total verstopft."),
        ("Wasser tritt aus der Wand", "Bei uns laeuft Wasser aus der Wand!"),
        ("Hahn tropft seit Tagen", "Der Wasserhahn in der Kueche tropft schon."),
        ("Schimmel im Bad", "Schimmel an der Decke ueber der Dusche."),
        ("Es riecht nach Gas!", "Im Treppenhaus riecht es stark nach Gas."),
        ("Termin verschieben", "Bitte verschieben Sie den Termin am Donnerstag."),
        ("Aufzug haengt", "Der Aufzug bleibt staendig im 3. OG stehen."),
        ("Ratte im Keller", "Habe gerade eine Ratte im Kellergang gesehen."),
        ("Sicherung", "Die Sicherung fliegt staendig raus."),
        ("FENSTERgriff KAPUTT", "Mein Fenstergriff im Schlafzimmer ist abgebrochen."),
    ]
    for subj, body in proben:
        r = classify(subj, body, rules)
        flag = ("[N]" if r["ist_notfall"] else
                "[V]" if r["ist_vermieter_zustaendig"] else
                "[T]" if r["ist_termin_verwaltung"] else "   ")
        print(f"{flag} {subj:32s} -> {r['kategorie']:15s} P{r['prioritaet']} "
              f"VorOrt={r['vor_ort_noetig']!s:5s} {r['template']}")
