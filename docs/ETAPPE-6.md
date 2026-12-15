# Etappe 6 – Modernisierung der übrigen 13 Tools

Status: lokal umgesetzt und geprüft. Nicht veröffentlicht.

## Umfang

### Lohn und Zuschläge

- Nachtzuschlag-Rechner
- Feiertagszuschlag-Rechner
- Sonntagszuschlag-Rechner
- Überstunden-Rechner
- Stundenlohn-Rechner
- Monats-Schichtlohnrechner

### Arbeitszeit und Urlaub

- Arbeitszeitrechner
- Arbeitstage-Rechner
- Pausenrechner
- Ruhezeitrechner
- Urlaubsanspruch-Rechner

### Planung und Kalender

- Online-Schichtplaner
- Schichtkalender 2027

## Technische Umsetzung

- Zentrales, ausschließlich auf den 13 deutschen Zielseiten geladenes Designsystem: `static/etappe6-tools.css`.
- Kleine gemeinsame Layout-Ergänzung für Ergebnisbereich, Ergebnisaktionen und App-Empfehlung: `static/etappe6-tools.js`.
- Seitengruppen und Layoutvarianten werden zentral in `build.py` zugewiesen.
- Englische Seiten laden weder Etappe-6-CSS noch Etappe-6-JavaScript.
- Berechnungsdateien, Formeln, Standardwerte, Validierungen, Analytics und Cookie-Funktionen wurden nicht verändert.
- Die bestehende `sessionStorage`-Übergabe vom Startseiten-Planer zum Online-Schichtplaner bleibt erhalten.
- Der Schichtkalender bleibt ausdrücklich auf 2027 ausgerichtet.

## Designsystem

- Dunkelblauer Titelbereich mit goldenen Akzenten.
- Helle Arbeitsfläche und weiße Karten mit einheitlichen Radien und Rahmen.
- Zweispaltige Eingabe-/Ergebnisdarstellung für kompakte Rechner.
- Breites Layout für Arbeitszeit-, Arbeitstage- und Kalenderwerkzeuge.
- Dunkelblau-goldene Hervorhebung der vorhandenen Hauptergebnisse.
- Einheitliche Statusfarben für Erfolg, Hinweis und Fehler, jeweils weiterhin mit Text.
- Einheitliche kompakte App-Empfehlungen und bestehende Downloadziele.
- Eingabefelder mit mindestens 16 px Schriftgröße und ausreichend großen Touch-Flächen.
- Gemeinsame Schichtfarben für Früh, Spät, Nacht und Frei.

## Automatisierte Prüfungen

- Gesamtbestand: 70 Tests erfolgreich.
- Etappe-6-Matrix: exakt 39 reproduzierbare Rechenfälle, drei pro Tool.
- Enthalten sind Nullwerte, Dezimalwerte, Nacht-/Tageswechsel, Pausen, Monats- und Jahreswechsel, Schaltjahr, Zuschläge, Ruhezeit, Urlaub und lange Kalenderfolgen.
- SEO-/GEO-Schutz: 13 von 13 Seiten unverändert bei Überschriften, Meta-Titel, Meta-Beschreibung, Canonical, Hreflang, JSON-LD, FAQ, Hinweisen und Erklärungstexten.
- Englische Tool-Seiten: keine Etappe-6-Einbindung.
- Build: 88 Sitemap-Seiten erfolgreich.
- `git diff --check`: erfolgreich.

## Vorschauen und Responsive Audit

- 13 Desktop-Vorschauen unter `docs/etappe-6-previews/`.
- 13 Mobile-Vorschauen bei 390 px unter `docs/etappe-6-previews/`.
- Automatischer Audit: 26 von 26 Ansichten ohne horizontalen Seitenüberlauf.
- Mobile Eingabefelder: 26 von 26 Ansichten ohne Schriftgrößen unter 16 px.
- Auditdaten: `docs/etappe-6-previews/audit.json`.

## Geänderte beziehungsweise neue Dateien

- `build.py`
- `static/etappe6-tools.css`
- `static/etappe6-tools.js`
- `scripts/capture-etappe6-previews.js`
- `tests/etappe6-calculation-matrix.test.js`
- `tests/etappe6-content-protection.test.js`
- erzeugte Zielseiten und Assets unter `hosting/`
- diese Dokumentation und 26 lokale Vorschauen

## Verbleibende Punkte

- Keine bekannten fachlichen oder technischen Fehler in den automatisierten Prüfungen.
- Vor einer Veröffentlichung empfiehlt sich eine kurze manuelle Klickprüfung von PDF, Drucken und Zwischenablage in einem normalen Browser, da Browser-Dialoge im automatischen Headless-Lauf nicht vollständig sichtbar sind.
- Etappe 6 wurde nicht deployed und nicht auf die Produktionsdomain veröffentlicht.
