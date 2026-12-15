# Etappe 5 – Schichtvergleich

Status: umgesetzt, automatisiert geprüft und zur Veröffentlichung freigegeben.

## Umsetzung

- Deutsche Seite `/schichten-vergleichen.html` im Designsystem der Startseite modernisiert.
- Person A und B mit unabhängigen Startdaten und beliebig anpassbaren Rhythmen erhalten.
- Monatsansicht mit Montag als Wochenbeginn, Heute-Markierung und gemeinsamen freien Tagen ergänzt.
- Wochenansicht für Desktop als Vergleichstabelle und mobil als vertikale Tagesliste umgesetzt.
- Dynamische Kennzahlen für gemeinsame freie Tage, den nächsten gemeinsamen freien Tag ab heute und gemeinsame freie Wochenenden ergänzt.
- Beispieldaten, Tab-/Ansichtswechsel, Kopieren, Drucken/PDF und App-Verweis erhalten.
- Übergabe der Startseiten-Demo über `sessionStorage` erhalten; keine Eingaben in URLs oder Analytics.
- Englische Seite funktional unverändert gelassen; sie verwendet weiterhin ihre bestehende Darstellung und dieselbe Core-Logik.

## Geänderte Quelldateien

- `src/pages/schichten-vergleichen.html`
- `src/pages/en/compare-shifts.html` (nur Core vor Hauptskript)
- `static/compare-shifts-core.js`
- `static/compare-shifts.js`
- `static/compare-shifts.css`
- `static/homepage-tools.js`
- `static/tool-foundation.js`
- `build.py`
- `tests/etappe5-compare.test.js`
- `tests/result-cta.test.js`

Die entsprechenden Dateien unter `hosting/` werden durch `python build.py` erzeugt.

## Prüfungen

- `node --check` für Core und UI-Skript: erfolgreich.
- `node --test tests/*.test.js`: 16 von 16 Tests erfolgreich.
- DST-, Monats-, Jahres- und Schaltjahrgrenzen: erfolgreich.
- Gleiche, gegensätzliche, versetzte und unterschiedlich lange Rhythmen: erfolgreich.
- Nächster gemeinsamer freier Tag liegt nicht vor dem aktuellen Tag: erfolgreich.
- Build: 88 Sitemap-Seiten erfolgreich erzeugt.
- `git diff --check`: erfolgreich.
- SEO/GEO-Vergleich gegen den veröffentlichten Stand: Title, Description, Canonical, Hreflang und JSON-LD unverändert.

## Noch offene visuelle Abnahme

Die vorgesehenen Headless-Läufe für Monat/Woche auf Desktop und 360 px wurden gestartet, aber die lokal installierten Browser erzeugten trotz Exit-Code 0 keine Screenshot-Dateien. Deshalb bleiben die vier Vergleichsscreenshots und die abschließende manuelle Sichtprüfung als dokumentierte Abweichung offen. Die Veröffentlichung wurde anschließend ausdrücklich freigegeben.
