"""
responder.py
------------
Baut die Antwort-Mail auf Basis des Klassifikations-Ergebnisses.

Templates sind als einfache f-String-Platzhalter ausgelegt.
"""

from __future__ import annotations


HAUSMEISTER_NAME    = "Thomas Klein"
HAUSMEISTER_TEL     = "089 / 12 34 56 78"
NOTDIENST_SANITAER  = "0800 / 1 23 45 67"
NOTDIENST_ELEKTRO   = "0800 / 7 65 43 21"
GAS_NOTDIENST       = "089 / 18 20 00"   # Stadtwerke Muenchen Gas-Notdienst
SCHLUESSELDIENST    = "0800 / 4 44 44 44"
SCHAEDLINGSBEKAEMPFER = "089 / 555 12 34"
AUFZUG_NOTRUF       = "0800 / 1 22 33 44"
VERMIETER_KONTAKT   = "Hausverwaltung Müller GmbH, Tel. 089 / 99 88 77 66, info@hv-Müller.de"


TEMPLATES = {

    # =====================================================================
    # NOTFALL
    # =====================================================================
    "notfall_gas": {
        "betreff": "WICHTIG: Sofortmaßnahme bei Gasgeruch!",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "Ihre Meldung wurde als NOTFALL erkannt.\n\n"
            "Bitte unternehmen Sie SOFORT folgende Schritte:\n"
            "  1. Öffnen Sie alle Fenster.\n"
            "  2. Verlassen Sie die Wohnung und das Haus.\n"
            "  3. Betätigen Sie KEINE elektrischen Schalter und KEINE Klingel.\n"
            "  4. Gas-Notdienst der Stadtwerke: {gas}\n"
            "  5. Bei akuter Gefahr: Feuerwehr unter 112.\n\n"
            "Der Hausmeister wurde parallel informiert.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "notfall_wasser": {
        "betreff": "WICHTIG: Sofortmaßnahmen bei Wasserschaden",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "Ihre Meldung wurde als NOTFALL eingestuft.\n\n"
            "Bitte SOFORT:\n"
            "  1. Drehen Sie den Haupthahn ab (i.d.R. im Keller).\n"
            "  2. Schalten Sie in betroffenen Räumen den Strom ab.\n"
            "  3. Rufen Sie unseren Sanitaer-Notdienst an: {notdienst}\n"
            "  4. Bei Personengefahr: Feuerwehr 112.\n\n"
            "Ein Vor-Ort-Einsatz wurde für Sie vorgemerkt. Sie hoeren in Kürze\n"
            "vom Hausmeister persönlich.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "notfall_feuer": {
        "betreff": "WICHTIG: Verdacht auf Brand - sofort Feuerwehr!",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "Ihre Meldung wurde als NOTFALL erkannt.\n\n"
            "Bitte JETZT:\n"
            "  1. Rufen Sie SOFORT die Feuerwehr unter 112 an.\n"
            "  2. Verlassen Sie das Gebaeude über das Treppenhaus.\n"
            "  3. Schliessen Sie Türen hinter sich, aber schliessen Sie nicht ab.\n"
            "  4. Nutzen Sie KEINEN Aufzug.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "notfall_strom": {
        "betreff": "WICHTIG: Sofortmaßnahmen bei Stromschlag-Gefahr",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "Ihre Meldung wurde als NOTFALL erkannt.\n\n"
            "Bitte SOFORT:\n"
            "  1. Beruehren Sie KEINE elektrischen Geräte und keine nassen Steckdosen.\n"
            "  2. Schalten Sie die zuständige Sicherung im Sicherungskasten ab.\n"
            "  3. Bei Verletzungen oder Brandgefahr: 112.\n"
            "  4. Elektro-Notdienst: {elektro}\n\n"
            "Ein Vor-Ort-Einsatz wurde vorgemerkt.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "notfall_heizung_winter": {
        "betreff": "WICHTIG: Heizungsausfall wird priorisiert",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "ein kompletter Heizungsausfall in der kalten Jahreszeit ist ein\n"
            "dringender Fall.\n\n"
            "Bitte machen Sie folgendes:\n"
            "  1. Kontrollieren Sie kurz, ob die Heizungsanlage im Keller laeuft.\n"
            "  2. Schliessen Sie Fenster, um Wärme zu halten.\n\n"
            "Ein Vor-Ort-Termin wird mit hoechster Prioritaet eingeplant - Sie\n"
            "hoeren in Kürze von uns.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "notfall_aufzug": {
        "betreff": "WICHTIG: Personen im Aufzug eingeschlossen",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "wenn Personen im Aufzug eingeschlossen sind:\n\n"
            "  1. Druecken Sie den Notrufknopf im Aufzug.\n"
            "  2. Rufen Sie den Aufzug-Notdienst: {aufzug}\n"
            "  3. Bei medizinischen Problemen oder Panik: 112.\n"
            "  4. Bitte beruhigen Sie die eingeschlossene Person, ein\n"
            "     Techniker wird in Kürze vor Ort sein.\n\n"
            "Der Hausmeister wurde ebenfalls verstaendigt.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "notfall_aussperrung": {
        "betreff": "Aussperrung - bitte Schlüsseldienst kontaktieren",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "für Aussperrungen ist der Hausmeister leider nicht zuständig.\n\n"
            "Bitte kontaktieren Sie direkt:\n"
            "  Schlüsseldienst: {schluesseldienst}\n\n"
            "Hinweis: Bitten Sie immer um eine Kostenvoranschlag VOR der Oeffnung,\n"
            "ueberprüfen Sie den Personalausweis des Mitarbeiters und lassen Sie\n"
            "sich eine Rechnung ausstellen.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "notfall_einbruch": {
        "betreff": "Einbruch - bitte sofort Polizei rufen",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "wir haben Ihre Meldung erhalten und sind sehr betroffen.\n\n"
            "Bitte SOFORT:\n"
            "  1. Polizei anrufen: 110\n"
            "  2. NICHT die Wohnung betreten, falls noch nicht geschehen.\n"
            "  3. NICHTS am Tatort beruehren oder veraendern.\n"
            "  4. Bei Verletzten zusaetzlich 112.\n\n"
            "Wir sichern die Tuer/Fenster, sobald die Polizei das freigibt.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "notfall_schaedling": {
        "betreff": "Schädlingsbefall - akute Gesundheitsgefahr",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "Bettwanzen / akuter Schädlingsbefall ist ein dringender Fall, da\n"
            "Gesundheitsgefahr besteht. Wir kuemmern uns sofort.\n\n"
            "Bitte:\n"
            "  1. Lueften Sie die betroffenen Raeume kurz.\n"
            "  2. Lagern Sie Lebensmittel verschlossen.\n"
            "  3. Wir haben den Schädlingsbekämpfer informiert: {schaedling}\n\n"
            "Ein Termin wird mit hoechster Prioritaet eingeplant.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "notfall_medizinisch": {
        "betreff": "WICHTIG: Medizinischer Notfall / Personengefahr",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "Ihre Meldung deutet auf eine medizinische Notlage oder\n"
            "Personengefahr hin.\n\n"
            "Bitte handeln Sie SOFORT:\n"
            "  1. Rufen Sie den Rettungsdienst: 112\n"
            "  2. Leisten Sie Erste Hilfe, soweit Sie es können.\n"
            "  3. Sichern Sie die Unfallstelle, damit niemand weiteres\n"
            "     gefährdet wird.\n"
            "  4. Warten Sie auf den Rettungsdienst und weisen Sie ihn ein.\n\n"
            "Der Hausmeister wurde parallel informiert und ist erreichbar\n"
            "unter: {telefon}\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    # =====================================================================
    # SELBSTHILFE
    # =====================================================================
    "selbsthilfe_wc": {
        "betreff": "WC verstopft - Tipps zur Selbsthilfe",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "vielen Dank für Ihre Nachricht. Bevor wir einen Termin vereinbaren,\n"
            "können Sie in der Regel selbst Folgendes versuchen:\n\n"
            "  - Eine WC-Saugglocke (Poempel) benutzen.\n"
            "  - Vorsichtig eine Reinigungsspirale einsetzen.\n"
            "  - BITTE KEINE aggressiven Chemikalien (Rohrfrei o.ae.) verwenden.\n\n"
            "WICHTIG: Falls Wasser aus dem WC überläuft oder in den Raum austritt,\n"
            "ist das ein NOTFALL! Bitte in dem Fall:\n"
            "  1. Eckventil am WC zudrehen (kleiner Hahn an der Wand).\n"
            "  2. Sofort unseren Sanitär-Notdienst anrufen: {notdienst}\n"
            "  3. Handtücher/Lappen unterlegen, um Wasserschäden zu vermeiden.\n\n"
            "Sollte das nicht helfen, antworten Sie einfach auf diese Mail.\n"
            "Wir schicken Ihnen dann einen Terminvorschlag.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "selbsthilfe_abfluss": {
        "betreff": "Abfluss verstopft - Tipps",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "bei einem verstopften Abfluss helfen oft folgende Schritte:\n\n"
            "  - Sieb / Haarsieb herausnehmen und reinigen.\n"
            "  - Den Siphon unter dem Becken vorsichtig oeffnen und ausspuelen.\n"
            "  - Eine Saugglocke probieren.\n\n"
            "Wenn das Wasser danach immer noch nicht abfliesst, melden Sie sich\n"
            "bitte zurück - dann vereinbaren wir einen Termin.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "selbsthilfe_tropfen": {
        "betreff": "Tropfender Wasserhahn - Tipps & nächste Schritte",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "vielen Dank für Ihre Meldung. Ein tropfender Wasserhahn ist meistens\n"
            "kein Notfall, sollte aber zeitnah behoben werden, da sonst unnötig\n"
            "Wasser verschwendet wird.\n\n"
            "Was Sie selbst versuchen können:\n\n"
            "  1. Prüfen Sie, ob der Hahn richtig zugedreht ist.\n"
            "  2. Bei Einhebelmischern: Bewegen Sie den Hebel\n"
            "     mehrmals auf und zu - manchmal löst sich Kalk.\n"
            "  3. Perlator (Sieb am Auslauf) abschrauben und\n"
            "     unter Wasser reinigen - oft hilft das schon.\n"
            "  4. Als Sofortmaßnahme: Drehen Sie das Eckventil unter\n"
            "     dem Waschbecken zu (kleiner Hahn an der Wand),\n"
            "     um das Tropfen zu stoppen.\n"
            "  5. NICHT selbst den Hahn auseinanderbauen -\n"
            "     das übernehmen wir für Sie.\n\n"
            "Sollte das Tropfen stärker werden oder Sie einen Termin\n"
            "wünschen, antworten Sie einfach auf diese Mail.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "selbsthilfe_heizung": {
        "betreff": "Heizung wird nicht warm - bitte kurz prüfen",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "bevor wir vorbeikommen, können Sie kurz folgende Punkte prüfen:\n\n"
            "  - Steht das Thermostat tatsaechlich auf Stufe 3 oder höher?\n"
            "  - Funktionieren andere Heizkörper in der Wohnung normal?\n"
            "  - Ist die Heizung lauwarm, oder bleibt sie ganz kalt?\n\n"
            "Bitte versuchen Sie NICHT, den Heizkörper selbst zu entlueften -\n"
            "das uebernehmen wir gerne für Sie.\n\n"
            "Ein Termin-Vorschlag folgt mit separater Mail.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "selbsthilfe_elektro": {
        "betreff": "Sicherung / Steckdose / Lampe - bitte kurz prüfen",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "bevor wir einen Termin vereinbaren, bitte kurz prüfen:\n\n"
            "  - Sicherung im Sicherungskasten wieder eingeschaltet?\n"
            "  - Funktioniert ein anderes Geraet an derselben Steckdose?\n"
            "  - Funktioniert das Geraet an einer anderen Steckdose?\n"
            "    (Geraet ausstecken und an anderer Steckdose testen.)\n"
            "  - Bei Lampen: Ist das Leuchtmittel (Glühbirne / LED)\n"
            "    durchgebrannt? Falls ja, bitte selbst tauschen.\n"
            "  - Bei Herd / Ofen (Starkstrom): NICHT selbst reparieren!\n"
            "    Bitte Sicherung auslassen und uns kontaktieren.\n\n"
            "Sollte es weiterhin nicht funktionieren, melden Sie sich bitte\n"
            "zurück. Wir schicken einen Terminvorschlag.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "rauchmelder_hinweis": {
        "betreff": "Rauchmelder piept - Termin folgt zeitnah",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "ein piepender Rauchmelder bedeutet meistens leere Batterie. Da in der\n"
            "Wohnung die Rauchmelderpflicht gilt, vereinbaren wir zeitnah einen Termin.\n\n"
            "Falls das Piepen sehr stoert, können Sie den Melder VORÜBERGEHEND\n"
            "abnehmen - bitte bauen Sie ihn aber nach unserem Termin wieder ein.\n\n"
            "Ein Terminvorschlag folgt in separater Mail.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    # =====================================================================
    # TERMIN (mit Buchungslink)
    # =====================================================================
    "termin_vorschlag": {
        "betreff": "Terminvorschlag für Ihre Meldung",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "für Ihre Meldung schlagen wir folgenden Termin vor:\n\n"
            "  Datum:    {datum}\n"
            "  Uhrzeit:  {uhrzeit} Uhr\n"
            "  Dauer:    ca. {dauer} Minuten\n"
            "  Kategorie: {kategorie}\n\n"
            "Möchten Sie einen anderen Termin? Unter folgendem Link\n"
            "sehen Sie alle freien Zeitfenster und können direkt buchen:\n\n"
            "  -> {booking_url}\n\n"
            "Falls der vorgeschlagene Termin passt, müssen Sie nichts weiter tun.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "info_anfrage": {
        "betreff": "Rückfrage zu Ihrer Meldung",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "vielen Dank für Ihre Meldung. Damit wir die Reparatur richtig vorbereiten\n"
            "können, brauchen wir noch ein paar Infos:\n\n"
            "  - Können Sie 1-2 Fotos vom Problem schicken?\n"
            "  - Seit wann tritt das Problem auf?\n"
            "  - Sind Sie tagsüber zwischen 8 und 16 Uhr erreichbar?\n\n"
            "Nach Erhalt schicken wir Ihnen einen Terminvorschlag.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    # =====================================================================
    # VERMIETER
    # =====================================================================
    "vermieter_zuständig": {
        "betreff": "Ihre Meldung - Zuständigkeit Vermieter",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "vielen Dank für Ihre Nachricht. Der gemeldete Punkt faellt in der Regel\n"
            "nicht in den Aufgabenbereich des Hausmeisters, sondern wird vom Vermieter\n"
            "bzw. der Hausverwaltung bearbeitet.\n\n"
            "Bitte wenden Sie sich an:\n"
            "  {vermieter}\n\n"
            "Wir leiten Ihre Meldung parallel an die Hausverwaltung weiter, damit Sie\n"
            "nicht alles doppelt schreiben müssen.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "vermieter_kaufmaennisch": {
        "betreff": "Vertrags-/Abrechnungsfrage - bitte an Hausverwaltung",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "Vertrags- und Abrechnungsthemen werden direkt von der Hausverwaltung\n"
            "bearbeitet, nicht vom Hausmeister.\n\n"
            "Bitte wenden Sie sich an:\n"
            "  {vermieter}\n\n"
            "Dort werden Sie zu folgenden Themen weiterhelfen:\n"
            "  - Mietvertrag, Kündigung, Untervermietung\n"
            "  - Neben- und Heizkostenabrechnung\n"
            "  - Kaution, Mietminderung\n"
            "  - Haustier-Erlaubnis\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "nachbarschaft": {
        "betreff": "Nachbarschaftskonflikt - bitte an Hausverwaltung",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "Konflikte mit Nachbarn (Lärm, Ruhezeiten, etc.) werden von der\n"
            "Hausverwaltung bearbeitet, nicht vom Hausmeister.\n\n"
            "Bitte wenden Sie sich an:\n"
            "  {vermieter}\n\n"
            "Bei akuter Ruhestörung (z.B. später Abend) können Sie auch die\n"
            "Polizei verstaendigen, das ist die zuständige Stelle.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    # =====================================================================
    # MUELL / SCHAEDLINGE / SCHLUESSEL
    # =====================================================================
    "Müll_hinweis": {
        "betreff": "Müll-Thema - so gehen wir vor",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "vielen Dank für Ihren Hinweis. Folgendes können wir tun:\n\n"
            "  - Bei überfülltem Container: Wir bestellen eine Sonderleerung.\n"
            "  - Bei falscher Mülltrennung: Wir haengen einen Hinweis aus.\n"
            "  - Bei SperrMüll: Bitte melden Sie ihn online beim AWM an\n"
            "    (https://www.awm-muenchen.de).\n\n"
            "Falls es um etwas Akutes (z.B. Geruch, Ratten am Müllplatz) geht,\n"
            "kommen wir kurzfristig vorbei.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "schaedlinge_hinweis": {
        "betreff": "Schädlingsbefall - wir kontaktieren den Fachbetrieb",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "vielen Dank für Ihre Meldung. Bei Schädlingen kontaktieren wir den\n"
            "professionellen Schädlingsbekämpfer für das Haus:\n"
            "  {schaedling}\n\n"
            "Bitte:\n"
            "  - Lagern Sie Lebensmittel verschlossen.\n"
            "  - Halten Sie Müll drinnen verschlossen.\n"
            "  - Wenn möglich: Senden Sie ein Foto der Stelle.\n\n"
            "Ein Termin für die Inspektion wird mit hoher Prioritaet eingeplant.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "schluessel_hinweis": {
        "betreff": "Schlüssel-Anliegen - so gehen wir vor",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "für Schlüssel-Themen können wir Folgendes tun:\n\n"
            "  - Verlorener Schlüssel: Aus Sicherheitsgründen empfehlen wir,\n"
            "    den Zylinder zu tauschen. Die Kosten traegt der Mieter.\n"
            "  - Reserve-Schlüssel: Wenn bei der Hausverwaltung hinterlegt,\n"
            "    können wir ihn nach Termin-Vereinbarung herausgeben.\n"
            "  - Aussperrung: Bitte direkt den Schlüsseldienst rufen:\n"
            "    {schluesseldienst}\n\n"
            "Bitte teilen Sie uns kurz mit, um welchen Fall es geht.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    # =====================================================================
    # TERMIN-VERWALTUNG
    # =====================================================================
    "termin_absage_bestaetigung": {
        "betreff": "Ihre Terminabsage - bitte um neuen Wunschtermin",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "wir haben Ihre Terminabsage zur Kenntnis genommen.\n"
            "Damit wir einen neuen Termin einplanen können, schicken Sie uns bitte\n"
            "2-3 mögliche Zeitfenster (Mo-Fr 8-16 Uhr).\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "termin_verschiebung": {
        "betreff": "Terminverschiebung - bitte um Wunschzeitpunkt",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "kein Problem - wir verschieben Ihren Termin gerne.\n"
            "Bitte nennen Sie uns 2-3 mögliche Alternativen (Mo-Fr 8-16 Uhr),\n"
            "dann reservieren wir einen neuen Slot.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "termin_bestaetigung": {
        "betreff": "Vielen Dank für die Terminbestaetigung",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "vielen Dank für die Bestaetigung. Wir kommen wie vereinbart vorbei.\n"
            "Bitte sorgen Sie dafuer, dass jemand die Wohnung zugaenglich macht.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    # =====================================================================
    # NEUE SELBSTHILFE-TEMPLATES
    # =====================================================================
    "selbsthilfe_waschmaschine": {
        "betreff": "Waschmaschine - Tipps zur Selbsthilfe",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "bevor wir einen Techniker schicken, prüfen Sie bitte Folgendes:\n\n"
            "  - Flusensieb reinigen: Unten an der Front befindet sich eine\n"
            "    kleine Klappe. Sieb herausdrehen und saeubern.\n"
            "  - Zulaufschlauch prüfen: Ist der Wasserhahn aufgedreht?\n"
            "    Ist der Schlauch geknickt?\n"
            "  - Ablaufschlauch: Haengt er zu hoch oder ist er verstopft?\n"
            "  - Bei Vibrationen: Steht die Maschine gerade? Sind die\n"
            "    Transportsicherungen entfernt?\n"
            "  - Bei Geruch: Einmal bei 90 Grad mit Spülmaschinen-Reiniger\n"
            "    oder Natron leer laufen lassen.\n\n"
            "Sollte das Problem weiterhin bestehen, vereinbaren wir gerne\n"
            "einen Vor-Ort-Termin.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "selbsthilfe_fenster": {
        "betreff": "Fenster-Problem - Tipps und nächste Schritte",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "bei Fensterproblemen können Sie Folgendes prüfen:\n\n"
            "  - Beschlagene Fenster: Regelmäßig stosslueften (3x täglich\n"
            "    5-10 Minuten). Kondenswasser ist meistens kein Defekt.\n"
            "  - Fenster zieht: Prüfen Sie, ob die Gummidichtung intakt ist.\n"
            "    Wenn sie brüchig oder verhärtet ist, tauschen wir sie.\n"
            "  - Fenster klemmt: Versuchen Sie, den Griff in Kippstellung\n"
            "    zu bringen und dann ganz zu schliessen.\n"
            "  - Griff locker: Die Abdeckplatte am Griff um 90 Grad drehen\n"
            "    und die Schrauben nachziehen.\n\n"
            "WICHTIG: Bitte wenden Sie KEINE Gewalt an! Wenn ein Fenster\n"
            "klemmt oder sich nicht bewegen lässt, lieber nicht weiter\n"
            "versuchen - wir kommen vorbei und beheben das Problem.\n\n"
            "Falls die Tipps nicht helfen, melden Sie sich bitte zurück.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "selbsthilfe_tuer": {
        "betreff": "Tuer-Problem - Tipps und nächste Schritte",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "bei Tuerproblemen können Sie oft selbst Abhilfe schaffen:\n\n"
            "  - Tuer quietscht: Ein paar Tropfen Oel (z.B. WD-40 oder\n"
            "    Nähmaschinenöl) an die Scharniere geben.\n"
            "  - Tuer schleift am Boden: Prüfen Sie, ob die Schrauben an\n"
            "    den Scharnieren fest sind. Ggf. nachziehen.\n"
            "  - Tuer schliesst nicht richtig: Das Schliesblech im Rahmen\n"
            "    ist möglicherweise verschoben. Das korrigieren wir gerne.\n\n"
            "WICHTIG: Bitte wenden Sie KEINE Gewalt an! Wenn eine Tür\n"
            "blockiert oder klemmt, lieber nicht mit Kraft drücken -\n"
            "das kann den Rahmen oder das Schloss beschädigen.\n\n"
            "Falls die Tuer nicht mehr richtig zu geht oder ein Sicherheits-\n"
            "problem besteht, vereinbaren wir umgehend einen Termin.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "selbsthilfe_geruch": {
        "betreff": "Unangenehmer Geruch - Tipps und nächste Schritte",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "unangenehme Gerüche in der Wohnung haben oft einfache Ursachen:\n\n"
            "  - Abfluss riecht: Wenn ein Abfluss laenger nicht benutzt wird,\n"
            "    trocknet der Siphon aus. Einfach Wasser laufen lassen.\n"
            "  - Geruch aus dem WC: Spuelen Sie einmal kraeftig und prüfen\n"
            "    Sie, ob der Spülrand sauber ist.\n"
            "  - Muffiger Geruch: Regelmäßig lueften und Feuchtigkeit\n"
            "    vermeiden. Bei Verdacht auf Schimmel melden Sie sich bitte.\n"
            "  - Kanalgeruch: Kann auf ein defektes Rohr hindeuten.\n"
            "    Bitte melden Sie sich in dem Fall umgehend.\n\n"
            "WICHTIG: Bei Gasgeruch SOFORT Fenster oeffnen, Wohnung verlassen\n"
            "und Gas-Notdienst anrufen: {gas}\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "selbsthilfe_garten": {
        "betreff": "Garten- / Aussenanlagen - Information",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "vielen Dank für Ihren Hinweis zu den Aussenanlagen.\n\n"
            "Die Pflege der Gemeinschaftsflaechen (Rasen, Hecken, Wege) wird\n"
            "regelmäßig vom Hausmeister-Service durchgefuehrt. Falls etwas\n"
            "Dringendes ansteht (z.B. umgestuerzte Baeume, gefaehrliche Aeste),\n"
            "kuemmern wir uns zeitnah.\n\n"
            "Für Ihren eigenen Balkon / Ihre Terrasse:\n"
            "  - Blumenkaesten bitte sicher befestigen (Sturmgefahr)\n"
            "  - Kein Wasser auf darunterliegende Balkone ablaufen lassen\n"
            "  - Grillverbot beachten (laut Hausordnung)\n\n"
            "Bei Fragen melden Sie sich gerne.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    # =====================================================================
    # FOTO-NACHREICHUNG / ZUGANG
    # =====================================================================
    "foto_nachreichung": {
        "betreff": "Vielen Dank für Ihre Fotos / Zusatzinfos",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "vielen Dank, dass Sie uns die zusätzlichen Informationen bzw.\n"
            "Fotos geschickt haben. Das hilft uns, die Reparatur besser\n"
            "vorzubereiten.\n\n"
            "Wir prüfen Ihre Unterlagen und melden uns zeitnah mit einem\n"
            "Terminvorschlag bei Ihnen.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    "zugang_klaerung": {
        "betreff": "Zugang zu Ihrer Wohnung - bitte kurz klären",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "vielen Dank für Ihre Nachricht. Damit wir den Termin reibungslos\n"
            "durchführen können, brauchen wir folgende Informationen:\n\n"
            "  1. Sind Sie zum Termin persönlich anwesend?\n"
            "  2. Falls nicht: Liegt ein Schlüssel bei der Hausverwaltung?\n"
            "     Oder gibt es eine Vertrauensperson, die aufschließen kann?\n"
            "  3. Wie lautet Ihr Klingelname? (falls abweichend)\n"
            "  4. Gibt es Besonderheiten beim Zugang?\n"
            "     (z.B. Hinterhof, Code für Haustür, Stockwerk)\n\n"
            "Bitte antworten Sie kurz auf diese Mail, damit wir alles\n"
            "vorbereiten können.\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    # =====================================================================
    # VERMIETER - SCHIMMEL SPEZIFISCH
    # =====================================================================
    "vermieter_schimmel": {
        "betreff": "Schimmel-/Feuchtigkeitsmeldung - wichtige Rückfragen",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "vielen Dank für Ihre Meldung. Schimmel und Feuchtigkeit sind\n"
            "ein ernstes Thema, das in der Regel von der Hausverwaltung\n"
            "bzw. dem Vermieter bearbeitet wird.\n\n"
            "Damit wir die Situation richtig einschätzen können, bitten\n"
            "wir Sie um folgende Informationen:\n\n"
            "  1. Seit wann besteht das Problem? (Tage/Wochen/Monate?)\n"
            "  2. Wie groß ist die betroffene Fläche ungefähr?\n"
            "     (Handteller-groß? Ganzer Wandabschnitt?)\n"
            "  3. In welchem Raum? (Bad, Schlafzimmer, Küche?)\n"
            "  4. Wie lüften Sie? (Stoßlüften, Dauerkipp, selten?)\n"
            "  5. Wie heizen Sie den betroffenen Raum?\n"
            "  6. Können Sie 1-2 Fotos der betroffenen Stelle senden?\n\n"
            "Wir leiten Ihre Meldung parallel an die Hausverwaltung weiter:\n"
            "  {vermieter}\n\n"
            "Bei akutem Wassereintritt oder starker Ausbreitung rufen\n"
            "Sie bitte direkt an: {telefon}\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },

    # =====================================================================
    # FALLBACK
    # =====================================================================
    "manuell_prüfen": {
        "betreff": "Ihre Meldung wird vom Hausmeister persönlich gesichtet",
        "body": (
            "Sehr geehrte/r {name},\n\n"
            "vielen Dank für Ihre Nachricht. Da wir Ihr Anliegen nicht eindeutig\n"
            "einer Standard-Kategorie zuordnen können, sieht sich der Hausmeister\n"
            "Ihre Meldung persönlich an und meldet sich in Kürze bei Ihnen.\n\n"
            "Bei einem akuten Problem rufen Sie uns gerne direkt an: {telefon}\n\n"
            "Mit freundlichen Grüßen\n{hausmeister}"
        ),
    },
}


def build_response(
    classification: dict,
    mieter_name: str,
    termin: dict | None = None,
    ticket_id: str = "",
    original_mail: str = "",
) -> dict:
    """
    Args:
        classification:  Output von classifier.classify()
        mieter_name:     "Anna Schmidt" o.ae.
        termin:          dict mit datum/uhrzeit/dauer, falls Termin gebucht wurde
        ticket_id:       "TCK-0045" für den Buchungslink
        original_mail:   Originaltext der Mieter-Mail (für KI-Personalisierung)
    Returns:
        dict mit 'betreff', 'body', 'template_used'
    """
    tpl_name = classification.get("template", "manuell_prüfen")

    # Bei Vor-Ort-Bedarf + Termin vorhanden -> Termin-Vorschlag verwenden
    if (
        termin
        and classification.get("vor_ort_noetig")
        and not classification.get("ist_notfall")
        and not classification.get("ist_vermieter_zuständig")
    ):
        tpl_name = "termin_vorschlag"

    tpl = TEMPLATES.get(tpl_name, TEMPLATES["manuell_prüfen"])
    vorname = mieter_name.split()[0] if mieter_name else "Mieter/in"

    booking_url = f"http://192.168.2.53:5050/buchen/{ticket_id}" if ticket_id else "(Link folgt)"

    fill = {
        "name":             vorname,
        "hausmeister":      HAUSMEISTER_NAME,
        "telefon":          HAUSMEISTER_TEL,
        "notdienst":        NOTDIENST_SANITAER,
        "elektro":          NOTDIENST_ELEKTRO,
        "gas":              GAS_NOTDIENST,
        "schluesseldienst": SCHLUESSELDIENST,
        "schaedling":       SCHAEDLINGSBEKAEMPFER,
        "aufzug":           AUFZUG_NOTRUF,
        "vermieter":        VERMIETER_KONTAKT,
        "kategorie":        classification.get("kategorie", ""),
        "datum":            termin["datum"]   if termin else "",
        "uhrzeit":          termin["uhrzeit"] if termin else "",
        "dauer":            termin["dauer"]   if termin else "",
        "booking_url":      booking_url,
    }

    body = tpl["body"].format(**fill)

    # Buchungslink als Footer anhängen (außer bei Notfällen und Vermieter-Fällen)
    if (
        ticket_id
        and not classification.get("ist_notfall")
        and not classification.get("ist_vermieter_zustaendig")
        and tpl_name != "termin_vorschlag"  # hat den Link schon im Text
    ):
        body += (
            "\n\n---\n"
            "Möchten Sie einen Vor-Ort-Termin vereinbaren?\n"
            f"Hier können Sie direkt online buchen: {booking_url}\n"
        )

    # --- KI-Personalisierung (optional) -----------------------------------
    try:
        import ai_engine
        if ai_engine.is_available() and ai_engine.AI_PERSONALIZE and original_mail:
            personalized = ai_engine.ai_personalize(
                template_body=body,
                mieter_name=mieter_name,
                original_mail=original_mail,
                kategorie=classification.get("kategorie", ""),
            )
            if personalized:
                body = personalized
    except Exception:
        pass  # KI nicht verfuegbar -> Template-Antwort verwenden

    return {
        "betreff":       tpl["betreff"].format(**fill),
        "body":          body,
        "template_used": tpl_name,
    }


if __name__ == "__main__":
    demo = {
        "kategorie": "Sanitaer", "prioritaet": 2, "vor_ort_noetig": False,
        "ist_vermieter_zuständig": False, "ist_notfall": False,
        "ist_termin_verwaltung": False, "template": "selbsthilfe_wc",
        "matched_keywords": ["wc verstopft"], "confidence": "hoch",
    }
    r = build_response(demo, "Anna Schmidt")
    print(r["betreff"])
    print("-" * 60)
    print(r["body"])
