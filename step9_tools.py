import html


TOOLS = {
    "monats-schichtlohn-rechner.html": ("monthly-pay", "Schichtlohn berechnen: Monatsrechner", "Berechne Grundlohn und Zuschläge für Früh-, Spät-, Nacht-, Sonn- und Feiertagsschichten.", "en/monthly-shift-pay-calculator.html"),
    "pausenrechner.html": ("break", "Arbeitspause berechnen: Pausenrechner", "Ermittle die gesetzliche Mindestpause nach der eingegebenen Arbeitszeit.", "en/break-calculator.html"),
    "sonntagszuschlag-rechner.html": ("sunday", "Sonntagszuschlag-Rechner", "Berechne Grundlohn, individuellen Sonntagszuschlag und Bruttosumme.", "en/sunday-allowance-calculator.html"),
    "ruhezeit-rechner.html": ("rest", "Ruhezeit zwischen Schichten berechnen", "Prüfe den zeitlichen Abstand zwischen zwei Schichten und vergleiche ihn mit elf Stunden.", "en/rest-period-calculator.html"),
    "urlaubsanspruch-rechner.html": ("leave", "Urlaub bei Schichtarbeit berechnen", "Rechne einen Jahresurlaubsanspruch auf Teilzeit- oder Schichtarbeitstage um.", "en/leave-entitlement-calculator.html"),
    "en/monthly-shift-pay-calculator.html": ("monthly-pay", "Shift Pay Calculator: Monthly Estimate", "Estimate base pay and premiums for early, late, night, Sunday and public-holiday shifts.", "monats-schichtlohn-rechner.html"),
    "en/break-calculator.html": ("break", "Work Break Calculator", "Estimate the statutory minimum break under the German Working Time Act.", "pausenrechner.html"),
    "en/sunday-allowance-calculator.html": ("sunday", "Sunday Allowance Calculator", "Calculate base pay, your individual Sunday allowance and gross total.", "sonntagszuschlag-rechner.html"),
    "en/rest-period-calculator.html": ("rest", "Rest Period Calculator Between Shifts", "Check the time between two shifts against the general eleven-hour rule in Germany.", "ruhezeit-rechner.html"),
    "en/leave-entitlement-calculator.html": ("leave", "Annual Leave Calculator for Shift Work", "Convert annual leave to your part-time or shift-work schedule.", "urlaubsanspruch-rechner.html"),
}


def field(identifier, label, value, kind="number", step="0.25", minimum="0"):
    # Older field declarations passed the numeric step as the fourth argument.
    # Normalize those declarations instead of emitting invalid input types such
    # as type="0.25".
    if kind not in {"number", "date", "time", "datetime-local"}:
        step = kind
        kind = "number"
    attrs = f'type="{kind}" value="{value}"'
    if kind == "number":
        attrs += f' min="{minimum}" step="{step}"'
    return f'<div class="field"><label for="{identifier}">{html.escape(label)}</label><input id="{identifier}" {attrs}></div>'


def form(kind, en):
    if kind == "monthly-pay":
        labels = (("wage", "Hourly wage (€)", "20", ".01"), ("paid", "Total paid hours", "160", ".25"), ("late", "Late-premium hours", "40", ".25"), ("lateRate", "Late allowance (%)", "10", ".1"), ("night", "Night-premium hours", "40", ".25"), ("nightRate", "Night allowance (%)", "25", ".1"), ("sunday", "Sunday-premium hours", "8", ".25"), ("sundayRate", "Sunday allowance (%)", "50", ".1"), ("holiday", "Public-holiday premium hours", "0", ".25"), ("holidayRate", "Public holiday premium (%)", "100", ".1")) if en else (("wage", "Stundenlohn (€)", "20", ".01"), ("paid", "Bezahlte Stunden gesamt", "160", ".25"), ("late", "Spätzuschlagsstunden", "40", ".25"), ("lateRate", "Spätzuschlag (%)", "10", ".1"), ("night", "Nachtzuschlagsstunden", "40", ".25"), ("nightRate", "Nachtzuschlag (%)", "25", ".1"), ("sunday", "Sonntagszuschlagsstunden", "8", ".25"), ("sundayRate", "Sonntagszuschlag (%)", "50", ".1"), ("holiday", "Feiertagszuschlagsstunden", "0", ".25"), ("holidayRate", "Feiertagszuschlag (%)", "100", ".1"))
        return "".join(field(*item) for item in labels)
    if kind == "break":
        return field("hours", "Working time excluding breaks (hours)" if en else "Arbeitszeit ohne Pausen (Stunden)", "8", "0.25")
    if kind == "sunday":
        labels = (("shiftDate", "Shift date", "2026-12-06", "date"), ("shiftStart", "Shift starts", "08:00", "time"), ("shiftEnd", "Shift ends", "16:00", "time"), ("breakStart", "Unpaid break starts", "12:00", "time"), ("breakMinutes", "Unpaid break (minutes)", "30", "number"), ("wage", "Hourly wage (€)", "20", "number"), ("rate", "Sunday allowance (%)", "50", "number"), ("nightRate", "Optional night allowance (%)", "0", "number"), ("nightStart", "Night period starts", "22:00", "time"), ("nightEnd", "Night period ends", "06:00", "time")) if en else (("shiftDate", "Schichtdatum", "2026-12-06", "date"), ("shiftStart", "Schichtbeginn", "08:00", "time"), ("shiftEnd", "Schichtende", "16:00", "time"), ("breakStart", "Unbezahlte Pause beginnt", "12:00", "time"), ("breakMinutes", "Unbezahlte Pause (Minuten)", "30", "number"), ("wage", "Stundenlohn (€)", "20", "number"), ("rate", "Sonntagszuschlag (%)", "50", "number"), ("nightRate", "Optionaler Nachtzuschlag (%)", "0", "number"), ("nightStart", "Nachtzeit beginnt", "22:00", "time"), ("nightEnd", "Nachtzeit endet", "06:00", "time"))
        return "".join(field(*item) for item in labels)
    if kind == "rest":
        return field("shiftEnd", "Previous shift ends" if en else "Vorherige Schicht endet", "2026-09-22T22:00", "datetime-local") + field("nextStart", "Next shift starts" if en else "Nächste Schicht beginnt", "2026-09-23T09:00", "datetime-local")
    labels = (("fullLeave", "Annual leave at reference schedule", "30", "0.5"), ("referenceDays", "Reference workdays per week", "5", "0.5"), ("actualDays", "Your workdays per week", "3", "0.5"), ("months", "Full months employed this year", "12", "1")) if en else (("fullLeave", "Jahresurlaub im Referenzmodell", "30", "0.5"), ("referenceDays", "Arbeitstage pro Woche im Referenzmodell", "5", "0.5"), ("actualDays", "Deine Arbeitstage pro Woche", "3", "0.5"), ("months", "Volle Beschäftigungsmonate im Jahr", "12", "1"))
    return "".join(field(*item) for item in labels)


def result_rows(kind, en):
    labels = {
        "monthly-pay": (("hoursResult", "Total hours" if en else "Stunden gesamt"), ("baseResult", "Base pay" if en else "Grundlohn"), ("allowanceResult", "Allowances" if en else "Zuschläge"), ("totalResult", "Gross total" if en else "Gesamt brutto")),
        "break": (("breakResult", "Minimum break" if en else "Mindestpause"), ("splitResult", "Possible split" if en else "Mögliche Aufteilung"), ("netResult", "Attendance incl. break" if en else "Anwesenheit inkl. Pause")),
        "sunday": (("paidHoursResult", "Paid shift hours" if en else "Bezahlte Schichtstunden"), ("sundayHoursResult", "Eligible Sunday hours" if en else "Zuschlagsfähige Sonntagsstunden"), ("nightHoursResult", "Eligible night hours" if en else "Zuschlagsfähige Nachtstunden"), ("baseResult", "Base pay" if en else "Grundlohn"), ("allowanceResult", "Sunday allowance" if en else "Sonntagszuschlag"), ("nightAllowanceResult", "Night allowance" if en else "Nachtzuschlag"), ("totalResult", "Gross total" if en else "Gesamt brutto")),
        "rest": (("restResult", "Rest period" if en else "Ruhezeit"), ("differenceResult", "Compared with 11 hours" if en else "Vergleich mit 11 Stunden"), ("statusResult", "Assessment" if en else "Einordnung")),
        "leave": (("annualResult", "Converted annual leave" if en else "Umgerechneter Jahresurlaub"), ("partialResult", "For entered months" if en else "Für eingegebene Monate"), ("weeksResult", "Equivalent weeks off" if en else "Entspricht freien Wochen")),
    }[kind]
    primary_result = {
        "monthly-pay": "totalResult",
        "break": "breakResult",
        "sunday": "totalResult",
        "rest": "restResult",
        "leave": "partialResult",
    }[kind]
    return "".join(f'<div class="metric{" metric-highlight" if identifier == primary_result else ""}"><span>{label}</span><strong id="{identifier}">–</strong></div>' for identifier, label in labels)


def render(path, item):
    kind, title, description, pair = item
    en = path.startswith("en/")
    lang = "en" if en else "de"
    home = "/en/" if en else "/"
    tools = "/en/tools/" if en else "/tools/"
    calculate = "Calculate result" if en else "Ergebnis berechnen"
    source = "German Working Time Act, sections 4 and 5" if en else "Arbeitszeitgesetz § 4 und § 5"
    source_url = "https://www.gesetze-im-internet.de/arbzg/BJNR117100994.html"
    legal = "This calculator provides general guidance for Germany. Collective agreements, employment contracts, sector rules and individual circumstances may differ." if en else "Der Rechner bietet eine allgemeine Orientierung für Deutschland. Tarifvertrag, Arbeitsvertrag, Branchenregeln und der Einzelfall können abweichen."
    calculation_detail = "" if kind in {"break", "rest"} else (" Enter your actual contractual rates where applicable." if en else " Trage bei Zuschlägen deine tatsächlich vereinbarten Sätze ein.")
    if kind == "sunday":
        source = "German Working Time Act, sections 9 to 11" if en else "Arbeitszeitgesetz § 9 bis § 11"
        source_url = "https://www.gesetze-im-internet.de/arbzg/BJNR117100994.html"
    if kind == "leave":
        source = "German Federal Leave Act, sections 3 and 5" if en else "Bundesurlaubsgesetz § 3 und § 5"
        source_url = "https://www.gesetze-im-internet.de/burlg/"
    return f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)} | Shift Lion</title><meta name="description" content="{html.escape(description, quote=True)}"><link rel="canonical" href="https://shiftlion.app/{path}"><link rel="alternate" hreflang="{lang}" href="https://shiftlion.app/{path}"><link rel="alternate" hreflang="{'de' if en else 'en'}" href="https://shiftlion.app/{pair}"><link rel="icon" href="/favicon.png"><link rel="stylesheet" href="/calculator-tools.css?v=6"><link rel="stylesheet" href="/new-calculators.css?v=1"><link rel="stylesheet" href="/tool-foundation.css?v=3"></head><body data-calculator="{kind}"><header class="hero"><div class="topbar"><a href="{home}"><img class="logo" src="/Shift-Lion-Logo-groß.png" alt="Shift Lion"></a></div><div class="eyebrow">{"Free shift-work calculator" if en else "Kostenloser Rechner für Schichtarbeit"}</div><h1>{html.escape(title)}</h1><p>{html.escape(description)}</p></header><main class="layout"><section class="calculator"><h2>{"Enter your details" if en else "Deine Angaben"}</h2><div class="settings">{form(kind, en)}</div><p class="calculator-error" id="newCalculatorError" role="alert"></p><button id="calculate" class="button primary" type="button">{calculate}</button><div class="summary">{result_rows(kind, en)}</div><p id="formula" class="calculation-note" aria-live="polite"></p><p class="hint">{html.escape(legal)} <a href="{source_url}" target="_blank" rel="noopener">{html.escape(source)} ↗</a></p></section><section class="info-card"><h2>{"How the result is calculated" if en else "So wird das Ergebnis berechnet"}</h2><p>{html.escape(description + calculation_detail)}</p></section><section class="app-cta"><div><h2>{"Keep the complete month in view." if en else "Den ganzen Monat im Blick behalten."}</h2><p>{"Plan shifts, days off and appointments together in Shift Lion." if en else "Plane Schichten, freie Tage und Termine gemeinsam mit Shift Lion."}</p></div><a href="/download/android/">{"Download Shift Lion" if en else "Shift Lion herunterladen"}</a></section></main><script src="/shift-time-core.js?v=1"></script><script src="/new-calculators.js?v=2"></script><script src="/tool-foundation.js?v=4"></script></body></html>'''
