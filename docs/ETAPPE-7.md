# Etappe 7 – Prüfprotokoll

## Umfang

- Deutsche URLs laut Sitemap: **46**
- In Etappe 7 modernisierte Seiten: **29**
- Bereits in Etappe 1–6 modernisierte Seiten: **17**
- Seitenfamilien: Ratgeberübersicht, 19 Ratgeberartikel, 3 App-/Funktionsseiten sowie 6 Informations- und Rechtsseiten
- Englische Seiten, Startseite, Tools-Übersicht und Rechnerseiten: **unverändert**

## Umsetzung

- Das gemeinsame Etappe-7-Design wird ausschließlich für die 29 ermittelten Seiten über `data-etappe7` aktiviert.
- Gemeinsame Farben, Typografie, Abstände, Karten, Tabellen, Hinweisboxen, FAQ, Buttons, Header und Footer sind in `static/etappe7-pages.css` gebündelt.
- Kleine dekorative Linienicons werden ohne externe Abhängigkeit aus `static/etappe7-pages.js` ergänzt.
- Die Ratgeberübersicht zeigt alle neun Ratgeber direkt; Suche und vier Kategorien bleiben erhalten.
- Die App-Seiten nutzen ihre vorhandenen echten Bilder und Downloadlinks.

## SEO-/GEO-Schutz

Ein automatisierter Vergleich mit Commit `a6f73c8` prüft alle 29 Seiten auf:

- sichtbaren redaktionellen Text und Reihenfolge
- H1–H6 und Überschriftenhierarchie
- interne und externe Links einschließlich Linktexten
- Meta-Titel und Meta-Beschreibung
- Canonical und Hreflang
- Open-Graph- und Twitter-Daten
- strukturierte Daten

Ergebnis: **29 von 29 Seiten ohne inhaltliche Abweichung**. Sitemap und `robots.txt` sind unverändert.

## Responsive und funktionale Prüfung

- Geprüfte Breiten: 320, 360, 390, 430, 768, 1366 und 1920 px
- Prüfungen: **203** Seiten-/Breitenkombinationen
- Horizontaler Überlauf: **0**
- Zu kleine mobile Formulareingaben: **0**
- Fehlende H1 oder nicht geladenes Etappe-7-Stylesheet: **0**
- Ratgebersuche: erfolgreich; Suchbegriff „Nacht“ reduziert 9 Karten auf 4 Treffer
- Desktop-/Mobile-Vorschauen: **18** Dateien in `docs/etappe-7-previews/`

## Geänderte Dateien

- `build.py`
- `static/etappe7-pages.css`
- `static/etappe7-pages.js`
- generierte Pendants unter `hosting/`
- 29 generierte deutsche HTML-Seiten
- `tests/etappe7-content-protection.test.js`
- `scripts/capture-etappe7-previews.js`
- dieses Prüfprotokoll und die Vorschaubilder

## Verbleibende Punkte

- Keine bekannten funktionalen oder responsiven Fehler.
- Die Modernisierung ist lokal geprüft, aber gemäß Auftrag **nicht veröffentlicht**.
