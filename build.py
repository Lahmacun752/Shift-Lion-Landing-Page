from pathlib import Path
import json, shutil, html, re
from guide_data import GUIDES
from step9_tools import TOOLS as STEP9_TOOLS, render as render_step9_tool
from trust_pages import PAGES as TRUST_PAGES, render as render_trust_page
from reach_pages import PAGES as REACH_PAGES, render as render_reach_page

ROOT = Path(__file__).parent
SRC = ROOT / "src" / "pages"
STATIC = ROOT / "static"
OUT = ROOT / "hosting"
CONFIG = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))


def inject_before_last(text, closing_tag, content):
    """Inject into the real document footer, not a tag inside a JS template."""
    head, separator, tail = text.rpartition(closing_tag)
    return head + content + separator + tail if separator else text
GA4_MEASUREMENT_ID = "G-340H6NWJ19"

LEGACY_REDIRECT_PAGES = {"en/fruehschicht-tipps-englisch.html"}

CONTENT_IMAGES = {
    "Shift-Lion-Logo-groß.png": ("Shift-Lion-Logo-320.webp", 320, 171),
    "vorstellungsgrafik1.png": ("vorstellungsgrafik1-640.webp", 640, 1137),
    "tools-bild-deutsch.png": ("tools-bild-deutsch.webp", 1536, 1024),
    "tools-bild-englisch.png": ("tools-bild-englisch.webp", 1536, 1024),
    "kalender.jpg": ("kalender.webp", 1272, 2772),
    "schichtvergleich.png": ("schichtvergleich.webp", 1024, 1536),
    "statistik_neu.png": ("statistik_neu.webp", 941, 1672),
    "lohnrechner.png": ("lohnrechner.webp", 1024, 1536),
    "backup.png": ("backup.webp", 1536, 1024),
    "kalender_englisch.png": ("kalender_englisch.webp", 941, 1672),
    "schichtvergleich_englisch.png": ("schichtvergleich_englisch.webp", 1024, 1536),
    "statistik_englisch.png": ("statistik_englisch.webp", 1024, 1536),
    "lohnrechner_englisch.png": ("lohnrechner_englisch.webp", 1024, 1536),
    "backup_englisch.png": ("backup_englisch.webp", 1086, 1448),
}

TOOL_PAGES = {
    "arbeitszeitrechner.html", "nachtzuschlag-rechner.html",
    "ueberstunden-rechner.html", "stundenlohn-rechner.html",
    "arbeitstage-rechner.html", "feiertagszuschlag-rechner.html",
    "schichten-vergleichen.html", "schichtplaner-online.html",
    "schichtzulagen-rechner.html", "working-time-calculator.html",
    "night-allowance-calculator.html", "overtime-calculator.html",
    "hourly-wage-calculator.html", "workdays-calculator.html",
    "holiday-allowance-calculator.html", "compare-shifts.html",
}

ETAPPE6_TOOLS = {
    "nachtzuschlag-rechner.html": ("pay", "split"),
    "feiertagszuschlag-rechner.html": ("pay", "split"),
    "sonntagszuschlag-rechner.html": ("pay", "split"),
    "ueberstunden-rechner.html": ("pay", "split"),
    "stundenlohn-rechner.html": ("pay", "split"),
    "monats-schichtlohn-rechner.html": ("pay", "split"),
    "arbeitszeitrechner.html": ("time", "wide"),
    "arbeitstage-rechner.html": ("time", "wide"),
    "pausenrechner.html": ("time", "split"),
    "ruhezeit-rechner.html": ("time", "split"),
    "urlaubsanspruch-rechner.html": ("time", "split"),
    "schichtplaner-online.html": ("planning", "planner"),
    "schichtkalender-2027.html": ("planning", "planner"),
}

ETAPPE7_PAGES = {
    "ratgeber/index.html": "guide-index",
    "arbeitstage-schichtrhythmus-berechnen.html": "guide",
    "arbeitszeit-mit-pause-berechnen.html": "guide",
    "feiertagszuschlag-nachtschicht.html": "guide",
    "gemeinsame-freie-tage-schichtplan.html": "guide",
    "nachtzuschlag-berechnen.html": "guide",
    "schichtplan-online-erstellen.html": "guide",
    "schichtzulagen-berechnen.html": "guide",
    "stundenlohn-aus-gehalt-berechnen.html": "guide",
    "ueberstunden-auszahlen-oder-freizeit.html": "guide",
    "fruehschicht-tipps.html": "guide",
    "spaetschicht-tipps.html": "guide",
    "nachtschicht-tipps.html": "guide",
    "schichtarbeit-alltag.html": "guide",
    "schichtarbeit-beziehung.html": "guide",
    "schichtarbeit-ernaehrung.html": "guide",
    "schichtarbeit-familie.html": "guide",
    "schichtarbeit-fitness.html": "guide",
    "schichtarbeit-schlaf.html": "guide",
    "schichtarbeit-stress.html": "guide",
    "schichtplaner.html": "app",
    "dienstplan-app.html": "app",
    "fuer-schichtarbeiter.html": "app",
    "methodik.html": "info",
    "kontakt.html": "info",
    "impressum.html": "legal",
    "datenschutz.html": "legal",
    "konto-loeschen.html": "legal",
    "nutzungsbedingungen.html": "legal",
}

ETAPPE8_TOOLS = {
    "en/schichtplaner-online.html", "en/shift-calendar-2027.html", "en/compare-shifts.html",
    "en/working-time-calculator.html", "en/workdays-calculator.html", "en/schichtzulagen-rechner.html",
    "en/night-allowance-calculator.html", "en/holiday-allowance-calculator.html", "en/overtime-calculator.html",
    "en/hourly-wage-calculator.html", "en/monthly-shift-pay-calculator.html", "en/break-calculator.html",
    "en/sunday-allowance-calculator.html", "en/rest-period-calculator.html", "en/leave-entitlement-calculator.html",
}

def etappe8_family(path):
    if path == "en/index.html": return "home"
    if path == "en/tools/index.html": return "tools"
    if path in ETAPPE8_TOOLS: return "tool"
    if path == "en/guides/index.html": return "guide-index"
    if path in {"en/schichtplaner.html", "en/dienstplan-app.html", "en/for-shift-workers.html"}: return "app"
    if path in {"en/methodology.html", "en/contact.html"}: return "info"
    if path in {"en/privacy.html", "en/legal-notice.html"}: return "legal"
    return "guide" if path.startswith("en/") else None

# Metadata is generated during every build, so it cannot drift from the
# published URLs.  The page content remains in the source HTML; this block
# only adds search-engine information to the document head.
SEO_TITLES = {
    "arbeitszeitrechner.html": "Arbeitszeitrechner mit Pause & Überstunden | Shift Lion",
    "arbeitstage-rechner.html": "Arbeitstage-Rechner für Schichtarbeit | Shift Lion",
    "feiertagszuschlag-rechner.html": "Feiertagszuschlag-Rechner bei Nachtschicht | Shift Lion",
    "nachtzuschlag-rechner.html": "Nachtzuschlag-Rechner: Nachtstunden berechnen | Shift Lion",
    "stundenlohn-rechner.html": "Stundenlohn-Rechner: Gehalt umrechnen | Shift Lion",
    "schichten-vergleichen.html": "Schichtplaner für Paare: freie Tage finden | Shift Lion",
    "schichtplaner-online.html": "Schichtkalender online erstellen | Shift Lion",
    "schichtzulagen-rechner.html": "Schichtzulagen Rechner: Zuschläge berechnen | Shift Lion",
    "schichtplaner.html": "Schichtkalender App für Android | Shift Lion",
    "dienstplan-app.html": "Dienstplan-App für den persönlichen Kalender | Shift Lion",
    "en/working-time-calculator.html": "Time Calculator with Breaks | Shift Lion",
    "en/workdays-calculator.html": "Workdays Calculator for Shift Work | Shift Lion",
    "en/holiday-allowance-calculator.html": "Public Holiday Premium Calculator | Shift Lion",
    "en/night-allowance-calculator.html": "Night Shift Allowance Calculator | Shift Lion",
    "en/hourly-wage-calculator.html": "Hourly Wage Converter: Salary to Hourly Pay | Shift Lion",
    "en/compare-shifts.html": "Compare Shifts & Find Shared Days Off | Shift Lion",
    "en/schichtplaner-online.html": "Shift Calendar Online: Free Shift Planner | Shift Lion",
    "en/schichtzulagen-rechner.html": "Shift Allowance Calculator | Shift Lion",
    "en/schichtplaner.html": "Personal Shift Calendar App for Shift Workers | Shift Lion",
    "en/dienstplan-app.html": "Duty Roster App for Your Personal Calendar | Shift Lion",
    "en/shift-calendar-2027.html": "Create a Free 2027 Shift Calendar | Shift Lion",
    "en/contact.html": "Contact Shift Lion | Help and Feedback",
}

SEO_DESCRIPTIONS = {
    "index.html": "Shift Lion hilft Schichtarbeitern, Schichtrhythmen zu planen, Dienstpläne zu vergleichen und gemeinsame freie Tage zu finden.",
    "arbeitszeitrechner.html": "Arbeitszeit kostenlos berechnen: Bruttozeit, Pausen, Nettoarbeitszeit und Überstunden für mehrere Schichten – auch über Mitternacht.",
    "arbeitstage-rechner.html": "Berechne Arbeitstage und freie Tage für 5-Tage-Woche, 6-Tage-Woche oder deinen individuellen Schichtrhythmus.",
    "feiertagszuschlag-rechner.html": "Feiertagszuschlag für Tag- und Nachtschichten berechnen – mit Pausen, Schichtzulage und klarer Aufschlüsselung.",
    "nachtzuschlag-rechner.html": "Nachtstunden und Nachtzuschlag inklusive bezahlter oder unbezahlter Pausen kostenlos berechnen.",
    "ueberstunden-rechner.html": "Überstunden kostenlos berechnen und Auszahlung mit Freizeitausgleich vergleichen – inklusive eigener Zuschläge.",
    "stundenlohn-rechner.html": "Monats- oder Jahresgehalt kostenlos in einen vergleichbaren Stundenlohn umrechnen.",
    "schichten-vergleichen.html": "Vergleiche zwei Schichtrhythmen und finde gemeinsame freie Tage direkt im Monatskalender.",
    "schichtplaner-online.html": "Schichtplan kostenlos online erstellen: Rhythmus eingeben, Monats- und Jahresplan anzeigen, als PDF speichern oder direkt ausdrucken.",
    "schichtzulagen-rechner.html": "Schichtzulagen kostenlos online berechnen: Nacht-, Spät-, Sonntags- und Feiertagszuschlag mit eigenen Sätzen. Unverbindliches Brutto-Ergebnis.",
    "schichtplaner.html": "Schichtplaner-App für Android kostenlos installieren: persönliche Schichten offline und ohne Pflichtkonto planen, Rhythmen vergleichen und Lohnübersicht nutzen.",
    "dienstplan-app.html": "Übertrage den fertigen Dienstplan deines Arbeitgebers in deinen persönlichen Kalender und ergänze Urlaub, Termine und freie Tage.",
    "en/index.html": "Shift Lion helps shift workers plan rotations, compare schedules and find shared days off with family and friends.",
    "en/working-time-calculator.html": "Calculate working time with breaks: enter start, end and break minutes to see gross time, net hours and overtime, including overnight shifts.",
    "en/workdays-calculator.html": "Calculate workdays and days off for a 5-day week, 6-day week or your individual shift rotation.",
    "en/holiday-allowance-calculator.html": "Estimate gross pay and public holiday premiums for day or overnight shifts using paid hours, breaks, hourly wage and your own rate.",
    "en/night-allowance-calculator.html": "Calculate night hours and night allowance including paid or unpaid breaks.",
    "en/overtime-calculator.html": "Calculate overtime pay and compare it with time off in lieu, including your own allowance rate.",
    "en/hourly-wage-calculator.html": "Convert monthly or annual gross salary to hourly pay using weekly hours and working weeks, with bonuses included separately.",
    "en/compare-shifts.html": "Compare two shift rotations and find shared days off directly in the monthly calendar.",
    "en/schichtplaner-online.html": "Create your shift calendar online with a free shift planner. Enter your rotation, view monthly and yearly schedules, then save them as a PDF.",
    "en/schichtzulagen-rechner.html": "Estimate gross shift pay with night, late, Sunday and public holiday allowances using your own hours and premium rates.",
    "en/schichtplaner.html": "Install the Shift Lion Android shift planner for free: plan personal rotations offline without a mandatory account, compare schedules and review estimated pay.",
    "en/dienstplan-app.html": "Transfer the duty roster created by your employer into a personal calendar and add leave, appointments and days off.",
    "en/shift-calendar-2027.html": "Create your free 2027 shift calendar with a repeating rotation, calendar weeks and German public holidays by federal state.",
    "en/contact.html": "Contact Shift Lion with questions, corrections or feedback about the Android app, browser tools and guides.",
    "en/schichtarbeit-alltag.html": "Practical ways to organise appointments, recovery and family life around changing early, late and night shifts.",
    "en/schichtarbeit-beziehung.html": "Protect shared time and communication when partners work different early, late, night or rotating shift schedules.",
    "en/schichtarbeit-ernaehrung.html": "Plan practical meals, caffeine and recovery around early, late and night shifts without making sleep more difficult.",
    "en/schichtarbeit-familie.html": "Coordinate childcare, appointments and shared days off when family life has to work around changing shift schedules.",
    "en/schichtarbeit-fitness.html": "Plan training and recovery around early, late and night shifts with routines that adapt to your real schedule.",
    "en/schichtarbeit-schlaf.html": "Build better sleep routines around early, late and night shifts, including light, caffeine and daytime recovery.",
    "en/schichtarbeit-stress.html": "Recognise shift-work stress early and use clearer schedules, recovery blocks and communication to regain control.",
}

LANGUAGE_PAIRS = {
    "arbeitszeitrechner.html": "en/working-time-calculator.html",
    "arbeitstage-rechner.html": "en/workdays-calculator.html",
    "feiertagszuschlag-rechner.html": "en/holiday-allowance-calculator.html",
    "nachtzuschlag-rechner.html": "en/night-allowance-calculator.html",
    "ueberstunden-rechner.html": "en/overtime-calculator.html",
    "stundenlohn-rechner.html": "en/hourly-wage-calculator.html",
    "schichten-vergleichen.html": "en/compare-shifts.html",
    "schichtplaner-online.html": "en/schichtplaner-online.html",
    "schichtzulagen-rechner.html": "en/schichtzulagen-rechner.html",
    "schichtkalender-2027.html": "en/shift-calendar-2027.html",
    "monats-schichtlohn-rechner.html": "en/monthly-shift-pay-calculator.html",
    "pausenrechner.html": "en/break-calculator.html",
    "sonntagszuschlag-rechner.html": "en/sunday-allowance-calculator.html",
    "ruhezeit-rechner.html": "en/rest-period-calculator.html",
    "urlaubsanspruch-rechner.html": "en/leave-entitlement-calculator.html",
    "ratgeber/index.html": "en/guides/index.html",
    "methodik.html": "en/methodology.html", "kontakt.html": "en/contact.html",
    "datenschutz.html": "en/privacy.html", "impressum.html": "en/legal-notice.html",
    "schichtplaner.html": "en/schichtplaner.html", "dienstplan-app.html": "en/dienstplan-app.html",
    "fuer-schichtarbeiter.html": "en/for-shift-workers.html",
    "nachtzuschlag-berechnen.html": "en/calculate-night-shift-allowance.html",
    "feiertagszuschlag-nachtschicht.html": "en/holiday-allowance-night-shift.html",
    "arbeitszeit-mit-pause-berechnen.html": "en/calculate-working-time-with-break.html",
    "ueberstunden-auszahlen-oder-freizeit.html": "en/overtime-pay-or-time-off.html",
    "gemeinsame-freie-tage-schichtplan.html": "en/find-shared-days-off-shift-plan.html",
    "arbeitstage-schichtrhythmus-berechnen.html": "en/calculate-workdays-shift-rotation.html",
    "stundenlohn-aus-gehalt-berechnen.html": "en/calculate-hourly-wage-from-salary.html",
    "schichtzulagen-berechnen.html": "en/calculate-shift-allowances.html",
    "schichtplan-online-erstellen.html": "en/create-shift-plan-online.html",
}

APP_PAGE_NAMES = {
    "index.html", "schichtplaner.html", "dienstplan-app.html",
    "en/index.html", "en/schichtplaner.html", "en/dienstplan-app.html",
}

GUIDE_PAGE_NAMES = {
    "fruehschicht-tipps.html", "spaetschicht-tipps.html", "nachtschicht-tipps.html",
    "schichtarbeit-schlaf.html", "schichtarbeit-fitness.html",
    "schichtarbeit-ernaehrung.html", "schichtarbeit-alltag.html",
    "schichtarbeit-familie.html", "schichtarbeit-beziehung.html",
    "schichtarbeit-stress.html",
}

GUIDE_PUBLISHED = "2026-09-24"
GUIDE_REVIEWED = "2026-09-24"


def guide_trust_signals(en=False, calculation_guide=False):
    published = "September 24, 2026" if en else "24. September 2026"
    reviewed = "September 24, 2026" if en else "24. September 2026"
    if en:
        links = '<a href="https://www.gesetze-im-internet.de/arbzg/" target="_blank" rel="noopener">German Working Time Act</a>'
        if calculation_guide:
            links += '<a href="https://www.gesetze-im-internet.de/estg/__3b.html" target="_blank" rel="noopener">Income Tax Act § 3b</a>'
        links += '<a href="https://www.baua.de/DE/Themen/Arbeitsgestaltung/Arbeitszeit/Nacht-und-Schichtarbeit" target="_blank" rel="noopener">BAuA: Night and shift work</a>'
        return f'''<section class="guide-trust" aria-label="Article information"><div class="guide-trust-meta"><div><span>Author and publisher</span><strong>Shift Lion editorial team</strong></div><div><span>Published</span><strong><time datetime="{GUIDE_PUBLISHED}">{published}</time></strong></div><div><span>Last reviewed</span><strong><time datetime="{GUIDE_REVIEWED}">{reviewed}</time></strong></div></div><div class="guide-trust-sources"><strong>Official sources</strong>{links}</div><p>This article provides general, non-binding guidance. It does not replace medical, legal, tax or professional advice and cannot assess individual agreements.</p></section>'''
    links = '<a href="https://www.gesetze-im-internet.de/arbzg/" target="_blank" rel="noopener">Arbeitszeitgesetz (ArbZG)</a>'
    if calculation_guide:
        links += '<a href="https://www.gesetze-im-internet.de/estg/__3b.html" target="_blank" rel="noopener">Einkommensteuergesetz § 3b</a>'
    links += '<a href="https://www.baua.de/DE/Themen/Arbeitsgestaltung/Arbeitszeit/Nacht-und-Schichtarbeit" target="_blank" rel="noopener">BAuA: Nacht- und Schichtarbeit</a>'
    return f'''<section class="guide-trust" aria-label="Angaben zum Ratgeber"><div class="guide-trust-meta"><div><span>Autor und Herausgeber</span><strong>Shift Lion Redaktion</strong></div><div><span>Veröffentlicht</span><strong><time datetime="{GUIDE_PUBLISHED}">{published}</time></strong></div><div><span>Zuletzt geprüft</span><strong><time datetime="{GUIDE_REVIEWED}">{reviewed}</time></strong></div></div><div class="guide-trust-sources"><strong>Amtliche Quellen</strong>{links}</div><p>Dieser Ratgeber bietet eine allgemeine, unverbindliche Orientierung. Er ersetzt keine medizinische, rechtliche, steuerliche oder fachliche Beratung und kann individuelle Vereinbarungen nicht prüfen.</p></section>'''


def add_legacy_guide_trust(text, rel):
    if rel.name not in GUIDE_PAGE_NAMES or 'class="guide-trust"' in text:
        return text
    hero_start = text.find('<section class="hero')
    hero_end = text.find('</section>', hero_start)
    if hero_start == -1 or hero_end == -1:
        return text
    hero_end += len('</section>')
    trust = guide_trust_signals(en=bool(rel.parts and rel.parts[0] == "en"))
    text = text[:hero_end] + trust + text[hero_end:]
    return re.sub(r"</head>", '<link rel="stylesheet" href="/guide-trust.css?v=1"></head>', text, count=1, flags=re.I)

TOOL_GUIDES = {
    "arbeitszeitrechner.html": {
        "what": "Der Rechner ermittelt aus Beginn, Ende und Pause die Brutto- und Nettoarbeitszeit mehrerer Schichten. Die Nettozeit wird anschließend mit deiner täglichen Sollzeit verglichen.",
        "example": "06:00 bis 14:00 Uhr sind 8 Stunden brutto. Bei 30 Minuten unbezahlter Pause bleiben 7 Stunden 30 Minuten Nettoarbeitszeit.",
        "formula": "Schichtende − Schichtbeginn − unbezahlte Pause = Nettoarbeitszeit. Nettoarbeitszeit − Sollzeit = Überstunden oder Minusstunden.",
        "limits": "Der Rechner prüft keine tariflichen Arbeitszeitkonten, Rundungsregeln, Bereitschaftszeiten oder gesetzlichen Sonderfälle.",
        "faqs": [("Funktionieren Schichten über Mitternacht?", "Ja. Liegt das Ende vor dem Beginn, behandelt der Rechner das Ende automatisch als Uhrzeit am Folgetag."), ("Wie werden bezahlte Pausen behandelt?", "Mit der Option für bezahlte Pausen bleibt die Pausenzeit in der Nettoarbeitszeit enthalten."), ("Ist das Ergebnis ein offizieller Arbeitszeitnachweis?", "Nein. Es ist eine persönliche Rechenhilfe und ersetzt keinen betrieblichen Arbeitszeitnachweis.")],
        "related": [("Nachtzuschlag berechnen", "/nachtzuschlag-rechner.html"), ("Überstunden vergleichen", "/ueberstunden-rechner.html")],
    },
    "nachtzuschlag-rechner.html": {
        "what": "Der Rechner bestimmt die bezahlten Nachtstunden innerhalb deines gewählten Nachtzeitfensters und berechnet daraus Grundlohn und Nachtzuschlag.",
        "example": "Bei 22:00 bis 06:00 Uhr, 30 Minuten unbezahlter Pause, 20 € Stundenlohn und 25 % Zuschlag entstehen 7:30 bezahlte Nachtstunden, 150 € Grundlohn und 37,50 € Nachtzuschlag.",
        "formula": "Bezahlte Nachtstunden × Stundenlohn × Zuschlagssatz = Nachtzuschlag. Bei einer unbezahlten Pause entfallen Grundlohn und Zuschläge für die Pausenzeit.",
        "limits": "Tarifvertrag, Arbeitsvertrag, steuerliche Behandlung und abweichende betriebliche Nachtzeitfenster werden nur über deine Eingaben, nicht automatisch geprüft.",
        "faqs": [("Kann ich das Nachtzeitfenster ändern?", "Ja. Beginn und Ende der zuschlagsfähigen Nachtzeit lassen sich frei einstellen."), ("Wird eine unbezahlte Pause vom Nachtzuschlag abgezogen?", "Ja. Eine unbezahlte Pause reduziert sowohl die bezahlten Stunden als auch die zuschlagsfähigen Nachtstunden."), ("Kann zusätzlich Sonntagszuschlag berechnet werden?", "Ja. Du kannst Sonntagsarbeit aktivieren und einen eigenen Zuschlagssatz angeben.")],
        "related": [("Feiertagszuschlag berechnen", "/feiertagszuschlag-rechner.html"), ("Arbeitszeit berechnen", "/arbeitszeitrechner.html")],
    },
    "feiertagszuschlag-rechner.html": {
        "what": "Der Rechner teilt eine Schicht in normale, Feiertags- und optional Sonntagsstunden auf. Er zeigt Grundlohn, einzelne Zuschläge und die geschätzte Bruttosumme.",
        "example": "7:30 bezahlte Feiertagsstunden bei 20 € Stundenlohn und 100 % Feiertagszuschlag ergeben 150 € Grundlohn plus 150 € Feiertagszuschlag.",
        "formula": "Feiertagsstunden × Stundenlohn × Feiertagssatz = Feiertagszuschlag. Überschneiden sich Sonntag und Feiertag, gilt die von dir gewählte Kombinationsregel.",
        "limits": "Landesweite Feiertage werden automatisch erkannt. Kommunale Sonderfälle in Bayern und Sachsen müssen am Arbeitsort geprüft und bei Bedarf zusätzlich aktiviert werden. Tarifliche Regeln, Ersatzruhetage und Steuern können abweichen.",
        "faqs": [("Wie werden Schichten über Mitternacht aufgeteilt?", "Der Rechner prüft beide Kalendertage und zählt nur die tatsächlich auf einen gesetzlichen Feiertag fallenden, bezahlten Minuten."), ("Was passiert bei einer unbezahlten Pause?", "Mit angegebener Pausenzeit wird die Pause minutengenau von Grundlohn und den zu diesem Zeitpunkt geltenden Zuschlägen abgezogen."), ("Können Sonntag und Feiertag gleichzeitig berücksichtigt werden?", "Ja. Dafür kannst du den höheren Satz, beide Sätze oder einen eigenen kombinierten Satz wählen.")],
        "related": [("Nachtzuschlag berechnen", "/nachtzuschlag-rechner.html"), ("Schichtzulagen berechnen", "/schichtzulagen-rechner.html")],
    },
    "ueberstunden-rechner.html": {
        "what": "Der Rechner vergleicht den Bruttowert deiner Überstunden mit dem möglichen Freizeitausgleich und berücksichtigt einen frei wählbaren Überstundenzuschlag.",
        "example": "20 Überstunden bei 20 € Stundenlohn und 25 % Zuschlag entsprechen 400 € Grundwert plus 100 € Zuschlag, also 500 € brutto.",
        "formula": "Überstunden × Stundenlohn = Grundwert. Grundwert × Zuschlagssatz = Zuschlag. Für Freizeit gilt: Überstunden × Freizeitfaktor.",
        "limits": "Steuern, Sozialabgaben, tarifliche Auszahlungsregeln, Fristen und persönliche Arbeitszeitkonten werden nicht automatisch berücksichtigt.",
        "faqs": [("Was bedeutet der Freizeitfaktor?", "Ein Faktor von 1 entspricht einer freien Stunde je Überstunde; 1,25 macht daraus 1 Stunde und 15 Minuten."), ("Ist die Auszahlung netto oder brutto?", "Der Rechner zeigt einen Bruttowert vor Steuern und Abgaben."), ("Kann ich auch Überstunden ohne Zuschlag berechnen?", "Ja. Setze den Zuschlagssatz einfach auf 0 Prozent.")],
        "related": [("Stundenlohn berechnen", "/stundenlohn-rechner.html"), ("Arbeitszeit berechnen", "/arbeitszeitrechner.html")],
    },
    "stundenlohn-rechner.html": {
        "what": "Der Rechner wandelt Monats- oder Jahresgehalt anhand deiner Wochenarbeitszeit in einen vergleichbaren Brutto-Stundenlohn um.",
        "example": "Bei 3.200 € Monatsgehalt und 40 Wochenstunden rechnet das Tool mit der durchschnittlichen Monatsarbeitszeit und ermittelt daraus den Stundenlohn.",
        "formula": "Wochenstunden × 52 ÷ 12 = durchschnittliche Monatsstunden. Monatsgehalt ÷ Monatsstunden = Brutto-Stundenlohn.",
        "limits": "Sonderzahlungen, unbezahlte Fehlzeiten, Zuschläge, Überstunden, Steuern und Sozialabgaben sind nur enthalten, wenn sie bereits im eingegebenen Bruttogehalt stecken.",
        "faqs": [("Warum wird mit 52 Wochen gerechnet?", "So wird die durchschnittliche Arbeitszeit eines Jahres gleichmäßig auf zwölf Monate verteilt."), ("Kann ich ein Jahresgehalt eingeben?", "Ja. Wähle Jahresgehalt; der Rechner rechnet es für den Vergleich auf einen Monatswert um."), ("Ist das mein Netto-Stundenlohn?", "Nein. Das Ergebnis ist ein rechnerischer Brutto-Stundenlohn.")],
        "related": [("Überstunden vergleichen", "/ueberstunden-rechner.html"), ("Schichtzulagen berechnen", "/schichtzulagen-rechner.html")],
    },
    "arbeitstage-rechner.html": {
        "what": "Der Rechner zählt geplante und effektive Arbeitstage für eine feste Woche oder einen wiederkehrenden Schichtrhythmus. Optional bezieht er Urlaub und gesetzliche Feiertage ein.",
        "example": "Bei einer klassischen 5-Tage-Woche werden Montag bis Freitag gezählt. Aktivierte arbeitsfreie Feiertage und Urlaubstage reduzieren anschließend die effektiven Arbeitstage.",
        "formula": "Geplante Arbeitstage − arbeitsfreie Feiertage − Urlaubstage = effektive Arbeitstage. Überschneidungen werden nicht doppelt abgezogen.",
        "limits": "Kommunale Feiertage, individuelle Dienstplanänderungen, Krankheit und betriebliche Sonderregelungen können von der Berechnung abweichen.",
        "faqs": [("Kann ich einen eigenen Schichtrhythmus eingeben?", "Ja. Du kannst eine beliebige Folge aus Früh-, Spät-, Nacht- und freien Tagen anlegen."), ("Werden Feiertage immer abgezogen?", "Nein. Nur wenn du Feiertage aktivierst und sie in deinem Modell als arbeitsfrei auswählst."), ("Wie wird Urlaub gezählt?", "Urlaub reduziert nur Tage, die laut gewähltem Modell geplante Arbeitstage sind.")],
        "related": [("Schichtplan online erstellen", "/schichtplaner-online.html"), ("Gemeinsame freie Tage finden", "/schichten-vergleichen.html")],
    },
    "schichten-vergleichen.html": {
        "what": "Das Tool legt zwei wiederkehrende Schichtrhythmen über denselben Kalender und zeigt die Tage, an denen beide Personen gleichzeitig frei haben.",
        "example": "Beginnen zwei Acht-Tage-Rhythmen an unterschiedlichen Daten, verschiebt das Tool beide Folgen korrekt und markiert nur echte gemeinsame freie Tage.",
        "formula": "Für jeden Kalendertag wird die Position im jeweiligen Rhythmus berechnet. Ein Treffer entsteht nur, wenn bei beiden Personen an diesem Tag „Frei“ hinterlegt ist.",
        "limits": "Spontane Dienstplanänderungen, Urlaub, Krankheit und Termine werden im Web-Vergleich nicht automatisch berücksichtigt.",
        "faqs": [("Müssen beide Rhythmen gleich lang sein?", "Nein. Beide Personen können unterschiedlich lange Schichtfolgen verwenden."), ("Warum ist das Startdatum wichtig?", "Es legt fest, an welchem Kalendertag Tag 1 des jeweiligen Rhythmus beginnt."), ("Kann ich mehr als zwei Personen vergleichen?", "Der Web-Rechner vergleicht zwei Personen. Weitere Gruppen lassen sich in der Shift-Lion-App verwalten.")],
        "related": [("Arbeitstage berechnen", "/arbeitstage-rechner.html"), ("Schichtplan online erstellen", "/schichtplaner-online.html")],
    },
}

EN_TOOL_GUIDES = {
    "working-time-calculator.html": ("The calculator uses shift start, end and break times to show gross time, net working time and the difference from your target hours.", "A 06:00–14:00 shift is 8 hours gross. After a 30-minute unpaid break, 7 hours 30 minutes remain.", "Shift end − shift start − unpaid break = net working time. Net time − target time = overtime balance.", "It does not verify collective agreements, rounding rules, on-call time or every legal exception.", [("Does it support overnight shifts?", "Yes. An end time before the start is treated as the following day."), ("How are paid breaks handled?", "When paid breaks are enabled, the break remains part of net working time."), ("Is this an official time record?", "No. It is a personal calculation aid, not an employer time record.")], [("Calculate night allowance", "/en/night-allowance-calculator.html"), ("Compare overtime", "/en/overtime-calculator.html")]),
    "night-allowance-calculator.html": ("The calculator finds paid hours inside your chosen night period and estimates base pay and night allowance.", "For 22:00–06:00, a 30-minute unpaid break, €20 hourly pay and 25%, the result is 7:30 paid night hours, €150 base pay and €37.50 allowance.", "Paid night hours × hourly wage × allowance rate = night allowance. An unpaid break removes base pay and all allowances for that time.", "Contractual night periods, tax treatment and collective-agreement rules are not checked automatically.", [("Can I change the night period?", "Yes. The eligible start and end times are adjustable."), ("Does an unpaid break reduce night allowance?", "Yes. It reduces paid time and eligible night hours."), ("Can Sunday allowance be included?", "Yes. Enable Sunday work and enter your own percentage.")], [("Calculate a public holiday premium", "/en/holiday-allowance-calculator.html"), ("Calculate working time", "/en/working-time-calculator.html")]),
    "holiday-allowance-calculator.html": ("The calculator separates regular, public-holiday and optional Sunday hours and estimates base pay, premiums and gross total.", "7:30 paid public-holiday hours at €20 and a 100% premium produce €150 base pay plus a €150 public holiday premium.", "Public-holiday hours × hourly wage × premium rate = public holiday premium. For Sunday overlaps, your selected combination rule is used.", "The tool does not determine whether a date legally qualifies as a public holiday or verify regional, contractual and tax rules.", [("How are overnight shifts divided?", "Choose whether the shift starts on, leads into or falls fully within the public holiday."), ("What happens with an unpaid break?", "It is deducted from base pay and every enabled premium."), ("Can Sunday and a public holiday overlap?", "Yes. Choose the higher rate, add both rates or use a custom combined rate.")], [("Calculate a night premium", "/en/night-allowance-calculator.html"), ("Calculate shift premiums", "/en/schichtzulagen-rechner.html")]),
    "overtime-calculator.html": ("The calculator compares the gross value of overtime with time off and includes an adjustable overtime premium.", "20 overtime hours at €20 and a 25% premium equal €400 base value plus €100 premium, or €500 gross.", "Overtime × hourly wage = base value. Base value × premium rate = premium. Time off = overtime × time-off factor.", "Taxes, social contributions, contractual deadlines and individual time-account rules are not included.", [("What is the time-off factor?", "A factor of 1 gives one free hour per overtime hour; 1.25 gives 1 hour 15 minutes."), ("Is the payout net or gross?", "The calculator shows a gross amount before deductions."), ("Can I calculate without a premium?", "Yes. Set the premium to 0%." )], [("Calculate hourly wage", "/en/hourly-wage-calculator.html"), ("Calculate working time", "/en/working-time-calculator.html")]),
    "hourly-wage-calculator.html": ("The calculator converts monthly or annual gross salary into a comparable hourly wage using weekly working hours.", "For a €3,200 monthly salary and 40 weekly hours, the tool first determines average monthly hours and then the hourly wage.", "Weekly hours × 52 ÷ 12 = average monthly hours. Monthly salary ÷ monthly hours = gross hourly wage.", "Bonuses, unpaid absences, allowances, overtime, taxes and contributions are not added separately.", [("Why use 52 weeks?", "It spreads the average annual working time evenly across twelve months."), ("Can I enter annual salary?", "Yes. The calculator converts it to a monthly comparison value."), ("Is this my net hourly wage?", "No. It is a calculated gross hourly wage.")], [("Compare overtime", "/en/overtime-calculator.html"), ("Calculate shift allowances", "/en/schichtzulagen-rechner.html")]),
    "workdays-calculator.html": ("The calculator counts planned and effective workdays for fixed weeks or repeating shift rotations, optionally including leave and public holidays.", "For a five-day week, Monday to Friday are counted first. Selected days off for holidays and leave then reduce effective workdays.", "Planned workdays − holidays off − leave days = effective workdays. Overlaps are not deducted twice.", "Local holidays, sickness, roster changes and company-specific rules may differ.", [("Can I enter my own rotation?", "Yes. Build any repeating sequence of early, late, night and off days."), ("Are holidays always deducted?", "No. Only when enabled and selected as days off."), ("How is leave counted?", "Leave reduces only days that were planned workdays in the selected model.")], [("Create an online shift plan", "/en/schichtplaner-online.html"), ("Find shared days off", "/en/compare-shifts.html")]),
    "compare-shifts.html": ("The tool overlays two repeating shift rotations and identifies dates when both people are off.", "Two eight-day rotations can begin on different dates; the tool aligns both sequences and marks only genuine shared days off.", "For each date, the tool calculates the position in each rotation. A match occurs only when both positions are set to “Off”.", "Last-minute roster changes, leave, sickness and appointments are not included automatically.", [("Must both rotations have the same length?", "No. Each person can use a different rotation length."), ("Why does the start date matter?", "It defines the calendar date on which day 1 of each rotation begins."), ("Can I compare more than two people?", "The web tool compares two people; the Shift Lion app supports additional groups.")], [("Calculate workdays", "/en/workdays-calculator.html"), ("Create an online shift plan", "/en/schichtplaner-online.html")]),
}

for english_name, values in EN_TOOL_GUIDES.items():
    TOOL_GUIDES[f"en/{english_name}"] = dict(zip(("what", "example", "formula", "limits", "faqs", "related"), values))

TOOL_GUIDES.update({
    "monats-schichtlohn-rechner.html": {
        "what": "Der Rechner fasst Früh-, Spät-, Nacht-, Sonn- und Feiertagsstunden zusammen und schätzt daraus Grundlohn, einzelne Zuschläge und die Bruttosumme des Monats.",
        "example": "Bei 160 Stunden zu 20 € entstehen 3.200 € Grundlohn. 40 Nachtstunden mit 25 % Zuschlag erhöhen die Schätzung um 200 €; weitere Zuschläge werden getrennt addiert.",
        "formula": "Alle Stunden × Stundenlohn = Grundlohn. Für jede Zuschlagsart gilt: zuschlagsfähige Stunden × Stundenlohn × Prozentsatz. Grundlohn plus alle Zuschläge ergibt die geschätzte Bruttosumme.",
        "limits": "Die Aufteilung nach § 3b EStG und § 1 SvEV ist eine Schätzung. Sie ersetzt keine Lohnabrechnung und prüft weder den tatsächlichen Auszahlungsgrund noch Tarifvertrag, Arbeitsvertrag oder sämtliche Sonderfälle.",
        "faqs": [("Kann ich eigene Zuschlagssätze eingeben?", "Ja. Die Prozentsätze für Spät-, Nacht-, Sonn- und Feiertagsarbeit sind frei anpassbar."), ("Ist das Ergebnis mein Nettolohn?", "Nein. Angezeigt wird eine Brutto-Schätzung mit einer zusätzlichen Einordnung der Zuschläge als voraussichtlich steuer- oder beitragsfrei beziehungsweise pflichtig."), ("Dürfen Stunden mehreren Zuschlagsarten zugeordnet werden?", "Nachtzuschläge können neben Sonn- oder Feiertagszuschlägen berücksichtigt werden. Bei einer Überschneidung von Sonntag und Feiertag wird der steuerliche Höchstsatz nicht doppelt angesetzt."), ("Was gehört nicht in die Stundenfelder?", "Unbezahlte Pausen sollten nicht als vergütete Arbeitszeit eingetragen werden.")],
        "related": [("Alle Schichtzulagen berechnen", "/schichtzulagen-rechner.html"), ("Nachtzuschlag einzeln prüfen", "/nachtzuschlag-rechner.html"), ("Sonntagszuschlag berechnen", "/sonntagszuschlag-rechner.html")],
    },
    "pausenrechner.html": {
        "what": "Der Rechner ordnet deine Arbeitszeit den allgemeinen Pausenstufen des deutschen Arbeitszeitgesetzes zu und zeigt zusätzlich die Anwesenheitszeit einschließlich Mindestpause.",
        "example": "Bei 8 Stunden Arbeitszeit beträgt die allgemeine Mindestpause 30 Minuten. Damit ergibt sich eine Anwesenheitszeit von 8 Stunden und 30 Minuten.",
        "formula": "Bis einschließlich 6 Stunden: keine gesetzliche Mindestpause. Über 6 bis einschließlich 9 Stunden: 30 Minuten. Über 9 Stunden: 45 Minuten.",
        "limits": "Für Jugendliche, bestimmte Branchen, Tarifverträge oder betriebliche Regelungen können andere Vorgaben gelten. Der Rechner ersetzt keine Prüfung deines konkreten Arbeitsverhältnisses.",
        "faqs": [("Zählt die Pause zur Arbeitszeit?", "Eine unbezahlte Ruhepause zählt üblicherweise nicht zur Arbeitszeit und verlängert deshalb die Anwesenheit."), ("Darf die Pause aufgeteilt werden?", "Nach dem allgemeinen Arbeitszeitgesetz können Ruhepausen in Abschnitte von jeweils mindestens 15 Minuten aufgeteilt werden."), ("Brauche ich bei genau sechs Stunden eine Pause?", "Nach der allgemeinen Stufenregel entsteht die Mindestpause erst bei mehr als sechs Stunden Arbeitszeit."), ("Gilt der Rechner für Minderjährige?", "Nein. Für Jugendliche gelten besondere Regeln des Jugendarbeitsschutzgesetzes.")],
        "related": [("Arbeitszeit mit Pause berechnen", "/arbeitszeitrechner.html"), ("Ruhezeit zwischen Schichten prüfen", "/ruhezeit-rechner.html"), ("Ratgeber zu Arbeitszeit und Pausen", "/arbeitszeit-mit-pause-berechnen.html")],
    },
    "sonntagszuschlag-rechner.html": {
        "what": "Der Rechner ermittelt aus Datum, Beginn, Ende und Pause automatisch die bezahlten Sonntagsstunden. Grundlohn, Sonntagszuschlag, optionaler Nachtzuschlag und Bruttosumme werden getrennt ausgewiesen.",
        "example": "Eine Sonntagsschicht von 08:00 bis 16:00 Uhr mit 30 Minuten unbezahlter Pause enthält 7:30 bezahlte Sonntagsstunden. Bei 20 € Stundenlohn und 50 % Zuschlag ergeben sich 150 € Grundlohn plus 75 € Sonntagszuschlag.",
        "formula": "Bezahlte Schichtstunden × Stundenlohn = Grundlohn. Tatsächliche Sonntagsstunden × Stundenlohn × Satz = Sonntagszuschlag. Eine Pause wird anhand ihres Beginns dem richtigen Zeitraum zugeordnet.",
        "limits": "Ein Sonntagszuschlag ist nicht automatisch in jeder Höhe gesetzlich garantiert. Anspruch, Satz, Ersatzruhetag und steuerliche Behandlung richten sich nach den geltenden Vereinbarungen und Vorschriften.",
        "faqs": [("Kann ich meinen eigenen Prozentsatz verwenden?", "Ja. Trage den Satz aus Arbeitsvertrag, Tarifvertrag oder Betriebsvereinbarung ein."), ("Ist der Zuschlag automatisch steuerfrei?", "Nein. Der Rechner nimmt keine steuerliche Prüfung vor und zeigt lediglich Bruttowerte."), ("Wie wird eine unbezahlte Pause berücksichtigt?", "Gib Beginn und Dauer der Pause an. Der Rechner zieht sie dann von den tatsächlich betroffenen Sonntags- oder Nachtstunden ab."), ("Kann zusätzlich ein Nachtzuschlag gelten?", "Ja, der Rechner kann Nachtstunden in einem frei wählbaren Zeitfenster ausweisen. Ob Zuschläge kombiniert werden dürfen, hängt von den geltenden Vereinbarungen ab.")],
        "related": [("Alle Schichtzulagen berechnen", "/schichtzulagen-rechner.html"), ("Nachtzuschlag berechnen", "/nachtzuschlag-rechner.html"), ("Monatlichen Schichtlohn schätzen", "/monats-schichtlohn-rechner.html")],
    },
    "ruhezeit-rechner.html": {
        "what": "Der Rechner misst den Abstand zwischen dem Ende einer Schicht und dem Beginn der nächsten und vergleicht ihn mit der allgemeinen Ruhezeit von elf Stunden.",
        "example": "Endet eine Schicht um 22:00 Uhr und beginnt die nächste um 09:00 Uhr, liegen genau 11 Stunden Ruhezeit dazwischen.",
        "formula": "Beginn der nächsten Schicht minus Ende der vorherigen Schicht = Ruhezeit. Das Ergebnis wird mit dem allgemeinen Richtwert von elf Stunden verglichen.",
        "limits": "Das Arbeitszeitgesetz kennt branchenspezifische Ausnahmen und Ausgleichsregelungen. Bereitschaftsdienst, Tarifverträge und individuelle Sonderfälle werden nicht automatisch bewertet.",
        "faqs": [("Was passiert bei weniger als elf Stunden?", "Der Rechner weist die Differenz aus. Ob eine zulässige Ausnahme vorliegt, musst du anhand der geltenden Regelung prüfen."), ("Funktioniert die Berechnung über Mitternacht?", "Ja. Da vollständige Datums- und Uhrzeitangaben verwendet werden, werden unterschiedliche Kalendertage berücksichtigt."), ("Zählt der Arbeitsweg zur Ruhezeit?", "Der Rechner bewertet nur den eingegebenen zeitlichen Abstand und trifft keine rechtliche Einordnung des Arbeitswegs."), ("Ist elf Stunden immer zwingend?", "Elf Stunden sind die allgemeine Regel; für bestimmte Bereiche bestehen gesetzliche oder tarifliche Abweichungsmöglichkeiten.")],
        "related": [("Arbeitszeit berechnen", "/arbeitszeitrechner.html"), ("Pausenregel prüfen", "/pausenrechner.html"), ("Schichtplan online erstellen", "/schichtplaner-online.html")],
    },
    "urlaubsanspruch-rechner.html": {
        "what": "Der Rechner überträgt einen Jahresurlaubsanspruch aus einem Referenzmodell auf deine tatsächlichen Arbeitstage pro Woche und berücksichtigt auf Wunsch anteilige Beschäftigungsmonate.",
        "example": "30 Urlaubstage bei einer 5-Tage-Woche entsprechen bei 3 Arbeitstagen pro Woche rechnerisch 18 Urlaubstagen für ein volles Jahr.",
        "formula": "Jahresurlaub im Referenzmodell ÷ Referenztage pro Woche × tatsächliche Arbeitstage pro Woche. Für Teiljahre wird das Ergebnis zusätzlich mit den Beschäftigungsmonaten gewichtet.",
        "limits": "Arbeits- und Tarifverträge, Eintritts- und Austrittsdatum, Wartezeit, Rundungsregeln und bereits genommener Urlaub können das tatsächliche Ergebnis verändern.",
        "faqs": [("Warum wird nach Arbeitstagen pro Woche umgerechnet?", "Urlaub soll unabhängig vom Arbeitszeitmodell eine vergleichbare Zahl freier Wochen ermöglichen."), ("Wie gebe ich wechselnde Schichten ein?", "Nutze den durchschnittlichen Wert deiner regelmäßigen Arbeitstage pro Woche."), ("Wird ein Teilurlaub automatisch rechtssicher berechnet?", "Nein. Die Monatsangabe ist eine Rechenhilfe und ersetzt keine Prüfung des konkreten Anspruchs."), ("Sind Feiertage Urlaubstage?", "Der Rechner bewertet Feiertage nicht automatisch; maßgeblich sind Dienstplan und geltende Regelungen.")],
        "related": [("Arbeitstage berechnen", "/arbeitstage-rechner.html"), ("Schichtplan online erstellen", "/schichtplaner-online.html"), ("Methodik der Rechner", "/methodik.html")],
    },
    "en/monthly-shift-pay-calculator.html": {
        "what": "The calculator combines early, late, night, Sunday and public-holiday hours to estimate monthly base pay, separate premiums and gross total.",
        "example": "At €20 per hour, 160 hours produce €3,200 base pay. Forty night hours with a 25% premium add €200 before any other premiums.",
        "formula": "Total hours × hourly wage = base pay. For each premium: eligible hours × hourly wage × entered percentage. Base pay plus all premiums gives the estimated gross total.",
        "limits": "The split under German Income Tax Act § 3b and Social Insurance Remuneration Ordinance § 1 is an estimate, not payroll advice. It cannot verify the actual payment basis, contracts or every special case.",
        "faqs": [("Can I enter my own rates?", "Yes. Every premium percentage can be adjusted to match your applicable agreement."), ("Is the result take-home pay?", "No. It is a non-binding gross estimate before deductions."), ("Can hours belong to more than one premium category?", "The calculation permits it, but your contract or collective agreement determines whether premiums may be combined."), ("Should unpaid breaks be included?", "No. Enter only hours that count as paid working time.")],
        "related": [("Calculate all shift premiums", "/en/schichtzulagen-rechner.html"), ("Calculate a night premium", "/en/night-allowance-calculator.html"), ("Calculate a Sunday premium", "/en/sunday-allowance-calculator.html")],
    },
    "en/break-calculator.html": {
        "what": "The calculator maps entered working time to the general break thresholds under the German Working Time Act and shows total attendance including the minimum break.",
        "example": "For 8 hours of working time, the general minimum break is 30 minutes, resulting in 8 hours 30 minutes of attendance.",
        "formula": "Up to and including 6 hours: no statutory minimum break. More than 6 up to 9 hours: 30 minutes. More than 9 hours: 45 minutes.",
        "limits": "Special rules can apply to young workers, particular sectors, collective agreements and company policies. This tool does not assess an individual employment arrangement.",
        "faqs": [("Does a break count as working time?", "An unpaid rest break generally does not count as working time and therefore extends attendance."), ("Can the break be split?", "Under the general German rule, breaks may be split into periods of at least 15 minutes each."), ("Is a break required at exactly six hours?", "Under the general threshold, the statutory minimum begins only when working time exceeds six hours."), ("Does this apply to minors?", "No. Young workers are subject to separate German youth-employment rules.")],
        "related": [("Calculate working time and breaks", "/en/working-time-calculator.html"), ("Check rest time between shifts", "/en/rest-period-calculator.html"), ("Read the working-time guide", "/en/calculate-working-time-with-break.html")],
    },
    "en/sunday-allowance-calculator.html": {
        "what": "The calculator uses the shift date, start, end and unpaid break to find paid Sunday hours automatically. It separates base pay, Sunday premium, optional night premium and estimated gross total.",
        "example": "A Sunday shift from 08:00 to 16:00 with a 30-minute unpaid break contains 7 hours 30 minutes of paid Sunday work. At €20 and 50%, that is €150 base pay plus a €75 Sunday premium.",
        "formula": "Paid shift hours × hourly wage = base pay. Actual Sunday hours × hourly wage × rate = Sunday premium. The entered break is assigned to the interval in which it occurs.",
        "limits": "A Sunday premium is not automatically guaranteed at a particular rate. Entitlement, compensatory rest and tax treatment depend on the applicable rules.",
        "faqs": [("Can I use my own percentage?", "Yes. Enter the rate from your contract, collective agreement or company policy."), ("Is the premium automatically tax-free?", "No. The calculator does not assess tax treatment and displays gross values only."), ("How is an unpaid break handled?", "Enter its start and duration. The calculator subtracts it from the Sunday or night interval in which it occurs."), ("Can a night premium apply as well?", "The tool can show night hours for an editable night window. Whether premiums may be combined depends on the rules that apply to you.")],
        "related": [("Calculate all shift premiums", "/en/schichtzulagen-rechner.html"), ("Calculate a night premium", "/en/night-allowance-calculator.html"), ("Estimate monthly shift pay", "/en/monthly-shift-pay-calculator.html")],
    },
    "en/leave-entitlement-calculator.html": {
        "what": "The calculator converts annual leave from a reference workweek to your actual regular workdays per week and can estimate a proportion for full months employed.",
        "example": "Thirty days of leave in a five-day reference week correspond to 18 days when you regularly work three days per week for a full year.",
        "formula": "Reference annual leave ÷ reference workdays per week × actual workdays per week. For a partial year, the result is additionally weighted by full months employed.",
        "limits": "Contracts, collective agreements, statutory waiting periods, start and end dates, rounding and leave already taken can change the actual entitlement.",
        "faqs": [("Why is leave converted by workdays?", "The conversion aims to preserve a comparable number of weeks away from work across schedules."), ("How do I enter a rotating schedule?", "Use the average number of regular workdays per week across the rotation."), ("Is the partial-year result legally binding?", "No. The month field is a planning estimate and does not assess every statutory exception."), ("Are public holidays deducted as leave?", "The calculator does not make that determination; applicable local rules and the roster must be checked separately.")],
        "related": [("Calculate workdays", "/en/workdays-calculator.html"), ("Create an online shift plan", "/en/schichtplaner-online.html"), ("Read the methodology", "/en/methodology.html")],
    },
    "en/rest-period-calculator.html": {
        "what": "The calculator measures the time between the end of one shift and the start of the next and compares it with Germany's general eleven-hour rest rule.",
        "example": "If one shift ends at 22:00 and the next begins at 09:00 the following day, the rest period is exactly 11 hours.",
        "formula": "Start of the next shift minus end of the previous shift = rest period. The result is compared with the general eleven-hour reference.",
        "limits": "German working-time law includes sector-specific exceptions and compensation rules. On-call duty, collective agreements and individual cases are not assessed automatically.",
        "faqs": [("What if the result is below eleven hours?", "The calculator shows the shortfall. You still need to check whether a permitted exception applies."), ("Does it work across midnight?", "Yes. Full dates and times are used, so different calendar days are handled correctly."), ("Does commuting count as rest time?", "The tool only measures the entered interval and does not make a legal assessment of commuting time."), ("Is eleven hours always mandatory?", "It is the general German rule, but legislation and collective agreements allow exceptions in certain sectors.")],
        "related": [("Calculate working time", "/en/working-time-calculator.html"), ("Check minimum breaks", "/en/break-calculator.html"), ("Create an online shift plan", "/en/schichtplaner-online.html")],
    },
})

TOOL_GUIDES.update({
    "schichtplaner-online.html": {
        "what": "Der kostenlose Online-Schichtplaner überträgt einen persönlichen Rhythmus aus Früh-, Spät-, Nacht- und freien Tagen ab einem bekannten Startdatum in einen Monats- oder Jahreskalender.",
        "example": "Ein Rhythmus aus zwei Früh-, zwei Spät-, zwei Nacht- und zwei freien Tagen wird fortlaufend wiederholt und für jeden Kalendertag eingezeichnet.",
        "formula": "Kalendertage seit dem Startdatum modulo Rhythmuslänge bestimmen, welcher Rhythmustag an einem Datum gilt.",
        "limits": "Kurzfristige Dienständerungen, Urlaub, Krankheit und betriebliche Besonderheiten müssen außerhalb des automatisch wiederholten Grundrhythmus berücksichtigt werden.",
        "faqs": [("Ist der Online-Schichtplaner kostenlos?", "Ja. Der wiederkehrende Grundrhythmus kann ohne Registrierung als Monats- oder Jahresplan erstellt werden."), ("Bleiben meine Eingaben gespeichert?", "Der Web-Planer arbeitet direkt im Browser. Für eine dauerhafte persönliche Planung ist die Shift-Lion-App vorgesehen."), ("Kann ich den Jahresplan drucken?", "Ja. Der erzeugte Jahresplan kann gedruckt oder als PDF gespeichert werden."), ("Kann der Plan über Mitternacht reichende Schichten darstellen?", "Der Kalender markiert den jeweiligen Schichttag. Konkrete Beginn- und Endzeiten werden in diesem Rhythmusplaner nicht berechnet.")],
        "related": [("Arbeitstage im Schichtrhythmus berechnen", "/arbeitstage-rechner.html"), ("Zwei Schichtpläne vergleichen", "/schichten-vergleichen.html"), ("Persönlichen Schichtkalender dauerhaft nutzen", "/schichtplaner.html")],
    },
    "schichtzulagen-rechner.html": {
        "what": "Der Schichtzulagen-Rechner schätzt den Bruttolohn aus Grundlohn sowie frei eingegebenen Nacht-, Spät-, Sonn-, Feiertags- und weiteren Zulagen. Er ist bewusst kein Brutto-Netto-Rechner.",
        "example": "40 Nachtstunden bei 20 € Stundenlohn und 25 % Nachtzuschlag ergeben zusätzlich zum Grundlohn einen Nachtzuschlag von 200 €.",
        "formula": "Gesamtstunden × Stundenlohn = Grundlohn. Je Zuschlagsart gilt: Zuschlagsstunden × Stundenlohn × Prozentsatz.",
        "limits": "Der Rechner liefert eine Brutto-Schätzung. Ein Anspruch auf Zuschläge und deren Höhe folgen nicht aus dem Rechner, sondern aus den anwendbaren Vereinbarungen. Steuerliche Grenzen nach § 3b EStG sind von einem arbeitsrechtlichen Zahlungsanspruch zu unterscheiden.",
        "faqs": [("Kann ich eigene Zuschlagssätze verwenden?", "Ja. Alle Prozentsätze und eine zusätzliche Pauschale können individuell angepasst werden."), ("Ist das ein Brutto-Netto-Schichtzulagen-Rechner?", "Nein. Das Tool addiert Grundlohn und eingegebene Zuschläge zu einer Brutto-Schätzung; persönliche Steuern und Sozialabgaben werden nicht berechnet."), ("Werden Zuschläge automatisch steuerfrei behandelt?", "Nein. Steuerfreiheit hängt unter anderem von tatsächlicher Arbeitszeit, zusätzlicher Zahlung und den Grenzen des § 3b EStG ab."), ("Dürfen Zuschlagsstunden mehrfach eingetragen werden?", "Mathematisch ja. Ob Zuschläge kombiniert werden dürfen, richtet sich nach deinen geltenden Regelungen.")],
        "related": [("Nachtzuschlag mit konkreter Schichtzeit berechnen", "/nachtzuschlag-rechner.html"), ("Sonntagszuschlag berechnen", "/sonntagszuschlag-rechner.html"), ("Feiertagszuschlag berechnen", "/feiertagszuschlag-rechner.html"), ("Monatlichen Schichtlohn schätzen", "/monats-schichtlohn-rechner.html")],
    },
    "en/schichtplaner-online.html": {
        "what": "The online shift planner places a repeating rotation into a monthly or yearly calendar from your selected start date.",
        "example": "A rotation of two early, two late, two night and two off days repeats continuously across the calendar.",
        "formula": "Calendar days since the start date modulo rotation length determine which rotation day applies to each date.",
        "limits": "Short-notice roster changes, leave, sickness and company-specific exceptions are outside the automatically repeated base rotation.",
        "faqs": [("Are my entries stored permanently?", "The web planner works in your browser. The Shift Lion app is intended for ongoing personal planning."), ("Can I print the yearly plan?", "Yes. The generated plan can be printed or saved as a PDF."), ("Does it calculate exact overnight hours?", "It marks the shift assigned to each date; exact start and end times are not calculated here.")],
        "related": [("Calculate workdays", "/en/workdays-calculator.html"), ("Compare rotations", "/en/compare-shifts.html")],
    },
    "en/schichtzulagen-rechner.html": {
        "what": "The calculator combines base pay with editable night, late, Sunday, public holiday and additional premiums. Depending on the country or employer, these payments may also be called shift differentials or allowances.",
        "example": "40 night hours at €20 and a 25% night rate add a €200 night premium to base pay.",
        "formula": "Total hours × hourly wage = base pay. For each premium: eligible hours × hourly wage × percentage.",
        "limits": "This is a gross estimate. Tax exemptions, social contributions, collective agreements and overlap rules are not assessed legally.",
        "faqs": [("Can I use my own premium rates?", "Yes. Every percentage and the optional fixed payment can be adjusted."), ("Are premiums treated as tax-free?", "No. The calculator shows gross values and does not make a tax classification."), ("Can premium hours overlap?", "The calculation permits it, but whether rates may be combined depends on your applicable rules.")],
        "related": [("Calculate a night premium", "/en/night-allowance-calculator.html"), ("Calculate a public holiday premium", "/en/holiday-allowance-calculator.html")],
    },
})

TOOL_ARTICLE_LINKS = {
    "arbeitszeitrechner.html": ("Arbeitszeit mit Pause erklärt", "/arbeitszeit-mit-pause-berechnen.html"),
    "nachtzuschlag-rechner.html": ("Ratgeber zum Nachtzuschlag", "/nachtzuschlag-berechnen.html"),
    "feiertagszuschlag-rechner.html": ("Feiertagszuschlag bei Nachtschicht", "/feiertagszuschlag-nachtschicht.html"),
    "ueberstunden-rechner.html": ("Auszahlung oder Freizeitausgleich?", "/ueberstunden-auszahlen-oder-freizeit.html"),
    "stundenlohn-rechner.html": ("Stundenlohn aus Gehalt erklärt", "/stundenlohn-aus-gehalt-berechnen.html"),
    "arbeitstage-rechner.html": ("Arbeitstage und Schichtrhythmus", "/arbeitstage-schichtrhythmus-berechnen.html"),
    "schichten-vergleichen.html": ("Gemeinsame freie Tage planen", "/gemeinsame-freie-tage-schichtplan.html"),
    "schichtplaner-online.html": ("Online-Schichtplan richtig erstellen", "/schichtplan-online-erstellen.html"),
    "schichtzulagen-rechner.html": ("Schichtzulagen verständlich erklärt", "/schichtzulagen-berechnen.html"),
    "en/working-time-calculator.html": ("Guide to working time and breaks", "/en/calculate-working-time-with-break.html"),
    "en/night-allowance-calculator.html": ("Night allowance guide", "/en/calculate-night-shift-allowance.html"),
    "en/holiday-allowance-calculator.html": ("Public holiday premiums on night shifts", "/en/holiday-allowance-night-shift.html"),
    "en/overtime-calculator.html": ("Overtime pay or time off?", "/en/overtime-pay-or-time-off.html"),
    "en/hourly-wage-calculator.html": ("Hourly wage from salary guide", "/en/calculate-hourly-wage-from-salary.html"),
    "en/workdays-calculator.html": ("Workdays and shift rotations", "/en/calculate-workdays-shift-rotation.html"),
    "en/compare-shifts.html": ("Plan shared days off", "/en/find-shared-days-off-shift-plan.html"),
    "en/schichtplaner-online.html": ("Create an online shift plan", "/en/create-shift-plan-online.html"),
    "en/schichtzulagen-rechner.html": ("Shift premiums explained", "/en/calculate-shift-allowances.html"),
}

TOOL_APP_BENEFITS = {
    "arbeitszeitrechner.html": "Arbeitszeiten, Pausen und Überstunden dauerhaft im Schichtkalender behalten",
    "nachtzuschlag-rechner.html": "Nachtschichten und die anschließende Erholungszeit gemeinsam planen",
    "feiertagszuschlag-rechner.html": "Feiertagsschichten direkt im persönlichen Kalender erkennen",
    "ueberstunden-rechner.html": "Überstunden und freie Tage im gesamten Schichtrhythmus einordnen",
    "stundenlohn-rechner.html": "Schichten und deine voraussichtliche Vergütung zusammen überblicken",
    "arbeitstage-rechner.html": "Arbeitstage, Urlaub und freie Tage langfristig planen",
    "schichten-vergleichen.html": "Mehrere Schichtgruppen vergleichen und gemeinsame freie Tage finden",
    "schichtplaner-online.html": "Deinen Schichtplan unterwegs pflegen und private Termine ergänzen",
    "schichtzulagen-rechner.html": "Schichtplan und voraussichtliche Zuschläge zusammen verfolgen",
    "en/working-time-calculator.html": "Keep working hours, breaks and overtime together in your shift calendar",
    "en/night-allowance-calculator.html": "Plan night shifts and the recovery time that follows them",
    "en/holiday-allowance-calculator.html": "See holiday shifts directly in your personal calendar",
    "en/overtime-calculator.html": "Put overtime and days off into the context of your full rotation",
    "en/hourly-wage-calculator.html": "Track shifts and expected pay in one place",
    "en/workdays-calculator.html": "Plan workdays, leave and days off well ahead",
    "en/compare-shifts.html": "Compare several shift groups and find shared days off",
    "en/schichtplaner-online.html": "Maintain your shift plan on the go and add personal appointments",
    "en/schichtzulagen-rechner.html": "Track your shift plan and expected allowances together",
}


def public_path(rel):
    path = rel.as_posix()
    if path == "index.html":
        return "/"
    if path == "en/index.html":
        return "/en/"
    if path == "tools/index.html":
        return "/tools/"
    if path == "en/tools/index.html":
        return "/en/tools/"
    return "/" + path


def add_seo_metadata(text, rel):
    key = rel.as_posix()
    url = CONFIG["site_url"].rstrip("/") + public_path(rel)
    title = SEO_TITLES.get(key)
    if title:
        text = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title)}</title>", text, count=1, flags=re.I | re.S)
    tags = []
    description = SEO_DESCRIPTIONS.get(key)
    if description:
        text = re.sub(r'<meta\s+name=["\']description["\'][^>]*>', '', text, flags=re.I)
        tags.append(f'<meta name="description" content="{html.escape(description, quote=True)}">')
    text = re.sub(r'<link\s+rel=["\']canonical["\'][^>]*>', '', text, flags=re.I)
    tags.append(f'<link rel="canonical" href="{html.escape(url, quote=True)}">')
    pair = LANGUAGE_PAIRS.get(key)
    if not pair:
        pair = next((de for de, en in LANGUAGE_PAIRS.items() if en == key), None)
    if not pair:
        candidate = key[3:] if key.startswith("en/") else "en/" + key
        if (SRC / candidate).exists():
            pair = candidate
    if pair:
        text = re.sub(r'<link\s+rel=["\']alternate["\'][^>]*hreflang=[^>]*>', '', text, flags=re.I)
        language = "en" if key.startswith("en/") else "de"
        other_language = "de" if language == "en" else "en"
        other_url = CONFIG["site_url"].rstrip("/") + public_path(Path(pair))
        tags.append(f'<link rel="alternate" hreflang="{language}" href="{html.escape(url, quote=True)}">')
        tags.append(f'<link rel="alternate" hreflang="{other_language}" href="{html.escape(other_url, quote=True)}">')
        if language == "en":
            tags.append(f'<link rel="alternate" hreflang="x-default" href="{html.escape(other_url, quote=True)}">')
    if tags:
        text = re.sub(r"</head>", "".join(tags) + "</head>", text, count=1, flags=re.I)
    return text


def fix_english_language_switch(text, rel):
    key = rel.as_posix()
    if not key.startswith("en/"):
        return text
    german = next((de for de, english in LANGUAGE_PAIRS.items() if english == key), None)
    if not german:
        candidate = key[3:]
        if (SRC / candidate).exists() or (OUT / candidate).exists():
            german = candidate
    if not german:
        return text
    target = public_path(Path(german))
    return re.sub(
        r'<a\b([^>]*?)href=["\'][^"\']*["\']([^>]*)>\s*(DE|Deutsch)\s*</a>',
        rf'<a\1href="{html.escape(target, quote=True)}"\2>\3</a>',
        text,
        flags=re.I,
    )


def ensure_english_x_default(text, rel):
    if not rel.as_posix().startswith("en/"):
        return text
    key = rel.as_posix()
    german = next((de for de, english in LANGUAGE_PAIRS.items() if english == key), None)
    if not german:
        candidate = key[3:]
        german = candidate if (SRC / candidate).exists() or (OUT / candidate).exists() else "index.html"
    base = CONFIG["site_url"].rstrip("/")
    german_href = base + public_path(Path(german))
    english_href = base + public_path(rel)
    tags = ""
    if 'hreflang="en"' not in text:
        tags += f'<link rel="alternate" hreflang="en" href="{html.escape(english_href, quote=True)}">'
    if 'hreflang="de"' not in text:
        tags += f'<link rel="alternate" hreflang="de" href="{html.escape(german_href, quote=True)}">'
    if 'hreflang="x-default"' not in text:
        tags += f'<link rel="alternate" hreflang="x-default" href="{html.escape(german_href, quote=True)}">'
    return text.replace("</head>", tags + "</head>", 1)


def add_social_metadata(text, rel):
    """Keep Open Graph and Twitter previews aligned with page SEO metadata."""
    if re.search(r'<meta\s+name=["\']robots["\'][^>]*noindex', text, re.I):
        return text
    head = text.split("</head>", 1)[0]
    title_match = re.search(r"<title\b[^>]*>(.*?)</title>", head, re.I | re.S)
    description_match = re.search(
        r'<meta\s+name=["\']description["\'][^>]*content=["\']([^"\']*)',
        head,
        re.I,
    )
    canonical_match = re.search(
        r'<link\s+rel=["\']canonical["\'][^>]*href=["\']([^"\']+)',
        head,
        re.I,
    )
    if not (title_match and description_match and canonical_match):
        return text

    title = plain_text(title_match.group(1))
    description = html.unescape(description_match.group(1)).strip()
    url = html.unescape(canonical_match.group(1)).strip()
    english = rel.as_posix().startswith("en/")
    image_path = "/tools-bild-englisch.png" if english else "/tools-bild-deutsch.png"
    image_url = CONFIG["site_url"].rstrip("/") + image_path
    locale = "en_US" if english else "de_DE"

    social_names = (
        "og:title", "og:description", "og:url", "og:image", "og:type", "og:site_name", "og:locale",
        "twitter:card", "twitter:title", "twitter:description", "twitter:image",
    )
    for name in social_names:
        text = re.sub(
            rf'<meta\s+(?:property|name)=["\']{re.escape(name)}["\'][^>]*>',
            "",
            text,
            flags=re.I,
        )
    text = re.sub(r"^[ \t]+$", "", text, flags=re.M)
    tags = (
        f'<meta property="og:type" content="website">'
        f'<meta property="og:site_name" content="Shift Lion">'
        f'<meta property="og:locale" content="{locale}">'
        f'<meta property="og:title" content="{html.escape(title, quote=True)}">'
        f'<meta property="og:description" content="{html.escape(description, quote=True)}">'
        f'<meta property="og:url" content="{html.escape(url, quote=True)}">'
        f'<meta property="og:image" content="{html.escape(image_url, quote=True)}">'
        f'<meta name="twitter:card" content="summary_large_image">'
        f'<meta name="twitter:title" content="{html.escape(title, quote=True)}">'
        f'<meta name="twitter:description" content="{html.escape(description, quote=True)}">'
        f'<meta name="twitter:image" content="{html.escape(image_url, quote=True)}">'
    )
    return re.sub(r"</head>", tags + "</head>", text, count=1, flags=re.I)


def integrate_contact_page(text, rel):
    """Route footer contact links through the central contact page."""
    if rel.as_posix() == "kontakt.html":
        return text
    english = rel.as_posix().startswith("en/")
    label = "Contact" if english else "Kontakt"
    contact_path = "/en/contact.html" if english else "/kontakt.html"

    def update_footer(match):
        footer = match.group(0)
        footer = re.sub(
            r'<a\b([^>]*?)href=["\']mailto:[^"\']+["\']([^>]*)>.*?</a>',
            rf'<a\1href="{contact_path}"\2>{label}</a>',
            footer,
            flags=re.I | re.S,
        )
        if re.search(rf'href=["\']{re.escape(contact_path)}["\']', footer, re.I):
            return footer
        link = f'<a href="{contact_path}">{label}</a>'
        if re.search(r"<small\b", footer, re.I):
            return re.sub(r"<small\b", link + "<small", footer, count=1, flags=re.I)
        return re.sub(r"</footer>", link + "</footer>", footer, count=1, flags=re.I)

    return re.sub(r"<footer\b.*?</footer>", update_footer, text, flags=re.I | re.S)


def plain_text(value):
    value = re.sub(r"<[^>]+>", " ", value)
    return html.unescape(re.sub(r"\s+", " ", value)).strip()


def optimize_content_images(text):
    def optimize(match):
        tag = match.group(0)
        def add_attributes(value, attributes):
            return re.sub(r'\s*/?>$', f' {attributes}>', value)
        source = re.search(r'src=["\']([^"\']+)["\']', tag, re.I)
        if not source:
            return tag
        filename = source.group(1).rsplit("/", 1)[-1]
        image = CONTENT_IMAGES.get(filename)
        if not image:
            return tag
        replacement, width, height = image
        new_source = source.group(1)[:-len(filename)] + replacement
        tag = tag[:source.start(1)] + new_source + tag[source.end(1):]
        if filename == "Shift-Lion-Logo-groß.png" and not re.search(r'\salt=["\']', tag, re.I):
            tag = add_attributes(tag, 'alt="Shift Lion"')
        if not re.search(r'\swidth=["\']', tag, re.I):
            tag = add_attributes(tag, f'width="{width}" height="{height}"')
        if not re.search(r'\sdecoding=["\']', tag, re.I):
            tag = add_attributes(tag, 'decoding="async"')
        if not re.search(r'\sloading=["\']', tag, re.I):
            if filename.startswith("tools-bild-") or filename == "Shift-Lion-Logo-groß.png":
                tag = add_attributes(tag, 'loading="eager" fetchpriority="high"')
            else:
                tag = add_attributes(tag, 'loading="lazy"')
        return tag
    return re.sub(r'<img\b[^>]*>', optimize, text, flags=re.I)


def remove_unpublished_legal_links(text):
    """Legal notices are complete and may remain linked in page footers."""
    return text


def add_accessibility_foundation(text):
    """Add a consistent keyboard entry point without changing page layouts."""
    if '<link rel="stylesheet" href="/accessibility.css?v=1">' not in text:
        text = re.sub(
            r"</head>",
            '<link rel="stylesheet" href="/accessibility.css?v=1"></head>',
            text,
            count=1,
            flags=re.I,
        )
    main_match = re.search(r"<main\b[^>]*>", text, re.I)
    if not main_match:
        return text
    main_tag = main_match.group(0)
    if re.search(r"\sid=[\"']", main_tag, re.I):
        main_id = re.search(r"\sid=[\"']([^\"']+)", main_tag, re.I).group(1)
    else:
        main_id = "main-content"
        updated_main = re.sub(r">$", ' id="main-content">', main_tag)
        text = text[:main_match.start()] + updated_main + text[main_match.end():]
    if "class=\"skip-link\"" not in text:
        language_match = re.search(r"<html[^>]+lang=[\"']([^\"']+)", text, re.I)
        english = bool(language_match and language_match.group(1).lower().startswith("en"))
        label = "Skip to main content" if english else "Zum Hauptinhalt springen"
        text = re.sub(
            r"(<body\b[^>]*>)",
            rf'\1<a class="skip-link" href="#{html.escape(main_id, quote=True)}">{label}</a>',
            text,
            count=1,
            flags=re.I,
        )
    return text


def add_analytics_consent(text):
    """Install Basic Consent Mode v2 and the shared consent UI on every page."""
    if 'id="shiftlion-consent-default"' in text:
        return text
    consent_bootstrap = f'''<script id="shiftlion-consent-default">
window.dataLayer=window.dataLayer||[];
window.gtag=window.gtag||function(){{dataLayer.push(arguments);}};
gtag('consent','default',{{
  analytics_storage:'denied',
  ad_storage:'denied',
  ad_user_data:'denied',
  ad_personalization:'denied'
}});
</script><link rel="stylesheet" href="/analytics-consent.css?v=5"><script defer src="/analytics-consent.js?v=5" data-measurement-id="{GA4_MEASUREMENT_ID}"></script>'''
    text = re.sub(
        r"</head>",
        consent_bootstrap + "</head>",
        text,
        count=1,
        flags=re.I,
    )
    return text


def validate_internal_links():
    """Stop the build when a visible internal page link has no target."""
    broken = []
    anchor_pattern = re.compile(r'<a\b[^>]*\shref=["\']([^"\']+)["\']', re.I)
    for source in OUT.rglob("*.html"):
        page = source.read_text(encoding="utf-8")
        for href in anchor_pattern.findall(page):
            if not href.startswith("/") or href.startswith("//"):
                continue
            path = href.split("#", 1)[0].split("?", 1)[0]
            if not path:
                continue
            relative = path.lstrip("/")
            target = OUT / relative
            if path.endswith("/") or not Path(relative).suffix:
                target = target / "index.html"
            if not target.exists():
                broken.append(f"{source.relative_to(OUT)} -> {href}")
    if broken:
        preview = "\n".join(sorted(set(broken))[:25])
        raise RuntimeError(f"Fehlende interne Linkziele:\n{preview}")


def validate_seo_foundation():
    """Verify indexable pages have one clear search result and one main heading."""
    errors = []
    canonical_pages = {}
    sitemap = (OUT / "sitemap.xml").read_text(encoding="utf-8")
    sitemap_urls = set(re.findall(r"<loc>(.*?)</loc>", sitemap, re.I))
    for source in OUT.rglob("*.html"):
        relative = source.relative_to(OUT).as_posix()
        if relative.startswith("google"):
            continue
        page = source.read_text(encoding="utf-8")
        if re.search(r'<meta\s+name=["\']robots["\'][^>]*noindex', page, re.I):
            continue
        head = page.split("</head>", 1)[0]
        titles = re.findall(r"<title\b[^>]*>(.*?)</title>", head, re.I | re.S)
        descriptions = re.findall(r'<meta\s+name=["\']description["\'][^>]*>', head, re.I)
        canonicals = re.findall(r'<link\s+rel=["\']canonical["\'][^>]*href=["\']([^"\']+)', head, re.I)
        social_fields = (
            "og:title", "og:description", "og:url", "og:image",
            "twitter:card", "twitter:title", "twitter:description", "twitter:image",
        )
        visible = re.sub(r"<(script|style)\b.*?</\1>", "", page, flags=re.I | re.S)
        headings = re.findall(r"<h1\b", visible, re.I)
        if len(titles) != 1:
            errors.append(f"{relative}: {len(titles)} Title")
        if len(descriptions) != 1:
            errors.append(f"{relative}: {len(descriptions)} Meta-Descriptions")
        if len(canonicals) != 1:
            errors.append(f"{relative}: {len(canonicals)} Canonicals")
        for field in social_fields:
            count = len(re.findall(
                rf'<meta\s+(?:property|name)=["\']{re.escape(field)}["\'][^>]*>',
                head,
                re.I,
            ))
            if count != 1:
                errors.append(f"{relative}: {count} {field}")
        social_images = re.findall(
            r'<meta\s+(?:property|name)=["\'](?:og:image|twitter:image)["\'][^>]*content=["\']([^"\']+)',
            head,
            re.I,
        )
        if any(not image.startswith("https://shiftlion.app/") for image in social_images):
            errors.append(f"{relative}: Social-Bild ist nicht absolut")
        if len(headings) != 1:
            errors.append(f"{relative}: {len(headings)} sichtbare H1")
        if len(canonicals) == 1:
            canonical = canonicals[0]
            if canonical in canonical_pages:
                errors.append(f"{relative}: Canonical doppelt mit {canonical_pages[canonical]}")
            canonical_pages[canonical] = relative
            if canonical not in sitemap_urls:
                errors.append(f"{relative}: Canonical fehlt in Sitemap ({canonical})")
    if errors:
        raise RuntimeError("SEO-Grundprüfung fehlgeschlagen:\n" + "\n".join(errors[:30]))


def page_label(text, rel):
    heading = re.search(r"<h1[^>]*>(.*?)</h1>", text, re.I | re.S)
    if heading:
        return plain_text(heading.group(1))
    title = re.search(r"<title>(.*?)</title>", text, re.I | re.S)
    if title:
        return re.split(r"\s+[|–-]\s+Shift Lion", plain_text(title.group(1)), maxsplit=1)[0]
    return rel.stem.replace("-", " ").title()


def add_tool_guide(text, rel):
    key = rel.as_posix()
    guide = TOOL_GUIDES.get(key)
    if not guide or 'class="tool-guide"' in text:
        return text
    is_english = key.startswith("en/")
    labels = ({
        "title": "Understand the result",
        "what": "What does this tool calculate?",
        "example": "Example",
        "formula": "How it is calculated",
        "limits": "What is not included?",
        "faq": "Frequently asked questions",
        "related": "Useful next steps",
        "app": "Plan your complete rotation in the Shift Lion app",
    } if is_english else {
        "title": "Ergebnis richtig verstehen",
        "what": "Was berechnet dieses Tool?",
        "example": "Kurzes Beispiel",
        "formula": "So wird gerechnet",
        "limits": "Was berücksichtigt der Rechner nicht?",
        "faq": "Häufige Fragen",
        "related": "Passende nächste Schritte",
        "app": "Kompletten Schichtrhythmus in der Shift-Lion-App planen",
    })
    faq = "".join(
        f"<details><summary>{html.escape(question)}</summary><p>{html.escape(answer)}</p></details>"
        for question, answer in guide["faqs"]
    )
    related_pairs = list(guide["related"])
    article_link = TOOL_ARTICLE_LINKS.get(key)
    if article_link:
        related_pairs.insert(0, article_link)
    related = "".join(
        f'<a href="{html.escape(href, quote=True)}">{html.escape(label)} →</a>'
        for label, href in related_pairs
    )
    section = (
        '<section class="tool-guide" aria-labelledby="toolGuideTitle">'
        f'<div class="tool-guide-head"><span>{"RECHENHILFE" if not is_english else "CALCULATION GUIDE"}</span>'
        f'<h2 id="toolGuideTitle">{labels["title"]}</h2></div>'
        '<div class="tool-guide-grid">'
        f'<article><h3>{labels["what"]}</h3><p>{html.escape(guide["what"])}</p></article>'
        f'<article class="tool-example"><h3>{labels["example"]}</h3><p>{html.escape(guide["example"])}</p></article>'
        f'<article><h3>{labels["formula"]}</h3><p>{html.escape(guide["formula"])}</p></article>'
        f'<article><h3>{labels["limits"]}</h3><p>{html.escape(guide["limits"])}</p></article>'
        '</div>'
        f'<div class="tool-guide-faq"><h3>{labels["faq"]}</h3>{faq}</div>'
        f'<div class="tool-guide-links"><div><strong>{labels["related"]}</strong>{related}</div></div>'
        '</section>'
    )
    app_cta = re.search(r'<section class="app-cta"', text, re.I)
    if app_cta:
        return text[:app_cta.start()] + section + text[app_cta.start():]
    page_cta = re.search(r'<section class="cta"', text, re.I)
    if page_cta:
        return text[:page_cta.start()] + section + text[page_cta.start():]
    main_end = text.lower().rfind("</main>")
    return text[:main_end] + section + text[main_end:] if main_end != -1 else text


def add_tool_article_link(text, rel):
    key = rel.as_posix()
    article = TOOL_ARTICLE_LINKS.get(key)
    if not article or 'class="tool-article-link"' in text:
        return text
    label, href = article
    english = key.startswith("en/")
    section = (
        '<section class="tool-article-link" aria-label="'
        + ("Detailed calculation guide" if english else "Ausführlicher Rechenratgeber")
        + '"><div><strong>'
        + ("Want the full calculation explained?" if english else "Du möchtest die Berechnung genau verstehen?")
        + '</strong><span>'
        + ("The guide explains the formula, an example and important limitations." if english else "Im Ratgeber findest du Formel, Beispiel und wichtige Einschränkungen.")
        + '</span></div><a href="'
        + html.escape(href, quote=True) + '">' + html.escape(label) + ' →</a></section>'
    )
    text = re.sub(r"</head>", '<link rel="stylesheet" href="/tool-article-link.css?v=1"></head>', text, count=1, flags=re.I)
    app_cta = re.search(r'<section class="app-cta"', text, re.I)
    if app_cta:
        return text[:app_cta.start()] + section + text[app_cta.start():]
    page_cta = re.search(r'<section class="cta"', text, re.I)
    if page_cta:
        return text[:page_cta.start()] + section + text[page_cta.start():]
    main_end = text.lower().rfind("</main>")
    return text[:main_end] + section + text[main_end:] if main_end != -1 else text


def add_guide_navigation(text, rel):
    if rel.as_posix().startswith("en/"):
        addition = '<a href="/en/guides/">Guides</a>'
        anchors = ('<a href="/en/tools/">All Tools</a>', '<a href="/en/tools/">Tools</a>')
    else:
        addition = '<a href="/ratgeber/">Ratgeber</a>'
        anchors = ('<a href="/tools/">Alle Tools</a>', '<a href="/tools/">Tools</a>')
    for anchor in anchors:
        text = re.sub(re.escape(anchor) + rf'(?!\s*{re.escape(addition)})', anchor + addition, text)
    return text


TOPIC_PATHS = {
    "schichtplaner.html": ("Planung", [
        ("Schichtplan kostenlos im Browser erstellen", "/schichtplaner-online.html"),
        ("Zwei Schichtrhythmen vergleichen", "/schichten-vergleichen.html"),
    ]),
    "schichtplaner-online.html": ("Planung", [
        ("Persönlichen Plan dauerhaft in der App verwalten", "/schichtplaner.html"),
        ("Gemeinsame freie Tage finden", "/schichten-vergleichen.html"),
    ]),
    "schichten-vergleichen.html": ("Planung", [
        ("Eigenen Schichtplan online erstellen", "/schichtplaner-online.html"),
        ("Umfangreichere Pläne in der App verwalten", "/schichtplaner.html"),
    ]),
    "schichtzulagen-rechner.html": ("Geld", [
        ("Nachtzuschlag einzeln berechnen", "/nachtzuschlag-rechner.html"),
        ("Sonntagszuschlag einzeln berechnen", "/sonntagszuschlag-rechner.html"),
        ("Feiertagszuschlag einzeln berechnen", "/feiertagszuschlag-rechner.html"),
    ]),
    "nachtzuschlag-rechner.html": ("Geld", [
        ("Alle Schichtzulagen zusammen berechnen", "/schichtzulagen-rechner.html"),
        ("Weiter zum Sonntagszuschlag", "/sonntagszuschlag-rechner.html"),
    ]),
    "sonntagszuschlag-rechner.html": ("Geld", [
        ("Zurück zum Nachtzuschlag", "/nachtzuschlag-rechner.html"),
        ("Weiter zum Feiertagszuschlag", "/feiertagszuschlag-rechner.html"),
    ]),
    "feiertagszuschlag-rechner.html": ("Geld", [
        ("Zurück zum Sonntagszuschlag", "/sonntagszuschlag-rechner.html"),
        ("Überstunden berechnen", "/ueberstunden-rechner.html"),
    ]),
    "ueberstunden-rechner.html": ("Geld", [
        ("Alle Schichtzulagen berechnen", "/schichtzulagen-rechner.html"),
        ("Feiertagszuschlag berechnen", "/feiertagszuschlag-rechner.html"),
    ]),
    "spaetschicht-tipps.html": ("Alltag", [
        ("Frühschicht besser organisieren", "/fruehschicht-tipps.html"),
        ("Nachtschicht besser bewältigen", "/nachtschicht-tipps.html"),
        ("Schlaf bei Schichtarbeit verbessern", "/schichtarbeit-schlaf.html"),
    ]),
    "fruehschicht-tipps.html": ("Alltag", [
        ("Spätschicht besser organisieren", "/spaetschicht-tipps.html"),
        ("Nachtschicht besser bewältigen", "/nachtschicht-tipps.html"),
        ("Schlaf bei Schichtarbeit verbessern", "/schichtarbeit-schlaf.html"),
    ]),
    "nachtschicht-tipps.html": ("Alltag", [
        ("Spätschicht besser organisieren", "/spaetschicht-tipps.html"),
        ("Schlaf bei Schichtarbeit verbessern", "/schichtarbeit-schlaf.html"),
        ("Familienzeit trotz Schichtarbeit planen", "/schichtarbeit-familie.html"),
    ]),
    "schichtarbeit-schlaf.html": ("Alltag", [
        ("Tipps für die Nachtschicht", "/nachtschicht-tipps.html"),
        ("Familienzeit besser planen", "/schichtarbeit-familie.html"),
    ]),
    "schichtarbeit-familie.html": ("Alltag", [
        ("Schlaf und Erholung verbessern", "/schichtarbeit-schlaf.html"),
        ("Gemeinsame freie Tage finden", "/gemeinsame-freie-tage-schichtplan.html"),
    ]),
}


def add_topic_path(text, rel):
    topic_path = TOPIC_PATHS.get(rel.as_posix())
    if not topic_path or 'class="topic-path"' in text:
        return text
    topic, links = topic_path
    link_html = "".join(
        f'<a href="{html.escape(href, quote=True)}">{html.escape(label)} <span aria-hidden="true">→</span></a>'
        for label, href in links
    )
    section = (
        f'<nav class="topic-path" aria-label="Themenpfad {html.escape(topic, quote=True)}">'
        f'<div><span>THEMENPFAD {html.escape(topic.upper())}</span>'
        f'<strong>Passend weiterlesen und weiterrechnen</strong></div>'
        f'<div class="topic-path-links">{link_html}</div></nav>'
    )
    text = re.sub(
        r"</head>",
        '<link rel="stylesheet" href="/topic-path.css?v=1"></head>',
        text,
        count=1,
        flags=re.I,
    )
    app_cta = re.search(r'<section class="app-cta"', text, re.I)
    if app_cta:
        return text[:app_cta.start()] + section + text[app_cta.start():]
    page_cta = re.search(r'<section class="cta"', text, re.I)
    if page_cta:
        return text[:page_cta.start()] + section + text[page_cta.start():]
    main_end = text.lower().rfind("</main>")
    return text[:main_end] + section + text[main_end:] if main_end != -1 else text


PLANNER_POSITIONING = {
    "schichtplaner.html": (
        "Persönlicher Schichtkalender in der App",
        "Hier planst du deinen eigenen Schichtrhythmus, private Termine, Urlaub und gemeinsame freie Zeit dauerhaft auf dem Smartphone.",
        (("Arbeitgeber-Dienstplan persönlich übertragen", "/dienstplan-app.html", "Wenn dein Betrieb den Plan vorgibt und du ihn in deinen Alltag übernehmen möchtest."), ("Kostenlosen Grundrhythmus im Browser erstellen", "/schichtplaner-online.html", "Wenn du ohne Installation schnell einen Monats- oder Jahresplan brauchst.")),
    ),
    "dienstplan-app.html": (
        "Den fertigen Arbeitgeberplan persönlich übernehmen",
        "Diese Seite zeigt, wie du einen bereits erstellten betrieblichen Dienstplan in deinen persönlichen Kalender überträgst und um Urlaub oder Termine ergänzt.",
        (("Eigenen Schichtrhythmus in der App planen", "/schichtplaner.html", "Wenn du deinen persönlichen Rhythmus und gemeinsame freie Tage langfristig organisieren möchtest."), ("Grundplan kostenlos im Browser erzeugen", "/schichtplaner-online.html", "Wenn du zunächst nur eine wiederkehrende Folge als Monats- oder Jahresplan ausgeben willst.")),
    ),
    "schichtplaner-online.html": (
        "Kostenloser Grundplan direkt im Browser",
        "Der Online-Planer wiederholt deinen festen Schichtrhythmus und erzeugt ohne Konto einen Monats- oder Jahresplan zum Drucken. Einzelne Termine werden hier bewusst nicht verwaltet.",
        (("Persönlichen Schichtkalender dauerhaft nutzen", "/schichtplaner.html", "Für einzelne Änderungen, Urlaub, Termine und die mobile Nutzung."), ("Arbeitgeber-Dienstplan in den Alltag übertragen", "/dienstplan-app.html", "Für einen bereits vorgegebenen betrieblichen Plan.")),
    ),
    "en/schichtplaner.html": (
        "Your personal shift calendar in the app",
        "Plan your own rotation, private appointments, leave and shared days off permanently on your phone.",
        (("Transfer an employer duty roster", "/en/dienstplan-app.html", "For a schedule that has already been created by your workplace."), ("Create a free base rotation in your browser", "/en/schichtplaner-online.html", "For a quick monthly or yearly plan without installing the app.")),
    ),
    "en/dienstplan-app.html": (
        "Bring your employer roster into your personal calendar",
        "Transfer a duty roster that your workplace has already created, then add leave, appointments and personal plans.",
        (("Plan your own rotation in the app", "/en/schichtplaner.html", "For a long-term personal shift calendar and shared days off."), ("Generate a free base plan in your browser", "/en/schichtplaner-online.html", "For a repeating monthly or yearly schedule without an account.")),
    ),
    "en/schichtplaner-online.html": (
        "A free base schedule directly in your browser",
        "The online planner repeats a fixed rotation and creates a printable monthly or yearly plan without an account. It deliberately does not manage individual appointments.",
        (("Use a permanent personal shift calendar", "/en/schichtplaner.html", "For individual changes, leave, appointments and mobile planning."), ("Transfer an employer duty roster", "/en/dienstplan-app.html", "For a schedule that has already been set by your workplace.")),
    ),
}

PLANNER_CONTENT_REPLACEMENTS = {
    "en/dienstplan-app.html": (
        ("Manage early, late and night duties, vacation, appointments and days off on your phone.", "Transfer the duty roster created by your employer to your phone, then add leave, appointments and days off."),
        ("<h2>Why this matters</h2><p>Changing shifts affect sleep, energy, appointments and time with other people. A clear plan makes the next step easier to see.</p>", "<h2>From workplace roster to personal overview</h2><p>Your employer assigns the duties. Shift Lion gives you a private copy that is easier to combine with leave, appointments and everyday plans.</p>"),
        ("<h2>Practical tips</h2>", "<h2>Keep the assigned duties useful in everyday life</h2>"),
        ("<h3>Custom duties</h3><p>Create your own duty names, colors, working times and repeating sequences.</p>", "<h3>Copy assigned duties</h3><p>Transfer early, late, night and custom duties with their times and colours.</p>"),
        ("<h2>Plan around your real rotation</h2><p>Shift Lion helps you keep shifts, days off and appointments in one place and compare schedules with the people who matter.</p>", "<h2>Personal calendar, not staff scheduling software</h2><p>Shift Lion does not create a company-wide roster or assign employees. It helps one shift worker organise a roster that has already been set.</p>"),
        ("<h3>Do these tips work for rotating schedules?</h3><p>Yes. Adapt them to your shift sequence, personal health and recovery needs.</p>", "<h3>Does Shift Lion create the employer roster?</h3><p>No. Your workplace remains responsible for staff scheduling; the app is for your personal overview.</p>"),
    ),
}


def add_planner_positioning(text, rel):
    item = PLANNER_POSITIONING.get(rel.as_posix())
    if not item or 'class="planner-positioning"' in text:
        return text
    for old, new in PLANNER_CONTENT_REPLACEMENTS.get(rel.as_posix(), ()):
        text = text.replace(old, new)
    title, description, choices = item
    english = rel.as_posix().startswith("en/")
    cards = "".join(
        f'<a href="{html.escape(href, quote=True)}">{html.escape(label)} →<span>{html.escape(note)}</span></a>'
        for label, href, note in choices
    )
    section = (
        '<section class="planner-positioning" aria-labelledby="plannerChoiceTitle">'
        f'<span>{"Choose the right planner" if english else "Den passenden Planer wählen"}</span>'
        f'<h2 id="plannerChoiceTitle">{html.escape(title)}</h2><p>{html.escape(description)}</p>'
        f'<div class="planner-choice-grid">{cards}</div></section>'
    )
    text = re.sub(r"</head>", '<link rel="stylesheet" href="/planner-positioning.css?v=1"></head>', text, count=1, flags=re.I)
    cta = re.search(r'<section class="cta"', text, re.I)
    if cta:
        return text[:cta.start()] + section + text[cta.start():]
    main_end = text.lower().rfind("</main>")
    return text[:main_end] + section + text[main_end:] if main_end != -1 else text


def add_structured_data(text, rel):
    key = rel.as_posix()
    site_url = CONFIG["site_url"].rstrip("/")
    url = site_url + public_path(rel)
    is_english = key.startswith("en/")
    graph = []
    is_legacy_guide = rel.name in GUIDE_PAGE_NAMES

    if is_legacy_guide:
        headline_match = re.search(r"<h1\b[^>]*>(.*?)</h1>", text, re.I | re.S)
        description_match = re.search(
            r'<meta\s+name=["\']description["\'][^>]*content=["\']([^"\']+)',
            text,
            re.I,
        )
        headline = plain_text(headline_match.group(1)) if headline_match else page_label(text, rel)
        description = html.unescape(description_match.group(1)) if description_match else ""
        graph.append({
            "@type": "Article",
            "@id": f"{url}#article",
            "headline": headline,
            "description": description,
            "inLanguage": "en" if is_english else "de",
            "mainEntityOfPage": {"@type": "WebPage", "@id": url},
            "author": {"@type": "Organization", "name": "Shift Lion editorial team" if is_english else "Shift Lion Redaktion"},
            "publisher": {"@type": "Organization", "name": "Shift Lion editorial team" if is_english else "Shift Lion Redaktion", "url": f"{site_url}/"},
            "datePublished": GUIDE_PUBLISHED,
            "dateModified": GUIDE_REVIEWED,
        })

    if key in {"index.html", "en/index.html"}:
        graph.append({
            "@type": "Organization",
            "@id": f"{site_url}/#organization",
            "name": "Master in Pocket",
            "alternateName": "Shift Lion",
            "url": f"{site_url}/",
            "email": "masterinpocket@gmail.com",
            "brand": {"@type": "Brand", "name": "Shift Lion"},
            "contactPoint": {
                "@type": "ContactPoint",
                "contactType": "customer support",
                "email": "masterinpocket@gmail.com",
                "availableLanguage": ["de", "en"],
            },
            "logo": {
                "@type": "ImageObject",
                "url": f"{site_url}/Shift-Lion-Logo-gro%C3%9F.png",
            },
            "sameAs": [
                "https://play.google.com/store/apps/developer?id=Master+in+Pocket"
            ],
        })

    if key in APP_PAGE_NAMES:
        feature_list = (
            [
                "Plan early, late, night and rotating shifts",
                "Manage custom rotations and multiple shift groups",
                "Find shared days off",
                "Manage leave and appointments",
                "Review planned working hours and estimated pay",
                "Use statistics, calendar export and local backup",
                "Use the app offline without a mandatory account",
            ]
            if is_english else
            [
                "Früh-, Spät-, Nacht- und Wechselschichten planen",
                "Eigene Schichtrhythmen und mehrere Schichtgruppen verwalten",
                "Gemeinsame freie Tage finden",
                "Urlaub und Termine verwalten",
                "Arbeitszeiten und voraussichtlichen Lohn einschätzen",
                "Statistiken, Kalenderexport und lokale Datensicherung",
                "Offline und ohne Pflichtkonto nutzbar",
            ]
        )
        graph.append({
            "@type": "SoftwareApplication",
            "@id": f"{site_url}/#android-app",
            "name": "Shift Lion",
            "url": url,
            "description": (
                "Shift planner for rotating shifts, shared days off, appointments and working-time overview."
                if is_english else
                "Schichtplaner für Wechselschichten, gemeinsame freie Tage, Termine und Arbeitszeitübersicht."
            ),
            "applicationCategory": "ProductivityApplication",
            "operatingSystem": "Android",
            "downloadUrl": "https://play.google.com/store/apps/details?id=com.masterinpocket.shiftmaestro",
            "sameAs": "https://play.google.com/store/apps/details?id=com.masterinpocket.shiftmaestro",
            "featureList": feature_list,
            "image": f"{site_url}/kalender.jpg",
            "publisher": {"@id": f"{site_url}/#organization"},
            "offers": {
                "@type": "Offer",
                "price": "0",
                "priceCurrency": "EUR",
                "description": (
                    "Free to install; optional in-app purchases are available."
                    if is_english else
                    "Kostenlos installierbar; optionale In-App-Käufe verfügbar."
                ),
            },
        })

    if key not in {"index.html", "en/index.html"}:
        current_label = page_label(text, rel)
        items = [{
            "@type": "ListItem",
            "position": 1,
            "name": "Home" if is_english else "Startseite",
            "item": f"{site_url}/en/" if is_english else f"{site_url}/",
        }]
        is_tool = rel.name in TOOL_PAGES or key in STEP9_TOOLS or rel.parent.name == "tools"
        if is_legacy_guide:
            items.append({
                "@type": "ListItem",
                "position": 2,
                "name": "Guides" if is_english else "Ratgeber",
                "item": f"{site_url}/en/guides/" if is_english else f"{site_url}/ratgeber/",
            })
        if is_tool:
            items.append({
                "@type": "ListItem",
                "position": 2,
                "name": "All Tools" if is_english else "Alle Tools",
                "item": f"{site_url}/en/tools/" if is_english else f"{site_url}/tools/",
            })
        items.append({
            "@type": "ListItem",
            "position": len(items) + 1,
            "name": current_label,
            "item": url,
        })
        graph.append({"@type": "BreadcrumbList", "itemListElement": items})

    questions = []
    # Inspect each details block separately. Matching from an unrelated summary
    # to the first later summary followed by a paragraph can otherwise turn a
    # whole page section into a single malformed FAQ question.
    details_pattern = re.compile(r"<details\b[^>]*>(.*?)</details>", re.I | re.S)
    summary_pattern = re.compile(r"<summary\b[^>]*>(.*?)</summary>", re.I | re.S)
    paragraph_pattern = re.compile(r"<p\b[^>]*>(.*?)</p>", re.I | re.S)
    for details_content in details_pattern.findall(text):
        summary_match = summary_pattern.search(details_content)
        answer_match = paragraph_pattern.search(details_content)
        if not summary_match or not answer_match:
            continue
        question_text = plain_text(summary_match.group(1))
        answer_text = plain_text(answer_match.group(1))
        if question_text and answer_text:
            questions.append({
                "@type": "Question",
                "name": question_text,
                "acceptedAnswer": {"@type": "Answer", "text": answer_text},
            })
    if questions and '"@type": "FAQPage"' not in text:
        graph.append({"@type": "FAQPage", "mainEntity": questions})

    if not graph:
        return text
    payload = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    payload = payload.replace("</", "<\\/")
    script = f'<script type="application/ld+json">{payload}</script>'
    return re.sub(r"</head>", script + "</head>", text, count=1, flags=re.I)


def render_nav(css_class="nav", tag="nav"):
    links = []
    for item in CONFIG["navigation_de"]:
        href = html.escape(item["href"], quote=True)
        label = html.escape(item["label"])
        links.append(f'  <a href="{href}">{label}</a>')
    return f'<{tag} class="{css_class}">\n' + "\n".join(links) + f'\n</{tag}>'


def render_guide(relative, guide):
    en = guide["lang"] == "en"
    site = CONFIG["site_url"].rstrip("/")
    url = site + "/" + relative
    pair_url = site + "/" + guide["pair"]
    sections = []
    for heading, points in guide["sections"]:
        items = "".join(f"<li>{html.escape(point)}</li>" for point in points)
        sections.append(f'<section class="guide-section"><h2>{html.escape(heading)}</h2><ul>{items}</ul></section>')
    faq_html = "".join(
        f"<details><summary>{html.escape(question)}</summary><p>{html.escape(answer)}</p></details>"
        for question, answer in guide["faqs"]
    )
    related_html = "".join(
        f'<a href="{html.escape(href, quote=True)}">{html.escape(label)} →</a>'
        for label, href in guide["related"]
    )
    faq_data = [{
        "@type": "Question", "name": question,
        "acceptedAnswer": {"@type": "Answer", "text": answer},
    } for question, answer in guide["faqs"]]
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Article", "@id": f"{url}#article", "headline": guide["h1"], "description": guide["description"], "inLanguage": guide["lang"], "mainEntityOfPage": {"@type": "WebPage", "@id": url}, "author": {"@type": "Organization", "name": "Shift Lion editorial team" if en else "Shift Lion Redaktion"}, "publisher": {"@type": "Organization", "name": "Shift Lion editorial team" if en else "Shift Lion Redaktion", "url": f"{site}/"}, "datePublished": GUIDE_PUBLISHED, "dateModified": GUIDE_REVIEWED},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home" if en else "Startseite", "item": f"{site}/en/" if en else f"{site}/"},
                {"@type": "ListItem", "position": 2, "name": "Guides" if en else "Ratgeber", "item": f"{site}/en/guides/" if en else f"{site}/ratgeber/"},
                {"@type": "ListItem", "position": 3, "name": guide["h1"], "item": url},
            ]},
            {"@type": "FAQPage", "mainEntity": faq_data},
        ],
    }
    json_ld = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    nav = (
        '<a href="/en/">Home</a><a href="/en/tools/">Tools</a><a href="/en/guides/">Guides</a><a href="/' + guide["pair"] + '">DE</a>'
        if en else
        '<a href="/">Startseite</a><a href="/tools/">Tools</a><a href="/ratgeber/">Ratgeber</a><a href="/' + guide["pair"] + '">EN</a>'
    )
    tool_label, tool_href = guide["tool"]
    show_tool_aside = guide.get("tool_aside", True)
    article_grid_attrs = (
        'class="article-grid"'
        if show_tool_aside else
        'class="article-grid" style="grid-template-columns:minmax(0,1fr)"'
    )
    tool_aside = (
        f'<aside><strong>{"Calculate it now" if en else "Direkt ausrechnen"}</strong>'
        f'<p>{"Use the free calculator with your own values." if en else "Nutze den kostenlosen Rechner mit deinen eigenen Werten."}</p>'
        f'<a href="{html.escape(tool_href, quote=True)}">{html.escape(tool_label)} →</a></aside>'
        if show_tool_aside else ""
    )
    return f'''<!doctype html><html lang="{guide["lang"]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(guide["title"])}</title><meta name="description" content="{html.escape(guide["description"], quote=True)}">
<link rel="canonical" href="{url}"><link rel="alternate" hreflang="{guide["lang"]}" href="{url}"><link rel="alternate" hreflang="{"de" if en else "en"}" href="{pair_url}"><link rel="icon" href="/favicon.png"><link rel="stylesheet" href="/guide.css?v=1"><link rel="stylesheet" href="/guide-trust.css?v=1">
<script type="application/ld+json">{json_ld}</script></head><body>
<header class="guide-hero"><nav><a class="guide-logo" href="/{'en/' if en else ''}"><img src="/Shift-Lion-Logo-groß.png" alt="Shift Lion"></a><div>{nav}<a class="nav-cta" href="/download/android/">{"Download app" if en else "App herunterladen"}</a></div></nav><div class="hero-copy"><span>{html.escape(guide["eyebrow"])}</span><h1>{html.escape(guide["h1"])}</h1><p>{html.escape(guide["intro"])}</p><a class="primary" href="{html.escape(tool_href, quote=True)}">{html.escape(tool_label)} →</a></div></header>
<main>{guide_trust_signals(en=en, calculation_guide=True)}<div {article_grid_attrs}><article>{''.join(sections)}</article>{tool_aside}</div>
<section class="guide-faq"><span>{"FAQ" if en else "HÄUFIGE FRAGEN"}</span><h2>{"Questions about this topic" if en else "Fragen zu diesem Thema"}</h2>{faq_html}</section>
<section class="guide-next"><div><h2>{"Continue with Shift Lion" if en else "Mit Shift Lion weiterplanen"}</h2><p>{"Use another calculator or keep your complete rotation in the app." if en else "Nutze den passenden Rechner oder plane deinen vollständigen Rhythmus in der App."}</p><div class="related">{related_html}</div></div><a class="primary" href="/download/android/">{"Download Shift Lion" if en else "Shift Lion herunterladen"}</a></section></main>
<footer><a href="/{'en/' if en else ''}">{"Home" if en else "Startseite"}</a><a href="/{'en/' if en else ''}tools/">{"All tools" if en else "Alle Tools"}</a><a href="/{'en/guides/' if en else 'ratgeber/'}">{"Guides" if en else "Ratgeber"}</a><a href="/{'en/methodology.html' if en else 'methodik.html'}">{"Methodology" if en else "Methodik"}</a><a href="/download/android/">{"Download app" if en else "App herunterladen"}</a></footer></body></html>'''


def render_guide_index(language):
    en = language == "en"
    site = CONFIG["site_url"].rstrip("/")
    relative = "en/guides/" if en else "ratgeber/"
    url = site + "/" + relative

    def category_for(path):
        slug = path.lower()
        if any(term in slug for term in ("nacht", "night", "feiertag", "holiday", "stundenlohn", "hourly-wage", "schichtzulagen", "shift-allowances")):
            return "pay"
        if any(term in slug for term in ("schichtplan", "shift-plan", "shared-days", "gemeinsame-freie")):
            return "planning"
        return "time"

    cards = "".join(
        f'<article data-category="{category_for(path)}" data-search="{html.escape((guide["h1"] + " " + guide["description"] + " " + guide["eyebrow"]).lower(), quote=True)}"><span>{html.escape(guide["eyebrow"])}</span><h2>{html.escape(guide["h1"])}</h2><p>{html.escape(guide["description"])}</p><a href="/{html.escape(path, quote=True)}">{"Read guide" if en else "Ratgeber lesen"} →</a></article>'
        for path, guide in GUIDES.items() if guide["lang"] == language
    )
    data = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": "Shift Lion Guides" if en else "Shift Lion Ratgeber", "url": url},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home" if en else "Startseite", "item": f"{site}/en/" if en else f"{site}/"},
            {"@type": "ListItem", "position": 2, "name": "Guides" if en else "Ratgeber", "item": url},
        ]},
    ]}
    other = f"{site}/ratgeber/" if en else f"{site}/en/guides/"
    json_ld = json.dumps(data, ensure_ascii=False)
    controls = f'''<section class="guide-controls" aria-label="{'Filter guides' if en else 'Ratgeber filtern'}"><label for="guideSearch">{'Search guides' if en else 'Ratgeber durchsuchen'}<input id="guideSearch" type="search" placeholder="{'Search by topic or term' if en else 'Thema oder Begriff eingeben'}" autocomplete="off"></label><div class="guide-filters" role="group" aria-label="{'Categories' if en else 'Kategorien'}"><button type="button" data-filter="all" aria-pressed="true">{'All guides' if en else 'Alle Ratgeber'}</button><button type="button" data-filter="time" aria-pressed="false">{'Working time' if en else 'Arbeitszeit'}</button><button type="button" data-filter="pay" aria-pressed="false">{'Pay & allowances' if en else 'Lohn & Zuschläge'}</button><button type="button" data-filter="planning" aria-pressed="false">{'Shift planning' if en else 'Schichtplanung'}</button></div><p id="guideResultCount" class="guide-result-count" aria-live="polite"></p></section>'''
    if not en:
        controls += '''<section class="guide-daily-life" aria-labelledby="dailyLifeTitle"><span>SCHICHTALLTAG</span><h2 id="dailyLifeTitle">Schichtalltag besser organisieren</h2><div><a href="/fruehschicht-tipps.html">Frühschicht</a><a href="/spaetschicht-tipps.html">Spätschicht</a><a href="/nachtschicht-tipps.html">Nachtschicht</a><a href="/schichtarbeit-familie.html">Familie</a><a href="/schichtarbeit-beziehung.html">Beziehung</a></div></section>'''
    return f'''<!doctype html><html lang="{language}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{"Shift Work Guides and Calculations | Shift Lion" if en else "Ratgeber für Schichtarbeit und Berechnungen | Shift Lion"}</title><meta name="description" content="{"Practical guides for working time, allowances, overtime and shift planning with examples and free calculators." if en else "Praktische Ratgeber zu Arbeitszeit, Zuschlägen, Überstunden und Schichtplanung mit Beispielen und kostenlosen Rechnern."}"><link rel="canonical" href="{url}"><link rel="alternate" hreflang="{language}" href="{url}"><link rel="alternate" hreflang="{"de" if en else "en"}" href="{other}"><link rel="icon" href="/favicon.png"><link rel="stylesheet" href="/guide.css?v=1"><script type="application/ld+json">{json_ld}</script></head><body><header class="guide-hero guide-index-hero"><nav><a class="guide-logo" href="/{'en/' if en else ''}"><img src="/Shift-Lion-Logo-groß.png" alt="Shift Lion"></a><div><a href="/{'en/' if en else ''}">{"Home" if en else "Startseite"}</a><a href="/{'en/' if en else ''}tools/">Tools</a><a href="/{'ratgeber/' if en else 'en/guides/'}">{"DE" if en else "EN"}</a><a class="nav-cta" href="/download/android/">{"Download app" if en else "App herunterladen"}</a></div></nav><div class="hero-copy"><span>{"SHIFT WORK KNOWLEDGE" if en else "WISSEN FÜR SCHICHTARBEIT"}</span><h1>{"Guides for calculations and shift planning" if en else "Ratgeber für Berechnungen und Schichtplanung"}</h1><p>{"Clear explanations, practical examples and the matching free calculator for every topic." if en else "Verständliche Erklärungen, konkrete Beispiele und zu jedem Thema der passende kostenlose Rechner."}</p></div></header><main>{controls}<section class="guide-card-grid">{cards}</section><p class="guide-empty" hidden>{"No matching guide found." if en else "Kein passender Ratgeber gefunden."}</p></main><footer><a href="/{'en/' if en else ''}">{"Home" if en else "Startseite"}</a><a href="/{'en/' if en else ''}tools/">{"All tools" if en else "Alle Tools"}</a><a href="/kontakt.html">{"Contact" if en else "Kontakt"}</a><a href="/download/android/">{"Download app" if en else "App herunterladen"}</a></footer><script src="/guide-index.js?v=1"></script></body></html>'''


EN_SHIFT_GUIDE_DEPTH = {
    "en/fruehschicht-tipps.html": {
        "shift": "early shift", "title": "Early Shift: Hours, Sleep and Daily Routine | Shift Lion",
        "description": "What is an early shift? Typical hours, examples and practical guidance for sleep, meals, family life, shift changes and planning.",
        "h1": "Early shift: hours, sleep and daily routine",
        "times": "Typical examples are 5:00 a.m.–1:00 p.m. (05:00–13:00), 6:00 a.m.–2:00 p.m. (06:00–14:00) or 7:00 a.m.–3:00 p.m. (07:00–15:00). Your actual roster, contract or collective agreement determines the applicable hours.",
        "routine": ["4:45 a.m. (04:45) — wake up, switch on a bright light and drink water", "5:15 a.m. (05:15) — have a small breakfast and take the prepared work bag", "6:00 a.m.–2:00 p.m. (06:00–14:00) — example early shift including the agreed break", "2:30 p.m. (14:30) — main meal and a short recovery period", "4:00 p.m. (16:00) — movement, family time or appointments", "9:00 p.m. (21:00) — quiet evening and sleep preparation"],
        "tools": [("Add early shifts to the online shift planner", "/en/schichtplaner-online.html"), ("Calculate working time and breaks", "/en/working-time-calculator.html"), ("Check the statutory minimum break", "/en/break-calculator.html")],
    },
    "en/spaetschicht-tipps.html": {
        "shift": "late shift", "title": "Late Shift: Hours, Sleep and Daily Routine | Shift Lion",
        "description": "What is a late shift? Typical hours, examples and practical guidance for sleep, meals, family life, shift changes and planning.",
        "h1": "Late shift: hours, sleep and daily routine",
        "times": "Typical examples are 1:00–9:00 p.m. (13:00–21:00), 2:00–10:00 p.m. (14:00–22:00) or 3:00–11:00 p.m. (15:00–23:00). Your actual roster, contract or collective agreement determines the applicable hours.",
        "routine": ["8:00 a.m. (08:00) — get up and have breakfast", "9:00 a.m. (09:00) — exercise, errands or appointments", "11:30 a.m. (11:30) — main meal and preparation", "1:00–9:00 p.m. (13:00–21:00) — example late shift including the agreed break", "9:30 p.m. (21:30) — light meal and wind-down routine", "11:30 p.m. (23:30) — quiet sleep routine"],
        "tools": [("Add late shifts to the online shift planner", "/en/schichtplaner-online.html"), ("Calculate late and other shift allowances", "/en/schichtzulagen-rechner.html"), ("Check rest time during a shift change", "/en/rest-period-calculator.html")],
    },
    "en/nachtschicht-tipps.html": {
        "shift": "night shift", "title": "Night Shift: Hours, Sleep and Daily Routine | Shift Lion",
        "description": "What is a night shift? Typical hours, examples and practical guidance for sleep, meals, family life, shift changes and planning.",
        "h1": "Night shift: hours, sleep and daily routine",
        "times": "Typical examples are 9:00 p.m.–5:00 a.m. (21:00–05:00), 10:00 p.m.–6:00 a.m. (22:00–06:00) or 11:00 p.m.–7:00 a.m. (23:00–07:00). The rules that apply to you determine which hours count as night work and attract a premium.",
        "routine": ["2:30 p.m. (14:30) — get up, seek daylight and have the first meal", "5:00 p.m. (17:00) — family time, exercise or appointments", "8:30 p.m. (20:30) — main meal and preparation", "10:00 p.m.–6:00 a.m. (22:00–06:00) — example night shift including the agreed break", "6:30 a.m. (06:30) — light meal and deliberate wind-down", "7:30 a.m. (07:30) — dark and quiet sleep environment"],
        "tools": [("Add night shifts to the online shift planner", "/en/schichtplaner-online.html"), ("Calculate night hours and night allowance", "/en/night-allowance-calculator.html"), ("Check rest time after the night shift", "/en/rest-period-calculator.html")],
    },
}


def add_english_shift_guide_depth(text, rel):
    item = EN_SHIFT_GUIDE_DEPTH.get(rel.as_posix())
    if not item or 'class="guide-toc"' in text:
        return text
    text = re.sub(r"<title>.*?</title>", f'<title>{html.escape(item["title"])}</title>', text, count=1, flags=re.I | re.S)
    text = re.sub(r'<meta\s+name=["\']description["\'][^>]*>', f'<meta name="description" content="{html.escape(item["description"], quote=True)}">', text, count=1, flags=re.I)
    text = re.sub(r"<h1\b[^>]*>.*?</h1>", f'<h1>{html.escape(item["h1"])}</h1>', text, count=1, flags=re.I | re.S)
    text = re.sub(r"</head>", '<link rel="stylesheet" href="/shift-guide-depth.css?v=1"></head>', text, count=1, flags=re.I)
    shift_name = item["shift"]
    article = "an" if shift_name == "early shift" else "a"
    intro = (
        f'<div class="panel" id="definition"><h2>What is {article} {html.escape(shift_name)}?</h2><p>{article.title()} {html.escape(shift_name)} is a scheduled work period defined by its position in the day. {html.escape(item["times"])}</p></div>'
        '<div class="panel guide-toc"><h2>In this guide</h2><nav aria-label="Contents">'
        '<a href="#definition">Definition &amp; hours</a><a href="#sleep">Sleep &amp; shift changes</a><a href="#meals">Meals</a><a href="#family">Family &amp; daily life</a><a href="#tools">Useful tools</a></nav></div>'
    )
    text = re.sub(r'(<section class="section">)', r'\1' + intro, text, count=1, flags=re.I)
    routine = "".join(f"<li>{html.escape(point)}</li>" for point in item["routine"])
    tools = "".join(f'<a href="{html.escape(href, quote=True)}">{html.escape(label)} →</a>' for label, href in item["tools"])
    depth = (
        '<div class="panel" id="sleep"><h2>Sleep and shift changes</h2><p>Keep sleep times as predictable as the rotation allows. Before a change of shift, compare the end of the previous duty with the next start and protect enough recovery time.</p></div>'
        '<div class="panel" id="meals"><h2>Meals and energy</h2><p>Plan a main meal before work, lighter food during late hours and enough water. Caffeine may help temporarily but should not replace sleep or interfere with recovery afterwards.</p></div>'
        '<div class="panel" id="family"><h2>Family and daily life</h2><p>Share the rotation early, mark reliable free periods and avoid filling every gap. Sleep and recovery time should remain visible to the people planning with you.</p></div>'
        f'<div class="panel"><h2>Example daily routine for {article} {html.escape(shift_name)}</h2><div class="tip"><ul>{routine}</ul></div><p>This is an example. Adjust it to your commute, break arrangements and individual sleep needs.</p></div>'
        f'<div class="panel" id="tools"><h2>Useful tools for this shift</h2><div class="guide-tool-links">{tools}</div></div>'
    )
    return text.replace('</section><section class="cta">', depth + '</section><section class="cta">', 1)


def localize_english_allowance_calculator(text, rel):
    if rel.as_posix() != "en/schichtzulagen-rechner.html":
        return text

    def flexible(old, new):
        nonlocal text
        pattern = re.escape(old).replace(r"\ ", r"\s+")
        text = re.sub(pattern, new, text, flags=re.I)

    replacements = [
        ("Startseite", "Home"), ("Rechner öffnen", "Open calculator"), ("Online-Planer", "Online planner"),
        ("App herunterladen", "Download app"), ("Menü", "Menu"), ("Rechner zurücksetzen", "Reset calculator"),
        ("Kostenlos · flexibel · transparent", "Free · flexible · transparent"),
        ("Schichtzulagen Rechner", "Shift Premium Calculator"),
        ("Berechne kostenlos deinen Grundlohn sowie Nacht-, Spät-, Sonntags- und Feiertagszuschläge anhand deiner eigenen Arbeitszeiten und Zuschlagssätze.", "Estimate base pay plus night, late, Sunday and public-holiday premiums using your own hours and rates. In different countries these payments may be called shift premiums, differentials or allowances."),
        ("Nachtzuschlag", "Night premium"), ("Sonntagszuschlag", "Sunday premium"),
        ("Feiertagszuschlag", "Public-holiday premium"), ("Eigene Sätze", "Custom rates"),
        ("Direkt im Browser", "Runs in your browser"), ("Eigene Zuschlagssätze", "Your own premium rates"),
        ("Unverbindliche Brutto-Schätzung", "Gross estimate — not take-home pay"),
        ("Schichtzulagen online berechnen", "Estimate shift premiums online"),
        ("Gib deinen Stundenlohn, deine Gesamtarbeitszeit und die Stunden mit Zuschlägen ein. Die Prozentsätze kannst du an deinen Arbeits- oder Tarifvertrag anpassen.", "Enter your hourly pay, total hours and premium-eligible hours. Use the percentages from the agreement or policy that applies to you."),
        ("Stundenlohn", "Hourly pay"), ("Gesamte Arbeitsstunden", "Total hours worked"),
        ("Nachtarbeit", "Night work"), ("Nachtstunden", "Night hours"),
        ("Nachtzuschlag in Prozent", "Night premium percentage"), ("Spätschicht", "Late shift"),
        ("Spätschichtstunden", "Late-shift hours"), ("Spätschichtzulage in Prozent", "Late-shift premium percentage"),
        ("Optional, falls dein Arbeits- oder Tarifvertrag eine Spätschichtzulage vorsieht.", "Optional: use this only when your contract, collective agreement or workplace policy provides a late-shift premium."),
        ("Sonntagsarbeit", "Sunday work"), ("Sonntagsstunden", "Sunday hours"),
        ("Sonntagszuschlag in Prozent", "Sunday premium percentage"), ("Feiertagsarbeit", "Public-holiday work"),
        ("Feiertagsstunden", "Public-holiday hours"), ("Feiertagszuschlag in Prozent", "Public-holiday premium percentage"),
        ("Weitere Zulage", "Other premium"), ("Stunden mit weiterer Zulage", "Hours with another premium"),
        ("Weitere Zulage in Prozent", "Other premium percentage"),
        ("Zum Beispiel für eine individuell vereinbarte zusätzliche Zulage.", "For another premium or differential agreed for your role or workplace."),
        ("Feste zusätzliche Zulage", "Additional fixed payment"),
        ("Optional für monatliche oder pauschale Zulagen.", "Optional: add a monthly or flat-rate payment."),
        ("Schichtzulagen berechnen", "Calculate shift premiums"),
        ("Die voreingestellten Prozentsätze sind nur Beispielwerte. Welche Zuschläge tatsächlich gelten, hängt unter anderem von Arbeitsvertrag, Tarifvertrag, Arbeitszeit und individuellen Regelungen ab.", "The preset percentages are examples only. Actual eligibility and rates depend on your country, contract, collective agreement and workplace policy."),
        ("Deine Berechnung", "Your estimate"), ("Grundlohn", "Base pay"),
        ("Spätschichtzulage", "Late-shift premium"), ("Weitere prozentuale Zulage", "Other percentage premium"),
        ("Feste Zulage", "Fixed payment"), ("Zuschläge insgesamt", "Total premiums"),
        ("Brutto inklusive eingegebener Zuschläge", "Gross total including entered premiums"),
        ("Stunden können sich überschneiden. Wenn beispielsweise dieselbe Stunde sowohl als Nacht-, Spät- oder Sonntagsstunde eingetragen wird, werden die jeweiligen eingegebenen Zuschläge berücksichtigt. Ob Zuschläge tatsächlich nebeneinander gezahlt werden, richtet sich nach den für dich geltenden Regelungen.", "Premium hours can overlap. If the same hour is entered as night, late or Sunday work, the calculator includes each entered rate. Whether premiums may be combined depends on the rules that apply to you."),
        ("Wie funktioniert der Shift Premium Calculator?", "How does the shift premium calculator work?"),
        ("Zunächst wird dein Base pay aus Hourly pay und gesamten Arbeitsstunden berechnet.", "The calculator first multiplies hourly pay by total hours to estimate base pay."),
        ("Beispiel:", "Example:"), ("160 Stunden × 20 € Hourly pay = 3.200 € Base pay.", "160 hours × €20 hourly pay = €3,200 base pay."),
        ("Für jede Zuschlagsart multipliziert der Rechner anschließend Hourly pay, entsprechende Stunden und deinen eingegebenen Prozentsatz.", "For each premium, it multiplies hourly pay by eligible hours and the rate you entered."),
        ("Beispiel Night premium:", "Night-premium example:"), ("40 Nachtstunden × 20 € × 25 % = 200 € Night premium.", "40 night hours × €20 × 25% = €200 night premium."),
        ("Häufige Fragen zu Schichtzulagen", "Frequently asked questions about shift premiums"),
        ("Sind die Ergebnisse rechtlich verbindlich?", "Are the results legally binding?"),
        ("Nein. Der Rechner liefert eine unverbindliche mathematische Schätzung anhand deiner Eingaben und ersetzt keine Lohnabrechnung oder Rechtsberatung.", "No. This is a non-binding mathematical estimate based on your entries, not payroll or legal advice."),
        ("Warum kann ich die Prozentsätze selbst ändern?", "Why can I change every percentage?"),
        ("Zuschlagssätze können sich je nach Arbeitsvertrag, Tarifvertrag, Branche und konkreter Arbeitszeit unterscheiden.", "Premium rates vary by country, contract, collective agreement, industry and working time."),
        ("Berechnet der Rechner meinen Nettolohn?", "Does this calculate take-home pay?"),
        ("Nein. Angezeigt wird der Bruttolohn inklusive der eingegebenen Zuschläge. Steuern und Sozialabgaben werden nicht berechnet.", "No. It shows a gross estimate including entered premiums; taxes and social contributions are not calculated."),
        ("Können sich Zuschlagsstunden überschneiden?", "Can premium-eligible hours overlap?"),
        ("Ja. Eingetragene Stunden werden je Kategorie berechnet. Ob mehrere Zuschläge gleichzeitig gezahlt werden, richtet sich nach den für dich geltenden Regelungen.", "Yes. Entered hours are calculated by category, but your applicable rules determine whether several premiums can be paid together."),
        ("Warum gibt es keine festen Zuschlagssätze?", "Why are there no universal premium rates?"),
        ("Schichtzulagen können je nach Arbeitgeber, Tarifvertrag, Arbeitsvertrag, Branche und konkreter Arbeitszeit unterschiedlich sein.", "Shift premiums differ across countries, employers, contracts, collective agreements and industries."),
        ("Deshalb kannst du die Prozentsätze in diesem Rechner selbst eingeben. So lässt sich das Tool beispielsweise mit deinen persönlichen Vertragswerten verwenden, ohne pauschal einen bestimmten Tarif vorauszusetzen.", "That is why every rate is editable: use the values from the agreement or policy relevant to your situation."),
        ("Brutto-Netto-Rechner mit Schichtzulagen?", "Is this a take-home pay calculator?"),
        ("Dieser Rechner konzentriert sich bewusst auf deinen Bruttolohn inklusive der eingegebenen Schichtzulagen.", "No. This calculator intentionally focuses on gross pay including the shift premiums you enter."),
        ("Ein tatsächlicher Nettolohn hängt zusätzlich von zahlreichen persönlichen Faktoren ab. Dazu können beispielsweise Steuermerkmale, Sozialversicherung und die steuerliche Behandlung einzelner Zuschläge gehören.", "Take-home pay depends on jurisdiction, tax status, social contributions and the local tax treatment of each premium."),
        ("Deshalb wird hier kein pauschaler Nettobetrag ausgegeben, der möglicherweise eine falsche Genauigkeit vermittelt.", "The calculator therefore avoids presenting a misleading universal net figure."),
        ("Schichten direkt online planen", "Plan shifts online"),
        ("Wenn du neben deinen Zuschlägen auch deinen Schichtrhythmus berechnen möchtest, kannst du unseren kostenlosen Online-Schichtplaner nutzen.", "Use the online shift planner to map a repeating roster alongside your pay estimate."),
        ("Schichten und Lohn zusammen im Blick", "Keep your roster and pay estimate together"),
        ("Mit Shift Lion kannst du deinen Schichtplan auf Android verwalten und deine voraussichtliche Vergütung anhand deiner Schichten übersichtlicher verfolgen.", "Use Shift Lion on Android to manage your roster and keep an estimate of shift-related pay in view."),
        ("Shift Lion für Android herunterladen", "Download Shift Lion for Android"),
        ("Schichtplanung und Vergütung übersichtlich an einem Ort.", "Shift planning and estimated pay in one place."),
        ("Produkt", "Product"), ("Online-Schichtplaner", "Online shift planner"),
        ("Zuschlagsrechner", "Premium calculator"), ("Kontakt", "Contact"), ("Im Play Store öffnen", "Open in Google Play"),
        ("Std.", "hrs"),
    ]
    for old, new in replacements:
        flexible(old, new)
    flexible("Optional, falls dein Arbeits- oder Tarifvertrag eine Late shiftzulage vorsieht.", "Optional: use this only when your contract, collective agreement or workplace policy provides a late-shift premium.")
    text = text.replace("Late shiftstunden", "Late-shift hours")
    text = text.replace("Late shiftzulage in Prozent", "Late-shift premium percentage")
    text = text.replace("Late shiftzulage", "Late-shift premium")
    text = text.replace("Night premium in Prozent", "Night premium percentage")
    text = text.replace("Sunday premium in Prozent", "Sunday premium percentage")
    text = text.replace("Public-holiday premium in Prozent", "Public-holiday premium percentage")
    text = text.replace("Other premium in Prozent", "Other premium percentage")
    text = text.replace("40 Night hours × 20 € × 25 % = 200 € Night premium.", "40 night hours × €20 × 25% = €200 night premium.")
    text = text.replace("Does this calculate take-home pay?", "Does the calculator estimate take-home pay?")
    text = text.replace('>Rechner</a>', '>Calculator</a>')
    # Text localization must never alter stable public URLs.
    text = text.replace('/Contact.html', '/kontakt.html')
    text = text.replace('"Kostenloser Online-Rechner für Schichtzulagen und Zuschläge."', '"Free online calculator for shift premiums using your own hours and rates."')
    text = text.replace('"de-DE"', '"en-IE"')
    return text


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(STATIC, OUT)
    tool_index_source = (SRC / "tools" / "index.html").read_text(encoding="utf-8")
    tool_count = len(re.findall(r'class="tool-card(?:\s|\")', tool_index_source))

    for source in SRC.rglob("*.html"):
        rel = source.relative_to(SRC)
        if rel.as_posix() in LEGACY_REDIRECT_PAGES:
            continue
        target = OUT / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        text = source.read_text(encoding="utf-8")
        text = text.replace("{{TOOL_COUNT}}", str(tool_count))
        text = add_english_shift_guide_depth(text, rel)
        text = localize_english_allowance_calculator(text, rel)
        text = text.replace("{{NAV_DE}}", render_nav("nav", "nav"))
        text = text.replace("{{NAV_DE_DARK}}", render_nav("nav nav-dark", "div"))
        text = add_guide_navigation(text, rel)
        text = add_legacy_guide_trust(text, rel)
        text = add_seo_metadata(text, rel)
        text = add_tool_article_link(text, rel)
        text = add_planner_positioning(text, rel)
        text = add_structured_data(text, rel)
        text = optimize_content_images(text)
        text = remove_unpublished_legal_links(text)
        text = re.sub(r'/workdays-calculator\.js(?:\?v=\d+)?"', '/workdays-calculator.js?v=9"', text)
        text = re.sub(r'/night-allowance-calculator\.js(?:\?v=\d+)?"', '/night-allowance-calculator.js?v=6"', text)
        text = re.sub(r'/new-calculators\.js(?:\?v=\d+)?"', '/new-calculators.js?v=3"', text)
        text = re.sub(r'/calculator-tools\.css(?:\?v=\d+)?"', '/calculator-tools.css?v=6"', text)
        text = re.sub(r'/tool-hub\.js(?:\?v=\d+)?"', '/tool-hub.js?v=10"', text)
        if source.name in TOOL_PAGES or (
            source.name in {"schichtplaner-online.html", "schichtzulagen-rechner.html"}
            and rel.parts and rel.parts[0] == "en"
        ):
            text = re.sub(
                r"</head>",
                '<link rel="stylesheet" href="/tool-foundation.css?v=11">'
                '<style>html.tool-preparing main{visibility:hidden}</style>'
                '<script>document.documentElement.classList.add("tool-preparing");setTimeout(()=>document.documentElement.classList.remove("tool-preparing"),3000)</script>'
                '</head>',
                text,
                count=1,
                flags=re.I,
            )
            # Some tools contain printable HTML inside JavaScript template
            # strings. Inject at the real page end, never at an inner </body>.
            body_end = text.lower().rfind("</body>")
            if body_end != -1:
                text = (
                    text[:body_end]
                    + '<script src="/tool-foundation.js?v=15"></script>'
                    + text[body_end:]
                )
        target.write_text(text, encoding="utf-8")

    # Keep the generated English homepage stylesheet tied to its own source.
    # This lets the German and English homepages evolve independently.
    english_home = (SRC / "en" / "index.html").read_text(encoding="utf-8")
    style_match = re.search(r"<style>(.*?)</style>", english_home, re.S)
    if style_match:
        (OUT / "en" / "homepage-structure.css").write_text(style_match.group(1), encoding="utf-8")

    for relative, guide in GUIDES.items():
        target = OUT / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render_guide(relative, guide), encoding="utf-8")

    for relative, language in (("ratgeber/index.html", "de"), ("en/guides/index.html", "en")):
        target = OUT / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        index_html = render_guide_index(language).replace(
            "</head>", '<link rel="stylesheet" href="/guide-index.css?v=2"></head>'
        )
        target.write_text(index_html, encoding="utf-8")

    for relative, item in STEP9_TOOLS.items():
        target = OUT / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render_step9_tool(relative, item).replace("/tool-foundation.css?v=3", "/tool-foundation.css?v=11").replace("/tool-foundation.js?v=4", "/tool-foundation.js?v=15"), encoding="utf-8")

    published_trust_pages = list(TRUST_PAGES)
    for relative in published_trust_pages:
        target = OUT / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render_trust_page(relative), encoding="utf-8")

    for relative in REACH_PAGES:
        target = OUT / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render_reach_page(relative), encoding="utf-8")

    # Apply shared metadata and accessibility after every source and generated
    # page has been written, so generated guides and tools stay consistent too.
    for target in OUT.rglob("*.html"):
        page = target.read_text(encoding="utf-8")
        relative = target.relative_to(OUT)
        etappe6 = ETAPPE6_TOOLS.get(relative.as_posix())
        if etappe6:
            family, layout = etappe6
            page = re.sub(
                r"<body([^>]*)>",
                rf'<body\1 data-etappe6="{family}" data-etappe6-layout="{layout}">',
                page,
                count=1,
                flags=re.I,
            )
            page = page.replace(
                "</head>",
                '<link rel="stylesheet" href="/etappe6-tools.css?v=1"></head>',
                1,
            )
            page = inject_before_last(
                page, "</body>", '<script src="/etappe6-tools.js?v=1"></script>'
            )
        etappe7 = ETAPPE7_PAGES.get(relative.as_posix())
        if etappe7:
            page = re.sub(
                r"<body([^>]*)>",
                rf'<body\1 data-etappe7="{etappe7}">',
                page,
                count=1,
                flags=re.I,
            )
            page = page.replace(
                "</head>",
                '<link rel="stylesheet" href="/etappe7-pages.css?v=1"></head>',
                1,
            )
            page = inject_before_last(
                page, "</body>", '<script src="/etappe7-pages.js?v=1"></script>'
            )
        etappe8 = etappe8_family(relative.as_posix())
        if etappe8:
            page = re.sub(
                r"<body([^>]*)>",
                rf'<body\1 data-etappe8="{etappe8}">',
                page,
                count=1,
                flags=re.I,
            )
            page = page.replace(
                "</head>",
                '<link rel="stylesheet" href="/etappe8-en.css?v=1"></head>',
                1,
            )
        if relative.as_posix() in TOOL_GUIDES and 'class="tool-guide"' not in page.lower():
            page = add_tool_guide(page, relative)
        has_json_ld = re.search(
            r'<script\b[^>]*type=["\']application/ld\+json["\']', page, re.I
        )
        has_canonical = re.search(r'<link\s+rel=["\']canonical["\']', page, re.I)
        is_noindex = re.search(
            r'<meta\s+name=["\']robots["\'][^>]*noindex', page, re.I
        )
        if not has_json_ld and has_canonical and not is_noindex:
            page = add_structured_data(page, relative)
        page = add_social_metadata(page, relative)
        page = ensure_english_x_default(page, relative)
        page = fix_english_language_switch(page, relative)
        page = integrate_contact_page(page, relative)
        page = add_topic_path(page, relative)
        page = add_accessibility_foundation(page)
        page = add_analytics_consent(page)
        page = re.sub(r'/new-calculators\.js(?:\?v=\d+)?"', '/new-calculators.js?v=3"', page)
        page = re.sub(r'/new-calculators\.css(?:\?v=\d+)?"', '/new-calculators.css?v=5"', page)
        if relative.as_posix().startswith("en/"):
            page = re.sub(r'en-site\.js(?:\?v=\d+)?', 'en-site.js?v=4', page)
        if relative.as_posix() in {"monats-schichtlohn-rechner.html", "en/monthly-shift-pay-calculator.html"}:
            page = inject_before_last(page, '</body>', '<script src="/german-holidays.js?v=1"></script><script src="/local-holiday-places.js?v=1"></script><script src="/shift-time-core.js?v=4"></script><script src="/sfn-tax-core.js?v=1"></script><script src="/monthly-shift-core.js?v=1"></script><script src="/monthly-shift-pay.js?v=6"></script>')
        target.write_text(page, encoding="utf-8")

    # Sitemap from the same config: no manual sitemap maintenance.
    urls = []
    for item in CONFIG["navigation_de"]:
        if item.get("sitemap"):
            urls.append(item["href"])
    urls.extend(CONFIG.get("extra_sitemap", []))
    urls.extend("/" + relative for relative in GUIDES)
    urls.extend(["/ratgeber/", "/en/guides/"])
    urls.extend("/" + relative for relative in STEP9_TOOLS)
    urls.extend("/" + relative for relative in published_trust_pages)
    urls.extend("/" + relative for relative in REACH_PAGES)

    base = CONFIG["site_url"].rstrip("/")
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    seen = set()
    for path in urls:
        if path in seen:
            continue
        seen.add(path)
        url = base + (path if path.startswith("/") else "/" + path)
        if path == "/":
            url = base + "/"
        lines += ["", "  <url>", f"    <loc>{html.escape(url)}</loc>", "  </url>"]
    lines += ["", "</urlset>", ""]
    (OUT / "sitemap.xml").write_text("\n".join(lines), encoding="utf-8")

    validate_internal_links()
    validate_seo_foundation()

    print(f"Build fertig: {OUT}")
    print(f"Seiten in Sitemap: {len(seen)}")

if __name__ == "__main__":
    build()
