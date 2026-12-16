# Etappe 8 – Englische Website

## Inventur und Sprachpaare

- Deutsche Sitemap-URLs: **46**
- Englische Sitemap-URLs vor Etappe 8: **42**
- Englische Sitemap-URLs nach Etappe 8: **44**
- Rechnerpaare: **15 von 15**
- Neu erstellt: `/en/shift-calendar-2027.html` und `/en/contact.html`
- Dokumentierte rechtliche Lücken: englische Gegenstücke für `/konto-loeschen.html` und `/nutzungsbedingungen.html`

Die fehlenden Rechtstexte wurden nicht ohne juristisch freigegebene Übersetzung erzeugt. Die vorhandenen englischen Seiten `privacy.html` und `legal-notice.html` wurden ausschließlich gestalterisch angepasst.

## Umsetzung

- Die englische Startseite verwendet nun Header, Hero, Smartphone-Präsentation, Lichtschein, Ergebnis-Karte, App-Bereich und Footer des deutschen Designsystems.
- Die drei Startseiten-Tools **Shared Days Off**, **Shift Allowances** und **Shift Planner** verwenden dieselben Core-Module wie die deutsche Startseite. Eingaben bleiben beim Tabwechsel in `sessionStorage` erhalten.
- Die englische Tools-Übersicht zeigt alle 15 Tools direkt in einem kompakten responsiven Raster; Suche und Kategorien berücksichtigen alle Karten.
- Der neue 2027-Kalender lokalisiert Monate, Wochentage, Schichtbezeichnungen und UI. Deutsche Feiertage werden ausdrücklich als deutschlandbezogen gekennzeichnet.
- Alle englischen Rechner, Guides, App-, Informations- und Rechtsseiten laden das gemeinsame Etappe-8-Design.
- Sprachpaare besitzen englische/deutsche Hreflang-Ziele und `x-default`; vorhandene DE-Schalter führen auf das jeweilige deutsche Gegenstück.

## Tests

- Rechner-Parität: **45 Fälle** (3 je Tool), jeweils über gemeinsam verwendete Fachmodule
- Vollständige bestehende Testsuite: siehe Testlauf im Branch
- Responsive Breiten: 320, 360, 390, 430, 768, 1366 und 1920 px
- Geprüfte englische Seiten: **44**
- Responsive Seiten-/Breitenkombinationen: **308**
- Vorschauen: **18** Dateien in `docs/etappe-8-previews/`
- Toolsuche: Suchbegriff „night shift“ filtert alle 15 Karten korrekt

## SEO/GEO und deutsche Website

- Bestehende englische Meta-Titel, Beschreibungen, Keywords, Überschriften, FAQ, Formeln und Quellen blieben erhalten; neue Inhalte wurden nur für Kalender und Kontakt ergänzt.
- Canonical, Hreflang, Open Graph, strukturierte Daten, Analytics und Cookie-Einwilligung bleiben aktiv.
- Die Schutztests für Etappe 6 und 7 bestehen weiterhin; deutsche redaktionelle Inhalte und Rechnerlogik wurden nicht verändert.

## Veröffentlichung

Etappe 8 ist lokal vorbereitet und geprüft. Sie wurde gemäß Auftrag **nicht veröffentlicht**.
