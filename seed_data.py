"""
seed_data.py
------------
Erstellt die Eingabe-Dateien fuer den Hausmeister-Bot:
- data/keywords.xlsx    : Keyword-Regelwerk (150+ Regeln, viele Variationen)
- data/test_emails.xlsx : 25 realistische Test-Mails
- data/calendar.xlsx    : Leerer Kalender mit Beispiel-Vorbelegung

Einmal ausfuehren, bevor main.py das erste Mal laeuft.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)


# ---------------------------------------------------------------------------
# KEYWORDS
# ---------------------------------------------------------------------------
# Spalten: Keyword | Kategorie | Prioritaet | Vor_Ort_noetig | Template
#
# Tipp: Keywords werden als WORTSTAMM gematcht. "tropf" matched "tropft",
#       "tropfender", "tropfen", "tropfte". Mehrwort-Keywords matchen, auch
#       wenn Fuellwoerter dazwischen stehen.
#
# Kategorien:
#   Sanitaer, Heizung, Elektro, Tueren_Fenster, Kueche, Schimmel,
#   Aussen, Aufzug, Muell, Schaedlinge, Schluessel,
#   Termin, Vermieter, Notfall
KEYWORDS = [
    # =====================================================================
    # NOTFAELLE (immer Prio 3)
    # =====================================================================
    ("gasgeruch",            "Notfall", 3, False, "notfall_gas"),
    ("gas riech",            "Notfall", 3, False, "notfall_gas"),
    ("riecht gas",           "Notfall", 3, False, "notfall_gas"),
    ("nach gas",             "Notfall", 3, False, "notfall_gas"),
    ("rohrbruch",            "Notfall", 3, True,  "notfall_wasser"),
    ("rohr geplatzt",        "Notfall", 3, True,  "notfall_wasser"),
    ("rohr platz",           "Notfall", 3, True,  "notfall_wasser"),
    ("wasserrohr",           "Notfall", 3, True,  "notfall_wasser"),
    ("wasser tritt",         "Notfall", 3, True,  "notfall_wasser"),
    ("wasseraustritt",       "Notfall", 3, True,  "notfall_wasser"),
    ("wand nass",            "Notfall", 3, True,  "notfall_wasser"),
    ("wand feucht stark",    "Notfall", 3, True,  "notfall_wasser"),
    ("wasser aus wand",      "Notfall", 3, True,  "notfall_wasser"),
    ("wasserschaden",        "Notfall", 3, True,  "notfall_wasser"),
    ("wasser laeuft wand",   "Notfall", 3, True,  "notfall_wasser"),
    ("ueberflutet",          "Notfall", 3, True,  "notfall_wasser"),
    ("brand",                "Notfall", 3, False, "notfall_feuer"),
    ("feuer",                "Notfall", 3, False, "notfall_feuer"),
    ("flamm",                "Notfall", 3, False, "notfall_feuer"),
    ("rauchentwicklung",     "Notfall", 3, False, "notfall_feuer"),
    ("qualm",                "Notfall", 3, False, "notfall_feuer"),
    ("stromschlag",          "Notfall", 3, False, "notfall_strom"),
    ("funkenflug",           "Notfall", 3, False, "notfall_strom"),
    ("steckdose qualm",      "Notfall", 3, False, "notfall_strom"),
    ("kurzschluss",          "Notfall", 3, True,  "notfall_strom"),
    ("abwasser zurueck",     "Notfall", 3, True,  "notfall_wasser"),
    ("kanalisation zurueck", "Notfall", 3, True,  "notfall_wasser"),
    ("heizung komplett aus", "Notfall", 3, True,  "notfall_heizung_winter"),
    ("eingeschlossen aufzug","Notfall", 3, True,  "notfall_aufzug"),
    ("aufzug eingeschlossen","Notfall", 3, True,  "notfall_aufzug"),
    ("personen aufzug",      "Notfall", 3, True,  "notfall_aufzug"),
    ("aussperrung",          "Notfall", 3, False, "notfall_aussperrung"),
    ("ausgesperrt",          "Notfall", 3, False, "notfall_aussperrung"),
    ("einbruch",             "Notfall", 3, True,  "notfall_einbruch"),
    ("aufgebrochen",         "Notfall", 3, True,  "notfall_einbruch"),
    ("bettwanz",             "Notfall", 3, True,  "notfall_schaedling"),

    # =====================================================================
    # SANITAER
    # =====================================================================
    ("wc verstopft",         "Sanitaer", 2, False, "selbsthilfe_wc"),
    ("toilette verstopft",   "Sanitaer", 2, False, "selbsthilfe_wc"),
    ("klo verstopft",        "Sanitaer", 2, False, "selbsthilfe_wc"),
    ("wc spuel nicht",       "Sanitaer", 2, True,  "info_anfrage"),
    ("wc laeuft nach",       "Sanitaer", 1, False, "info_anfrage"),
    ("toilette laeuft",      "Sanitaer", 1, False, "info_anfrage"),
    ("spuelkasten",          "Sanitaer", 2, True,  "info_anfrage"),
    ("abfluss verstopft",    "Sanitaer", 2, False, "selbsthilfe_abfluss"),
    ("verstopft abfluss",    "Sanitaer", 2, False, "selbsthilfe_abfluss"),
    ("verstopfung",          "Sanitaer", 2, False, "selbsthilfe_abfluss"),
    ("waschbecken verstopft","Sanitaer", 2, False, "selbsthilfe_abfluss"),
    ("dusche verstopft",     "Sanitaer", 2, False, "selbsthilfe_abfluss"),
    ("abfluss laeuft nicht", "Sanitaer", 2, False, "selbsthilfe_abfluss"),
    ("siphon undicht",       "Sanitaer", 2, True,  "info_anfrage"),
    ("siphon leck",          "Sanitaer", 2, True,  "info_anfrage"),
    ("wasserhahn tropf",     "Sanitaer", 1, False, "selbsthilfe_tropfen"),
    ("hahn tropf",           "Sanitaer", 1, False, "selbsthilfe_tropfen"),
    ("dusche tropf",         "Sanitaer", 1, False, "selbsthilfe_tropfen"),
    ("armatur tropf",        "Sanitaer", 1, False, "selbsthilfe_tropfen"),
    ("mischbatterie",        "Sanitaer", 2, True,  "info_anfrage"),
    ("kein warmes wasser",   "Sanitaer", 2, True,  "info_anfrage"),
    ("warmwasser",           "Sanitaer", 2, True,  "info_anfrage"),
    ("niedriger wasserdruck","Sanitaer", 1, False, "info_anfrage"),
    ("wenig wasserdruck",    "Sanitaer", 1, False, "info_anfrage"),
    ("duschkopf verkalkt",   "Sanitaer", 1, False, "selbsthilfe_tropfen"),

    # =====================================================================
    # HEIZUNG
    # =====================================================================
    ("heizung nicht warm",   "Heizung", 2, True, "selbsthilfe_heizung"),
    ("heizung kalt",         "Heizung", 2, True, "selbsthilfe_heizung"),
    ("heizung lauwarm",      "Heizung", 2, True, "selbsthilfe_heizung"),
    ("heizung funktioniert nicht","Heizung", 2, True, "selbsthilfe_heizung"),
    ("heizung geht nicht",   "Heizung", 2, True, "selbsthilfe_heizung"),
    ("heizung springt nicht an","Heizung", 2, True, "selbsthilfe_heizung"),
    ("heizkoerper gluckert", "Heizung", 1, True, "info_anfrage"),
    ("heizkoerper kalt",     "Heizung", 2, True, "selbsthilfe_heizung"),
    ("thermostat defekt",    "Heizung", 2, True, "info_anfrage"),
    ("thermostat kaputt",    "Heizung", 2, True, "info_anfrage"),
    ("boiler defekt",        "Heizung", 2, True, "info_anfrage"),
    ("boiler kaputt",        "Heizung", 2, True, "info_anfrage"),
    ("durchlauferhitzer",    "Heizung", 2, True, "info_anfrage"),
    ("heizung laeuft dauer", "Heizung", 1, True, "info_anfrage"),

    # =====================================================================
    # ELEKTRO
    # =====================================================================
    ("steckdose ohne strom", "Elektro", 2, True, "selbsthilfe_elektro"),
    ("steckdose kein strom", "Elektro", 2, True, "selbsthilfe_elektro"),
    ("steckdose defekt",     "Elektro", 2, True, "selbsthilfe_elektro"),
    ("steckdose lose",       "Elektro", 2, True, "info_anfrage"),
    ("sicherung fliegt",     "Elektro", 2, True, "selbsthilfe_elektro"),
    ("sicherung raus",       "Elektro", 2, True, "selbsthilfe_elektro"),
    ("fi schalter",          "Elektro", 2, True, "selbsthilfe_elektro"),
    ("klingel defekt",       "Elektro", 1, True, "info_anfrage"),
    ("klingel kaputt",       "Elektro", 1, True, "info_anfrage"),
    ("gegensprechanlage",    "Elektro", 1, True, "info_anfrage"),
    ("tueroeffner",          "Elektro", 2, True, "info_anfrage"),
    ("bewegungsmelder",      "Elektro", 1, True, "info_anfrage"),
    ("rauchmelder piep",     "Elektro", 2, True, "rauchmelder_hinweis"),
    ("rauchmelder batterie", "Elektro", 2, True, "rauchmelder_hinweis"),
    ("aussenbeleuchtung",    "Elektro", 1, True, "info_anfrage"),
    ("lichtschalter klemm",  "Elektro", 1, True, "info_anfrage"),
    ("lichtschalter defekt", "Elektro", 1, True, "info_anfrage"),
    ("schalter funktioniert nicht","Elektro", 1, True, "info_anfrage"),
    ("treppenhauslicht",     "Aussen",  1, True, "info_anfrage"),

    # =====================================================================
    # TUEREN / FENSTER
    # =====================================================================
    ("tuer schliesst nicht", "Tueren_Fenster", 2, True, "info_anfrage"),
    ("tuer klemm",           "Tueren_Fenster", 1, True, "info_anfrage"),
    ("tuerklink",            "Tueren_Fenster", 1, True, "info_anfrage"),
    ("fenster klemm",        "Tueren_Fenster", 1, True, "info_anfrage"),
    ("fenster geht nicht zu","Tueren_Fenster", 2, True, "info_anfrage"),
    ("fenstergriff",         "Tueren_Fenster", 1, True, "info_anfrage"),
    ("rollladen klemm",      "Tueren_Fenster", 1, True, "info_anfrage"),
    ("rollladen kaputt",     "Tueren_Fenster", 2, True, "info_anfrage"),
    ("jalousie",             "Tueren_Fenster", 1, True, "info_anfrage"),
    ("haustuerschloss",      "Tueren_Fenster", 1, True, "info_anfrage"),
    ("schloss schwergaengig","Tueren_Fenster", 1, True, "info_anfrage"),
    ("briefkastenschloss",   "Tueren_Fenster", 1, True, "info_anfrage"),
    ("fenster undicht",      "Tueren_Fenster", 2, True, "info_anfrage"),
    ("fenster zieht",        "Tueren_Fenster", 1, True, "info_anfrage"),
    ("kippmechanik",         "Tueren_Fenster", 1, True, "info_anfrage"),

    # =====================================================================
    # KUECHE
    # =====================================================================
    ("spuele verstopft",     "Kueche", 2, False, "selbsthilfe_abfluss"),
    ("kueche verstopft",     "Kueche", 2, False, "selbsthilfe_abfluss"),
    ("wasser unter spuele",  "Kueche", 2, True,  "info_anfrage"),
    ("dunstabzug defekt",    "Kueche", 1, True,  "info_anfrage"),
    ("dunstabzug funktioniert nicht","Kueche", 1, True, "info_anfrage"),
    ("schranktuer schief",   "Kueche", 1, True,  "info_anfrage"),
    ("schranktuer haengt",   "Kueche", 1, True,  "info_anfrage"),
    ("schublade klemm",      "Kueche", 1, True,  "info_anfrage"),
    ("herd geht nicht",      "Kueche", 2, True,  "info_anfrage"),
    ("herd defekt",          "Kueche", 2, True,  "info_anfrage"),
    ("herd heiz",            "Kueche", 2, True,  "info_anfrage"),
    ("ofen geht nicht",      "Kueche", 2, True,  "info_anfrage"),
    ("ofen heiz",            "Kueche", 2, True,  "info_anfrage"),
    ("backofen defekt",      "Kueche", 2, True,  "info_anfrage"),
    ("backofen heiz",        "Kueche", 2, True,  "info_anfrage"),
    ("backofen kalt",        "Kueche", 2, True,  "info_anfrage"),
    ("cerankochfeld",        "Kueche", 2, True,  "info_anfrage"),
    ("kuehlschrank kuehl nicht","Kueche", 2, True, "info_anfrage"),
    ("kuehlschrank defekt",  "Kueche", 2, True,  "info_anfrage"),
    ("geschirrspueler",      "Kueche", 2, True,  "info_anfrage"),

    # =====================================================================
    # SCHIMMEL / FEUCHTE -> Vermieter
    # =====================================================================
    ("schimmel",             "Vermieter", 1, False, "vermieter_zustaendig"),
    ("schimmelfleck",        "Vermieter", 1, False, "vermieter_zustaendig"),
    ("schimmelpilz",         "Vermieter", 1, False, "vermieter_zustaendig"),
    ("feuchte wand",         "Vermieter", 1, False, "vermieter_zustaendig"),
    ("wasserfleck",          "Vermieter", 1, False, "vermieter_zustaendig"),
    ("kondenswasser",        "Vermieter", 1, False, "vermieter_zustaendig"),

    # =====================================================================
    # VERMIETER (kosmetische Reparaturen, Vertragsfragen)
    # =====================================================================
    ("fliesen defekt",       "Vermieter", 1, False, "vermieter_zustaendig"),
    ("fliesen abgebrochen",  "Vermieter", 1, False, "vermieter_zustaendig"),
    ("sockelleiste",         "Vermieter", 1, False, "vermieter_zustaendig"),
    ("malerarbeit",          "Vermieter", 1, False, "vermieter_zustaendig"),
    ("wand streichen",       "Vermieter", 1, False, "vermieter_zustaendig"),
    ("wand gestrichen",      "Vermieter", 1, False, "vermieter_zustaendig"),
    ("gardinenstange",       "Vermieter", 1, False, "vermieter_zustaendig"),
    ("silikonfuge erneuern", "Vermieter", 1, False, "vermieter_zustaendig"),
    ("parkett kratzer",      "Vermieter", 1, False, "vermieter_zustaendig"),
    ("teppich schaden",      "Vermieter", 1, False, "vermieter_zustaendig"),

    # --- Vertrags-/Geldfragen → Vermieter ---
    ("nebenkostenabrechnung","Vermieter", 1, False, "vermieter_kaufmaennisch"),
    ("nebenkosten",          "Vermieter", 1, False, "vermieter_kaufmaennisch"),
    ("mietminderung",        "Vermieter", 1, False, "vermieter_kaufmaennisch"),
    ("mietvertrag",          "Vermieter", 1, False, "vermieter_kaufmaennisch"),
    ("kuendigung wohnung",   "Vermieter", 1, False, "vermieter_kaufmaennisch"),
    ("untervermiet",          "Vermieter", 1, False, "vermieter_kaufmaennisch"),
    ("haustier erlaub",      "Vermieter", 1, False, "vermieter_kaufmaennisch"),
    ("kaution",              "Vermieter", 1, False, "vermieter_kaufmaennisch"),

    # --- Nachbarschafts-Streit → Vermieter / Polizei ---
    ("nachbar laerm",        "Vermieter", 1, False, "nachbarschaft"),
    ("laute musik nachbar",  "Vermieter", 1, False, "nachbarschaft"),
    ("laermbelaestigung",    "Vermieter", 1, False, "nachbarschaft"),
    ("ruhezeit",             "Vermieter", 1, False, "nachbarschaft"),

    # =====================================================================
    # AUFZUG
    # =====================================================================
    ("aufzug defekt",        "Aufzug", 2, True, "info_anfrage"),
    ("aufzug funktioniert nicht","Aufzug", 2, True, "info_anfrage"),
    ("aufzug haengt",        "Aufzug", 2, True, "info_anfrage"),
    ("aufzug bleibt stehen", "Aufzug", 2, True, "info_anfrage"),
    ("fahrstuhl defekt",     "Aufzug", 2, True, "info_anfrage"),
    ("fahrstuhl haengt",     "Aufzug", 2, True, "info_anfrage"),
    ("lift defekt",          "Aufzug", 2, True, "info_anfrage"),

    # =====================================================================
    # AUSSEN / GEMEINSCHAFT
    # =====================================================================
    ("haustuer schliesst nicht","Aussen", 2, True, "info_anfrage"),
    ("regenrinne",           "Aussen", 2, True, "info_anfrage"),
    ("regenrinne verstopft", "Aussen", 2, True, "info_anfrage"),
    ("dachrinne",            "Aussen", 2, True, "info_anfrage"),
    ("zaun defekt",          "Aussen", 1, True, "info_anfrage"),
    ("garagentor",           "Aussen", 2, True, "info_anfrage"),
    ("tiefgarage",           "Aussen", 1, True, "info_anfrage"),
    ("klingelschild",        "Aussen", 1, True, "info_anfrage"),
    ("hausnummer beleuchtung","Aussen", 1, True, "info_anfrage"),
    ("eingangsbeleuchtung",  "Aussen", 1, True, "info_anfrage"),
    ("treppe rutschig",      "Aussen", 2, True, "info_anfrage"),
    ("schnee gestreut",      "Aussen", 1, True, "info_anfrage"),
    ("eis treppe",           "Aussen", 2, True, "info_anfrage"),
    ("laub",                 "Aussen", 1, True, "info_anfrage"),
    ("fahrradkeller",        "Aussen", 1, True, "info_anfrage"),

    # =====================================================================
    # MUELL
    # =====================================================================
    ("muelltonne ueberfuell","Muell", 1, True, "muell_hinweis"),
    ("muell ueberfuellt",    "Muell", 1, True, "muell_hinweis"),
    ("muellabfuhr verpasst", "Muell", 1, True, "muell_hinweis"),
    ("muellcontainer",       "Muell", 1, True, "muell_hinweis"),
    ("falsche muelltrennung","Muell", 1, True, "muell_hinweis"),
    ("sperrmuell",           "Muell", 1, True, "muell_hinweis"),
    ("muellplatz",           "Muell", 1, True, "muell_hinweis"),
    ("biomuell",             "Muell", 1, True, "muell_hinweis"),
    ("gelber sack",          "Muell", 1, True, "muell_hinweis"),

    # =====================================================================
    # SCHAEDLINGE
    # =====================================================================
    ("ratte",                "Schaedlinge", 2, True, "schaedlinge_hinweis"),
    ("ratten",               "Schaedlinge", 2, True, "schaedlinge_hinweis"),
    ("maus keller",          "Schaedlinge", 2, True, "schaedlinge_hinweis"),
    ("kakerlak",             "Schaedlinge", 2, True, "schaedlinge_hinweis"),
    ("schabe",               "Schaedlinge", 2, True, "schaedlinge_hinweis"),
    ("ameisen kueche",       "Schaedlinge", 1, True, "schaedlinge_hinweis"),
    ("wespennest",           "Schaedlinge", 2, True, "schaedlinge_hinweis"),
    ("taubenkot",            "Schaedlinge", 1, True, "schaedlinge_hinweis"),

    # =====================================================================
    # SCHLUESSEL / ZUGANG
    # =====================================================================
    ("schluessel verloren",  "Schluessel", 1, False, "schluessel_hinweis"),
    ("schluessel kaputt",    "Schluessel", 1, True,  "info_anfrage"),
    ("schluesseluebergabe",  "Schluessel", 1, True,  "info_anfrage"),
    ("schluessel abgebrochen","Schluessel",2, True,  "info_anfrage"),
    ("zylinder tauschen",    "Schluessel", 2, True,  "info_anfrage"),

    # =====================================================================
    # TERMIN-VERWALTUNG
    # =====================================================================
    ("termin absagen",       "Termin", 1, False, "termin_absage_bestaetigung"),
    ("termin verschieben",   "Termin", 1, False, "termin_verschiebung"),
    ("termin nicht wahrnehm","Termin", 1, False, "termin_absage_bestaetigung"),
    ("anderer termin",       "Termin", 1, False, "termin_verschiebung"),
    ("neuen termin",         "Termin", 1, False, "termin_verschiebung"),
    ("termin verlegen",      "Termin", 1, False, "termin_verschiebung"),
    ("termin bestaetig",     "Termin", 1, False, "termin_bestaetigung"),
    ("termin passt",         "Termin", 1, False, "termin_bestaetigung"),

    # =====================================================================
    # GENERELLE GRUSS-/SMALLTALK-MAILS
    # =====================================================================
    ("status auftrag",       "Termin", 1, False, "info_anfrage"),
    ("wann kommen",          "Termin", 1, False, "info_anfrage"),

    # =====================================================================
    # BADEZIMMER (NEU)
    # =====================================================================
    ("dusche undicht",       "Sanitaer", 2, True, "info_anfrage"),
    ("dusche laeuft aus",    "Sanitaer", 2, True, "info_anfrage"),
    ("duschkabine undicht",  "Sanitaer", 2, True, "info_anfrage"),
    ("dusche kalt",          "Sanitaer", 2, True, "info_anfrage"),
    ("dusche kein wasser",   "Sanitaer", 2, True, "info_anfrage"),
    ("badewanne verstopft",  "Sanitaer", 2, False, "selbsthilfe_abfluss"),
    ("badewanne laeuft nicht ab", "Sanitaer", 2, False, "selbsthilfe_abfluss"),
    ("badewanne abfluss",    "Sanitaer", 2, False, "selbsthilfe_abfluss"),
    ("badewanne riss",       "Vermieter", 1, False, "vermieter_zustaendig"),
    ("fuge bad",             "Sanitaer", 1, True, "info_anfrage"),
    ("fuge schimmelig",      "Vermieter", 1, False, "vermieter_zustaendig"),
    ("fuge locker",          "Sanitaer", 1, True, "info_anfrage"),
    ("silikonfuge bad",      "Sanitaer", 1, True, "info_anfrage"),
    ("spiegel bad kaputt",   "Sanitaer", 1, True, "info_anfrage"),
    ("handtuchhalter",       "Sanitaer", 1, True, "info_anfrage"),
    ("toilettendeckel",      "Sanitaer", 1, False, "selbsthilfe_wc"),
    ("wc sitz locker",       "Sanitaer", 1, False, "selbsthilfe_wc"),
    ("duschstange",          "Sanitaer", 1, True, "info_anfrage"),
    ("duschkopf kaputt",     "Sanitaer", 1, True, "info_anfrage"),
    ("brauseschlauch",       "Sanitaer", 1, True, "info_anfrage"),
    ("waschbecken riss",     "Sanitaer", 2, True, "info_anfrage"),
    ("waschbecken locker",   "Sanitaer", 2, True, "info_anfrage"),
    ("waschbecken wackelt",  "Sanitaer", 2, True, "info_anfrage"),

    # =====================================================================
    # WASCHMASCHINE / TROCKNER (NEU)
    # =====================================================================
    ("waschmaschine laeuft aus", "Sanitaer", 2, True, "selbsthilfe_waschmaschine"),
    ("waschmaschine defekt", "Kueche", 2, True, "selbsthilfe_waschmaschine"),
    ("waschmaschine kaputt", "Kueche", 2, True, "selbsthilfe_waschmaschine"),
    ("waschmaschine stinkt", "Kueche", 1, False, "selbsthilfe_waschmaschine"),
    ("waschmaschine schleudert nicht", "Kueche", 2, True, "selbsthilfe_waschmaschine"),
    ("waschmaschine pumpt nicht", "Kueche", 2, True, "selbsthilfe_waschmaschine"),
    ("waschmaschine laut",   "Kueche", 1, True, "selbsthilfe_waschmaschine"),
    ("waschmaschine vibriert","Kueche", 1, True, "selbsthilfe_waschmaschine"),
    ("waschmaschine wasser", "Sanitaer", 2, True, "selbsthilfe_waschmaschine"),
    ("waschmaschine anschluss","Sanitaer", 2, True, "info_anfrage"),
    ("trockner defekt",      "Kueche", 2, True, "info_anfrage"),
    ("trockner kaputt",      "Kueche", 2, True, "info_anfrage"),
    ("trockner trocknet nicht","Kueche", 2, True, "info_anfrage"),
    ("spuelmaschine laeuft aus","Kueche", 2, True, "info_anfrage"),
    ("spuelmaschine stinkt", "Kueche", 1, False, "info_anfrage"),

    # =====================================================================
    # BODEN / WAND (NEU)
    # =====================================================================
    ("laminat gequollen",    "Vermieter", 1, False, "vermieter_zustaendig"),
    ("laminat beschaedigt",  "Vermieter", 1, False, "vermieter_zustaendig"),
    ("laminat locker",       "Vermieter", 1, False, "vermieter_zustaendig"),
    ("laminat kratzer",      "Vermieter", 1, False, "vermieter_zustaendig"),
    ("parkett beschaedigt",  "Vermieter", 1, False, "vermieter_zustaendig"),
    ("parkett knarrt",       "Vermieter", 1, False, "vermieter_zustaendig"),
    ("boden quietscht",      "Vermieter", 1, False, "vermieter_zustaendig"),
    ("boden locker",         "Vermieter", 1, False, "vermieter_zustaendig"),
    ("boden beschaedigt",    "Vermieter", 1, False, "vermieter_zustaendig"),
    ("fliese gesprungen",    "Vermieter", 1, False, "vermieter_zustaendig"),
    ("fliese locker",        "Vermieter", 1, False, "vermieter_zustaendig"),
    ("fliese riss",          "Vermieter", 1, False, "vermieter_zustaendig"),
    ("loch wand",            "Vermieter", 1, False, "vermieter_zustaendig"),
    ("putz bricht",          "Vermieter", 1, False, "vermieter_zustaendig"),
    ("riss wand",            "Vermieter", 1, False, "vermieter_zustaendig"),
    ("riss decke",           "Vermieter", 1, False, "vermieter_zustaendig"),
    ("tapete loest",         "Vermieter", 1, False, "vermieter_zustaendig"),
    ("tapete abloest",       "Vermieter", 1, False, "vermieter_zustaendig"),
    ("deckenverkleidung",    "Vermieter", 1, False, "vermieter_zustaendig"),
    ("leiste abgefallen",    "Vermieter", 1, False, "vermieter_zustaendig"),
    ("duebel haelt nicht",   "Vermieter", 1, False, "vermieter_zustaendig"),

    # =====================================================================
    # GARTEN / BALKON (NEU)
    # =====================================================================
    ("balkon undicht",       "Aussen", 2, True, "info_anfrage"),
    ("balkon riss",          "Aussen", 1, True, "info_anfrage"),
    ("balkongelaender locker","Aussen", 2, True, "info_anfrage"),
    ("balkongelaender rostig","Aussen", 1, True, "info_anfrage"),
    ("markise defekt",       "Aussen", 1, True, "info_anfrage"),
    ("markise klemmt",       "Aussen", 1, True, "info_anfrage"),
    ("markise kaputt",       "Aussen", 1, True, "info_anfrage"),
    ("hecke schneiden",      "Aussen", 1, True, "selbsthilfe_garten"),
    ("rasen maehen",         "Aussen", 1, True, "selbsthilfe_garten"),
    ("baum faellt",          "Aussen", 2, True, "info_anfrage"),
    ("ast abgebrochen",      "Aussen", 2, True, "info_anfrage"),
    ("ast gefaehrlich",      "Aussen", 2, True, "info_anfrage"),
    ("unkraut",              "Aussen", 1, True, "selbsthilfe_garten"),
    ("spielplatz defekt",    "Aussen", 2, True, "info_anfrage"),
    ("spielplatz kaputt",    "Aussen", 2, True, "info_anfrage"),
    ("wasserhahn garten",    "Aussen", 1, True, "info_anfrage"),
    ("aussentreppe",         "Aussen", 2, True, "info_anfrage"),
    ("pflaster locker",      "Aussen", 1, True, "info_anfrage"),
    ("gehweg beschaedigt",   "Aussen", 1, True, "info_anfrage"),
    ("blumenkasten",         "Aussen", 1, False, "selbsthilfe_garten"),
    ("terrassentuer klemmt", "Tueren_Fenster", 1, True, "info_anfrage"),
    ("terrassentuer undicht","Tueren_Fenster", 2, True, "info_anfrage"),

    # =====================================================================
    # KELLER (NEU)
    # =====================================================================
    ("keller feucht",        "Aussen", 2, True, "info_anfrage"),
    ("keller nass",          "Aussen", 2, True, "info_anfrage"),
    ("keller riecht",        "Aussen", 1, True, "selbsthilfe_geruch"),
    ("keller schimmel",      "Vermieter", 1, False, "vermieter_zustaendig"),
    ("keller licht",         "Aussen", 1, True, "info_anfrage"),
    ("keller lampe",         "Aussen", 1, True, "info_anfrage"),
    ("kellertuer klemmt",    "Tueren_Fenster", 1, True, "info_anfrage"),
    ("kellertuer schliesst nicht","Tueren_Fenster", 2, True, "info_anfrage"),
    ("kellerfenster",        "Tueren_Fenster", 1, True, "info_anfrage"),
    ("waschkueche",          "Aussen", 1, True, "info_anfrage"),
    ("trockenraum",          "Aussen", 1, True, "info_anfrage"),
    ("kellerabteil",         "Aussen", 1, True, "info_anfrage"),

    # =====================================================================
    # GARAGE / STELLPLATZ (NEU)
    # =====================================================================
    ("garagentor defekt",    "Aussen", 2, True, "info_anfrage"),
    ("garagentor oeffnet nicht","Aussen", 2, True, "info_anfrage"),
    ("garagentor schliesst nicht","Aussen", 2, True, "info_anfrage"),
    ("garagentor fernbedienung","Aussen", 1, True, "info_anfrage"),
    ("stellplatz",           "Aussen", 1, False, "info_anfrage"),
    ("oelfleck garage",      "Aussen", 1, True, "info_anfrage"),
    ("tiefgarage licht",     "Aussen", 1, True, "info_anfrage"),
    ("tiefgarage nass",      "Aussen", 2, True, "info_anfrage"),
    ("parkplatz",            "Aussen", 1, False, "info_anfrage"),
    ("falschparker",         "Vermieter", 1, False, "nachbarschaft"),

    # =====================================================================
    # GERUCH / LUEFTUNG (NEU)
    # =====================================================================
    ("stinkt",               "Sanitaer", 1, True, "selbsthilfe_geruch"),
    ("geruch bad",           "Sanitaer", 1, True, "selbsthilfe_geruch"),
    ("geruch kueche",        "Sanitaer", 1, True, "selbsthilfe_geruch"),
    ("geruch abfluss",       "Sanitaer", 1, True, "selbsthilfe_geruch"),
    ("geruch keller",        "Aussen", 1, True, "selbsthilfe_geruch"),
    ("lueftung defekt",      "Elektro", 2, True, "info_anfrage"),
    ("lueftung laut",        "Elektro", 1, True, "info_anfrage"),
    ("lueftung funktioniert nicht","Elektro", 2, True, "info_anfrage"),
    ("abluft",               "Elektro", 1, True, "info_anfrage"),
    ("zuluft",               "Elektro", 1, True, "info_anfrage"),
    ("lueftungsgitter",      "Elektro", 1, True, "info_anfrage"),
    ("miefig",               "Sanitaer", 1, True, "selbsthilfe_geruch"),
    ("muffig",               "Sanitaer", 1, True, "selbsthilfe_geruch"),
    ("riecht unangenehm",    "Sanitaer", 1, True, "selbsthilfe_geruch"),
    ("riecht komisch",       "Sanitaer", 1, True, "selbsthilfe_geruch"),
    ("kanal geruch",         "Sanitaer", 2, True, "selbsthilfe_geruch"),
    ("abwasser geruch",      "Sanitaer", 2, True, "selbsthilfe_geruch"),

    # =====================================================================
    # ALLGEMEINE SYNONYME + UMGANGSSPRACHE (NEU)
    # =====================================================================
    # --- "kaputt/defekt/geht nicht" Varianten ---
    ("geht nicht mehr",      "Elektro", 1, True, "info_anfrage"),
    ("funktioniert nicht mehr","Elektro", 1, True, "info_anfrage"),
    ("ist kaputt",           "Elektro", 1, True, "info_anfrage"),
    ("ist defekt",           "Elektro", 1, True, "info_anfrage"),
    ("macht komische geraeuch","Elektro", 1, True, "info_anfrage"),
    ("komisches geraeusch",  "Elektro", 1, True, "info_anfrage"),
    ("klappert",             "Elektro", 1, True, "info_anfrage"),
    ("brummt laut",          "Elektro", 1, True, "info_anfrage"),
    ("pfeift",               "Elektro", 1, True, "info_anfrage"),
    ("vibriert stark",       "Elektro", 1, True, "info_anfrage"),

    # --- Wasser allgemein ---
    ("wasser laeuft",        "Sanitaer", 2, True, "info_anfrage"),
    ("wasser tropft",        "Sanitaer", 1, False, "selbsthilfe_tropfen"),
    ("wasser steht",         "Sanitaer", 2, True, "info_anfrage"),
    ("pfuetze",              "Sanitaer", 2, True, "info_anfrage"),
    ("nass",                 "Sanitaer", 1, True, "info_anfrage"),
    ("feucht",               "Sanitaer", 1, True, "info_anfrage"),
    ("undicht",              "Sanitaer", 2, True, "info_anfrage"),
    ("leck",                 "Sanitaer", 2, True, "info_anfrage"),

    # --- Tuer/Fenster Synonyme ---
    ("tuer geht nicht zu",   "Tueren_Fenster", 2, True, "info_anfrage"),
    ("tuer geht nicht auf",  "Tueren_Fenster", 2, True, "info_anfrage"),
    ("tuer quietscht",       "Tueren_Fenster", 1, True, "selbsthilfe_tuer"),
    ("tuer schleift",        "Tueren_Fenster", 1, True, "selbsthilfe_tuer"),
    ("scharnier locker",     "Tueren_Fenster", 1, True, "selbsthilfe_tuer"),
    ("scharnier kaputt",     "Tueren_Fenster", 2, True, "info_anfrage"),
    ("fenster beschlagen",   "Tueren_Fenster", 1, False, "selbsthilfe_fenster"),
    ("fenster schwitzt",     "Tueren_Fenster", 1, False, "selbsthilfe_fenster"),
    ("fenster laut",         "Tueren_Fenster", 1, True, "selbsthilfe_fenster"),
    ("doppelverglasung",     "Tueren_Fenster", 1, True, "info_anfrage"),
    ("glasscheibe sprung",   "Tueren_Fenster", 2, True, "info_anfrage"),
    ("fensterdichtung",      "Tueren_Fenster", 1, True, "selbsthilfe_fenster"),
    ("tuerdichtung",         "Tueren_Fenster", 1, True, "info_anfrage"),

    # --- Elektro Synonyme ---
    ("lampe flackert",       "Elektro", 1, True, "info_anfrage"),
    ("licht flackert",       "Elektro", 1, True, "info_anfrage"),
    ("licht geht nicht",     "Elektro", 1, True, "selbsthilfe_elektro"),
    ("strom weg",            "Elektro", 2, True, "selbsthilfe_elektro"),
    ("kein strom",           "Elektro", 2, True, "selbsthilfe_elektro"),
    ("stromausfall",         "Elektro", 2, True, "selbsthilfe_elektro"),
    ("dose locker",          "Elektro", 2, True, "info_anfrage"),
    ("kabel lose",           "Elektro", 2, True, "info_anfrage"),
    ("zeitschaltuhr",        "Elektro", 1, True, "info_anfrage"),

    # --- Heizung Synonyme ---
    ("heizung macht geraeuch","Heizung", 1, True, "info_anfrage"),
    ("heizung tropft",       "Heizung", 2, True, "info_anfrage"),
    ("heizung undicht",      "Heizung", 2, True, "info_anfrage"),
    ("heizung laeuft aus",   "Heizung", 2, True, "info_anfrage"),
    ("heizung rostig",       "Heizung", 1, True, "info_anfrage"),
    ("heizung warm wird nicht","Heizung", 2, True, "selbsthilfe_heizung"),
    ("fussbodenheizung",     "Heizung", 2, True, "info_anfrage"),
    ("heizungsventil",       "Heizung", 2, True, "info_anfrage"),
    ("heizungsrohr",         "Heizung", 2, True, "info_anfrage"),
    ("radiator",             "Heizung", 2, True, "selbsthilfe_heizung"),

    # --- Schaedlinge Synonyme ---
    ("ungeziefer",           "Schaedlinge", 2, True, "schaedlinge_hinweis"),
    ("insekten wohnung",     "Schaedlinge", 1, True, "schaedlinge_hinweis"),
    ("spinnen keller",       "Schaedlinge", 1, True, "schaedlinge_hinweis"),
    ("silberfisch",          "Schaedlinge", 1, True, "schaedlinge_hinweis"),
    ("fliegen wohnung",      "Schaedlinge", 1, True, "schaedlinge_hinweis"),
    ("motten",               "Schaedlinge", 1, True, "schaedlinge_hinweis"),
    ("muecken",              "Schaedlinge", 1, False, "schaedlinge_hinweis"),
    ("marder dachboden",     "Schaedlinge", 2, True, "schaedlinge_hinweis"),
    ("tauben balkon",        "Schaedlinge", 1, True, "schaedlinge_hinweis"),
    ("vogelkot",             "Schaedlinge", 1, True, "schaedlinge_hinweis"),

    # --- Muell Synonyme ---
    ("muell stinkt",         "Muell", 1, True, "muell_hinweis"),
    ("muellraum",            "Muell", 1, True, "muell_hinweis"),
    ("muell liegt herum",    "Muell", 1, True, "muell_hinweis"),
    ("muell nicht abgeholt", "Muell", 1, True, "muell_hinweis"),
    ("wertstoff",            "Muell", 1, False, "muell_hinweis"),
    ("altpapier",            "Muell", 1, False, "muell_hinweis"),
    ("glascontainer",        "Muell", 1, False, "muell_hinweis"),
    ("entruempelung",        "Muell", 1, False, "muell_hinweis"),

    # --- Vermieter Synonyme ---
    ("renovierung",          "Vermieter", 1, False, "vermieter_zustaendig"),
    ("sanierung",            "Vermieter", 1, False, "vermieter_zustaendig"),
    ("modernisierung",       "Vermieter", 1, False, "vermieter_zustaendig"),
    ("einzug",               "Vermieter", 1, False, "vermieter_kaufmaennisch"),
    ("auszug",               "Vermieter", 1, False, "vermieter_kaufmaennisch"),
    ("wohnungsuebergabe",    "Vermieter", 1, False, "vermieter_kaufmaennisch"),
    ("uebergabeprotokoll",   "Vermieter", 1, False, "vermieter_kaufmaennisch"),
    ("heizkostenabrechnung", "Vermieter", 1, False, "vermieter_kaufmaennisch"),
    ("betriebskosten",       "Vermieter", 1, False, "vermieter_kaufmaennisch"),
    ("mieterhoehung",        "Vermieter", 1, False, "vermieter_kaufmaennisch"),
    ("eigenbedarf",          "Vermieter", 1, False, "vermieter_kaufmaennisch"),
    ("maengelmeldung",       "Vermieter", 1, False, "vermieter_zustaendig"),
    ("reparatur wohnung",    "Vermieter", 1, False, "vermieter_zustaendig"),
    ("schadensmeldung",      "Vermieter", 1, False, "vermieter_zustaendig"),

    # --- Nachbarschaft Synonyme ---
    ("party nachbar",        "Vermieter", 1, False, "nachbarschaft"),
    ("laut nachbar",         "Vermieter", 1, False, "nachbarschaft"),
    ("musik nachbar",        "Vermieter", 1, False, "nachbarschaft"),
    ("hund bellt",           "Vermieter", 1, False, "nachbarschaft"),
    ("ruhestoerung",         "Vermieter", 1, False, "nachbarschaft"),
    ("streit nachbar",       "Vermieter", 1, False, "nachbarschaft"),
    ("laerm treppenhaus",    "Vermieter", 1, False, "nachbarschaft"),
    ("dreck treppenhaus",    "Aussen", 1, True, "info_anfrage"),
    ("treppenhaus schmutzig","Aussen", 1, True, "info_anfrage"),
    ("treppenhaus reinigung","Aussen", 1, True, "info_anfrage"),

    # --- Schluessel Synonyme ---
    ("schluessel nachbestell","Schluessel", 1, False, "schluessel_hinweis"),
    ("schluessel nachmachen","Schluessel", 1, False, "schluessel_hinweis"),
    ("schluessel klemmt",    "Schluessel", 1, True, "info_anfrage"),
    ("schloss klemmt",       "Tueren_Fenster", 1, True, "info_anfrage"),
    ("schloss rostig",       "Tueren_Fenster", 1, True, "info_anfrage"),
    ("schloss eingefroren",  "Tueren_Fenster", 2, True, "info_anfrage"),

    # --- Aufzug Synonyme ---
    ("aufzug laut",          "Aufzug", 1, True, "info_anfrage"),
    ("aufzug riecht",        "Aufzug", 1, True, "info_anfrage"),
    ("aufzug schmutzig",     "Aufzug", 1, True, "info_anfrage"),
    ("aufzug tuer schliesst nicht","Aufzug", 2, True, "info_anfrage"),
    ("aufzug langsam",       "Aufzug", 1, True, "info_anfrage"),
    ("fahrstuhl kaputt",     "Aufzug", 2, True, "info_anfrage"),

    # --- Notfall Synonyme ---
    ("hilfe dringend",       "Notfall", 3, True, "notfall_wasser"),
    ("notfall",              "Notfall", 3, True, "notfall_wasser"),
    ("explosion",            "Notfall", 3, False, "notfall_gas"),
    ("ueberflutung",         "Notfall", 3, True, "notfall_wasser"),
    ("decke tropft stark",   "Notfall", 3, True, "notfall_wasser"),
    ("decke durchnaesst",    "Notfall", 3, True, "notfall_wasser"),
    ("kabel schmort",        "Notfall", 3, False, "notfall_strom"),
    ("brandgeruch",          "Notfall", 3, False, "notfall_feuer"),
    ("rauch wohnung",        "Notfall", 3, False, "notfall_feuer"),
    ("heizung komplett ausgefallen","Notfall", 3, True, "notfall_heizung_winter"),
    ("keine heizung",        "Notfall", 3, True, "notfall_heizung_winter"),
    ("frost wohnung",        "Notfall", 3, True, "notfall_heizung_winter"),
    ("rohr gebrochen",       "Notfall", 3, True, "notfall_wasser"),
    ("leitung geplatzt",     "Notfall", 3, True, "notfall_wasser"),

    # =====================================================================
    # SANITAER – WC/GULLY UEBERLAUF (Notfall!)
    # =====================================================================
    ("wc ueberlaeuft",           "Notfall",  3, True, "notfall_wasser"),
    ("toilette ueberlaeuft",     "Notfall",  3, True, "notfall_wasser"),
    ("wc laeuft ueber",          "Notfall",  3, True, "notfall_wasser"),
    ("toilette laeuft ueber",    "Notfall",  3, True, "notfall_wasser"),
    ("gully verstopft",          "Sanitaer", 2, True, "info_anfrage"),
    ("gully ueberlaeuft",        "Notfall",  3, True, "notfall_wasser"),
    ("gully laeuft ueber",       "Notfall",  3, True, "notfall_wasser"),
    ("eckventil",                "Sanitaer", 1, True, "info_anfrage"),

    # =====================================================================
    # ELEKTRO – LAMPE / LEUCHTMITTEL / STARKSTROM
    # =====================================================================
    ("lampe defekt",             "Elektro", 1, False, "selbsthilfe_elektro"),
    ("lampe kaputt",             "Elektro", 1, False, "selbsthilfe_elektro"),
    ("lampe funktioniert nicht", "Elektro", 1, False, "selbsthilfe_elektro"),
    ("leuchtmittel",             "Elektro", 1, False, "selbsthilfe_elektro"),
    ("gluehbirne",               "Elektro", 1, False, "selbsthilfe_elektro"),
    ("led defekt",               "Elektro", 1, False, "selbsthilfe_elektro"),
    ("led kaputt",               "Elektro", 1, False, "selbsthilfe_elektro"),
    ("birne kaputt",             "Elektro", 1, False, "selbsthilfe_elektro"),
    ("birne durchgebrannt",      "Elektro", 1, False, "selbsthilfe_elektro"),
    ("starkstrom",               "Notfall", 3, False, "notfall_strom"),
    ("herd strom",               "Elektro", 2, True, "selbsthilfe_elektro"),

    # =====================================================================
    # TUEREN / FENSTER – JALOUSIE VARIANTEN
    # =====================================================================
    ("jalousie defekt",          "Tueren_Fenster", 1, True, "info_anfrage"),
    ("jalousie kaputt",          "Tueren_Fenster", 2, True, "info_anfrage"),
    ("jalousie abgerissen",      "Tueren_Fenster", 2, True, "info_anfrage"),
    ("jalousie oeffnet nicht",   "Tueren_Fenster", 1, True, "info_anfrage"),
    ("jalousie schliesst nicht", "Tueren_Fenster", 1, True, "info_anfrage"),

    # =====================================================================
    # KUECHE – ARBEITSPLATTE / GERAETEANSCHLUSS / KUEHLSCHRANK
    # =====================================================================
    ("arbeitsplatte beschaedigt","Vermieter", 1, False, "vermieter_zustaendig"),
    ("arbeitsplatte kaputt",     "Vermieter", 1, False, "vermieter_zustaendig"),
    ("arbeitsplatte riss",       "Vermieter", 1, False, "vermieter_zustaendig"),
    ("geraeteanschluss",         "Kueche", 2, True, "info_anfrage"),
    ("anschluss kueche",         "Kueche", 2, True, "info_anfrage"),
    ("kuehlschrank kein strom",  "Kueche", 2, True, "info_anfrage"),
    ("kuehlschrank strom",       "Kueche", 2, True, "info_anfrage"),

    # =====================================================================
    # ALLGEMEINE REPARATUREN – MOEBEL / EINBAUTEILE / ACRYLFUGE
    # =====================================================================
    ("moebel locker",            "Vermieter", 1, False, "vermieter_zustaendig"),
    ("einbauteil locker",        "Vermieter", 1, False, "vermieter_zustaendig"),
    ("einbauschrank defekt",     "Vermieter", 1, False, "vermieter_zustaendig"),
    ("einbauschrank kaputt",     "Vermieter", 1, False, "vermieter_zustaendig"),
    ("acrylfuge",                "Vermieter", 1, False, "vermieter_zustaendig"),
    ("handtuchhalter locker",    "Vermieter", 1, False, "vermieter_zustaendig"),

    # =====================================================================
    # SCHIMMEL / FEUCHTIGKEIT – SPEZIFISCH (neues Template)
    # =====================================================================
    ("schimmel decke",           "Vermieter", 1, False, "vermieter_schimmel"),
    ("schimmel wand",            "Vermieter", 1, False, "vermieter_schimmel"),
    ("schwarze flecken wand",    "Vermieter", 1, False, "vermieter_schimmel"),
    ("schwarze flecken decke",   "Vermieter", 1, False, "vermieter_schimmel"),
    ("dunkle flecken wand",      "Vermieter", 1, False, "vermieter_schimmel"),
    ("dunkle flecken decke",     "Vermieter", 1, False, "vermieter_schimmel"),
    ("feucht decke",             "Vermieter", 1, False, "vermieter_schimmel"),
    ("feucht wand",              "Vermieter", 1, False, "vermieter_schimmel"),

    # =====================================================================
    # TERMIN-VERWALTUNG – FOTO-NACHREICHUNG / ZUGANG
    # =====================================================================
    ("foto nachreich",           "Termin", 1, False, "foto_nachreichung"),
    ("fotos nachreich",          "Termin", 1, False, "foto_nachreichung"),
    ("bilder schick",            "Termin", 1, False, "foto_nachreichung"),
    ("info nachreich",           "Termin", 1, False, "foto_nachreichung"),
    ("unterlagen nachreich",     "Termin", 1, False, "foto_nachreichung"),
    ("bilder sende",             "Termin", 1, False, "foto_nachreichung"),
    ("fotos sende",              "Termin", 1, False, "foto_nachreichung"),
    ("zugang wohnung",           "Termin", 1, False, "zugang_klaerung"),
    ("schluessel hausverwaltung","Termin", 1, False, "zugang_klaerung"),
    ("klingelname",              "Termin", 1, False, "zugang_klaerung"),
    ("bin nicht zuhause",        "Termin", 1, False, "zugang_klaerung"),
    ("nicht da termin",          "Termin", 1, False, "zugang_klaerung"),
    ("wie komm rein",            "Termin", 1, False, "zugang_klaerung"),
    ("wohnung zugang",           "Termin", 1, False, "zugang_klaerung"),

    # =====================================================================
    # NOTFALL – MEDIZINISCH / PERSONENGEFAHR
    # =====================================================================
    ("personengefahr",           "Notfall", 3, True, "notfall_medizinisch"),
    ("verletzt",                 "Notfall", 3, False, "notfall_medizinisch"),
    ("verletzung",               "Notfall", 3, False, "notfall_medizinisch"),
    ("ohnmacht",                 "Notfall", 3, False, "notfall_medizinisch"),
    ("bewusstlos",               "Notfall", 3, False, "notfall_medizinisch"),
    ("krankenwagen",             "Notfall", 3, False, "notfall_medizinisch"),
    ("sachgefahr",               "Notfall", 3, True, "notfall_wasser"),
    ("einsturzgefahr",           "Notfall", 3, True, "notfall_wasser"),
]


def create_keywords_xlsx() -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Keywords"
    header = ["Keyword", "Kategorie", "Prioritaet", "Vor_Ort_noetig", "Template"]
    ws.append(header)
    fill = PatternFill("solid", fgColor="1F4E78")
    font = Font(bold=True, color="FFFFFF")
    for col in range(1, len(header) + 1):
        c = ws.cell(row=1, column=col)
        c.fill = fill; c.font = font
        c.alignment = Alignment(horizontal="center")
    for kw in KEYWORDS:
        ws.append(kw)
    widths = {"A": 32, "B": 18, "C": 12, "D": 16, "E": 32}
    for col, w in widths.items():
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A2"
    path = DATA_DIR / "keywords.xlsx"
    wb.save(path)
    print(f"  -> {path.relative_to(Path.cwd())}  ({len(KEYWORDS)} Keywords)")


# ---------------------------------------------------------------------------
# TEST EMAILS
# ---------------------------------------------------------------------------
TEST_EMAILS = [
    # --- Sanitaer (Standard + Variationen) -------------------------------
    ("Anna Schmidt",   "anna.schmidt@beispielmail.de",
        "WC verstopft",
        "Hallo, meine Toilette ist seit gestern Abend verstopft und laesst sich nicht mehr spuelen. Was soll ich tun? Viele Gruesse"),
    ("Tom Mueller",    "tm@beispielmail.de",
        "Wasserhahn tropft seit Tagen",
        "Hallo, der Wasserhahn in der Kueche tropft seit ein paar Tagen leicht. Kein Notfall, aber es nervt."),
    ("Julia Reiter",   "julia.r@beispielmail.de",
        "Spuele in der Kueche verstopft",
        "Hallo, der Abfluss in der Kuechenspuele ist verstopft. Das Wasser laeuft kaum noch ab."),
    ("Stefan Voigt",   "voigt@beispielmail.de",
        "Kein warmes Wasser mehr",
        "Seit heute morgen kommt nur noch kaltes Wasser aus den Haehnen. Ist der Boiler kaputt?"),

    # --- Heizung ----------------------------------------------------------
    ("Lisa Wagner",    "lisa.wagner@beispielmail.de",
        "Heizung wird nicht warm",
        "Die Heizung im Wohnzimmer wird seit gestern nicht mehr richtig warm. Alle anderen Heizkoerper funktionieren normal."),
    ("Karin Lange",    "k.lange@beispielmail.de",
        "Heizkoerper gluckert laut",
        "Mein Heizkoerper im Schlafzimmer gluckert seit Tagen ziemlich laut. Muss man da entlueften?"),

    # --- Elektro ----------------------------------------------------------
    ("Peter Klein",    "p.klein@beispielmail.de",
        "Rauchmelder piept",
        "Der Rauchmelder im Flur piept seit heute Morgen alle 30 Sekunden. Vermutlich leere Batterie?"),
    ("Maria Lopez",    "m.lopez@beispielmail.de",
        "Sicherung fliegt staendig raus",
        "Wenn ich Wasserkocher und Mikrowelle gleichzeitig anschalte, fliegt die Sicherung raus. Bitte mal anschauen."),
    ("Diana Schwartz", "d.schwartz@beispielmail.de",
        "Lichtschalter klemmt",
        "Der Schalter im Bad laesst sich kaum noch druecken. Vielleicht innen verharzt?"),

    # --- Tueren / Fenster -------------------------------------------------
    ("Frank Hartmann", "hartmann@beispielmail.de",
        "Fenstergriff im Schlafzimmer locker",
        "Der Griff am Schlafzimmerfenster ist ganz locker geworden, man kann ihn drehen ohne dass das Fenster auf geht."),
    ("Sven Becker",    "becker@beispielmail.de",
        "Rollladen klemmt",
        "Der Rollladen in der Kueche laesst sich nur noch zu Haelfte hochziehen, dann blockiert er."),

    # --- Kueche -----------------------------------------------------------
    ("Heinz Vogel",    "vogel@beispielmail.de",
        "Schranktuer haengt schief",
        "Die Schranktuer in meiner Kueche haengt schief. Kein dringender Fall."),
    ("Petra Adam",     "p.adam@beispielmail.de",
        "Backofen heizt nicht mehr",
        "Mein Einbau-Backofen heizt seit gestern nicht mehr. Display geht an, aber er bleibt kalt."),

    # --- Schimmel / Vermieter --------------------------------------------
    ("Sandra Hoffmann","s.hoffmann@beispielmail.de",
        "Schimmel im Badezimmer",
        "Hallo, ich habe an der Decke ueber der Dusche dunkle Flecken entdeckt, sieht aus wie Schimmel."),
    ("Eva Berger",     "berger.eva@beispielmail.de",
        "Wand muss gestrichen werden",
        "Die Wand im Flur ist an mehreren Stellen vergilbt. Koennten Sie das streichen lassen?"),
    ("Tim Koehler",    "t.koehler@beispielmail.de",
        "Frage zur Nebenkostenabrechnung",
        "Ich habe gerade die Nebenkostenabrechnung erhalten und habe ein paar Rueckfragen."),

    # --- Notfaelle --------------------------------------------------------
    ("Familie Bauer",  "bauer.familie@beispielmail.de",
        "DRINGEND - Wasser laeuft aus der Wand!",
        "Bei uns im Bad tritt Wasser aus der Wand neben dem Waschbecken aus. Es wird immer mehr. Bitte schnell helfen!"),
    ("Familie Yilmaz", "yilmaz@beispielmail.de",
        "GASGERUCH IM TREPPENHAUS",
        "Es riecht im Treppenhaus stark nach Gas, vor allem im Erdgeschoss! Was sollen wir tun?"),
    ("Klaus Schwarz",  "k.schwarz@beispielmail.de",
        "Brand im Keller!!",
        "Aus dem Kellerabteil 12 kommt Rauch und es riecht verbrannt! Bitte sofort kommen!"),
    ("Mark Stahl",     "m.stahl@beispielmail.de",
        "Eingeschlossen im Aufzug",
        "Hilfe, mein Sohn steckt im Aufzug fest. Knopf wird nicht beantwortet."),

    # --- Aufzug / Aussen --------------------------------------------------
    ("Erika Wolf",     "wolf@beispielmail.de",
        "Aufzug bleibt staendig stehen",
        "Der Aufzug bleibt immer wieder im 3. OG haengen und faehrt nicht weiter. Das ist nervig."),
    ("Robert Funk",    "r.funk@beispielmail.de",
        "Treppenhauslicht im 2. OG defekt",
        "Hallo, die Lampe im Treppenhaus 2. OG geht nicht mehr. Wird abends ziemlich dunkel."),

    # --- Muell / Schaedlinge ---------------------------------------------
    ("Sabine Roth",    "s.roth@beispielmail.de",
        "Muellcontainer ueberfuellt",
        "Der gelbe Container ist seit Tagen ueberfuellt, Muell liegt drumherum."),
    ("Hans Peters",    "peters@beispielmail.de",
        "Ratte im Hinterhof gesehen!",
        "Heute Morgen habe ich eine grosse Ratte im Hinterhof gesehen. Bitte unbedingt was tun!"),

    # --- Termin-Verwaltung -----------------------------------------------
    ("Markus Beck",    "m.beck@beispielmail.de",
        "Termin Donnerstag absagen",
        "Hallo, ich kann den Termin am Donnerstag leider nicht wahrnehmen. Bitte um Verschiebung."),
    ("Birgit Roth",    "birgit.roth@beispielmail.de",
        "Termin verschieben",
        "Guten Tag, ich brauche einen anderen Termin als den vereinbarten. Vielleicht naechste Woche?"),
]


def create_test_emails_xlsx() -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Eingang"
    header = ["Empfangen_am", "Absender_Name", "Absender_Mail", "Betreff", "Body"]
    ws.append(header)
    fill = PatternFill("solid", fgColor="1F4E78")
    font = Font(bold=True, color="FFFFFF")
    for col in range(1, len(header) + 1):
        c = ws.cell(row=1, column=col)
        c.fill = fill; c.font = font
        c.alignment = Alignment(horizontal="center")
    base_time = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)
    for i, (name, mail, subj, body) in enumerate(TEST_EMAILS):
        received = base_time + timedelta(minutes=i * 13)
        ws.append([received, name, mail, subj, body])
    ws.column_dimensions["A"].width = 20
    ws.column_dimensions["B"].width = 22
    ws.column_dimensions["C"].width = 30
    ws.column_dimensions["D"].width = 38
    ws.column_dimensions["E"].width = 80
    ws.freeze_panes = "A2"
    for row in range(2, len(TEST_EMAILS) + 2):
        ws.row_dimensions[row].height = 30
        ws.cell(row=row, column=5).alignment = Alignment(wrap_text=True, vertical="top")
    path = DATA_DIR / "test_emails.xlsx"
    wb.save(path)
    print(f"  -> {path.relative_to(Path.cwd())}  ({len(TEST_EMAILS)} Test-Mails)")


# ---------------------------------------------------------------------------
# CALENDAR
# ---------------------------------------------------------------------------
def create_calendar_xlsx() -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Termine"
    header = [
        "Termin_ID", "Datum", "Uhrzeit", "Dauer_Min", "Mieter",
        "Adresse", "Problem", "Kategorie", "Prioritaet", "Status",
    ]
    ws.append(header)
    fill = PatternFill("solid", fgColor="1F4E78")
    font = Font(bold=True, color="FFFFFF")
    for col in range(1, len(header) + 1):
        c = ws.cell(row=1, column=col)
        c.fill = fill; c.font = font
        c.alignment = Alignment(horizontal="center")

    base = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0)
    vorbelegt = [
        (base + timedelta(days=1, hours=0), 60, "Karin Lange",
         "Hauptstr. 12, 80331 Muenchen", "Heizung entlueften", "Heizung", 2, "geplant"),
        (base + timedelta(days=2, hours=2), 30, "Otto Krause",
         "Hauptstr. 12, 80331 Muenchen", "Tuerdichtung wechseln", "Tueren_Fenster", 1, "geplant"),
        (base + timedelta(days=4, hours=1), 45, "Susanne Maier",
         "Hauptstr. 14, 80331 Muenchen", "Briefkastenschloss tauschen", "Tueren_Fenster", 1, "geplant"),
    ]
    for idx, (dt, dauer, mieter, adresse, problem, kat, prio, status) in enumerate(vorbelegt, start=1):
        ws.append([
            f"T-{idx:04d}",
            dt.strftime("%Y-%m-%d"),
            dt.strftime("%H:%M"),
            dauer, mieter, adresse, problem, kat, prio, status,
        ])
    widths = {"A": 12, "B": 12, "C": 10, "D": 11, "E": 22, "F": 32,
              "G": 28, "H": 16, "I": 11, "J": 12}
    for col, w in widths.items():
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A2"
    path = DATA_DIR / "calendar.xlsx"
    wb.save(path)
    print(f"  -> {path.relative_to(Path.cwd())}  ({len(vorbelegt)} vorbelegte Termine)")


def main() -> None:
    print("Erzeuge Eingangs-Daten fuer den Hausmeister-Bot ...")
    create_keywords_xlsx()
    create_test_emails_xlsx()
    create_calendar_xlsx()
    print("\nFertig. Du kannst jetzt 'python3 main.py' starten.")


if __name__ == "__main__":
    main()
