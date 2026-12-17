# Etappe 9 – Abschlussprüfung

## Ergebnis

Der korrigierte Projektstand ist technisch veröffentlichungsbereit. Es bestehen keine kritischen oder hohen offenen Fehler. Die Korrekturen wurden **nicht veröffentlicht**.

## Bestand

- Sitemap: **90 kanonische URLs**
- Deutsch: **46 Seiten**
- Englisch: **44 Seiten**
- Rechner/Planer: **15 je Sprache**
- Ratgeberartikel: **19 je Sprache**, zusätzlich je eine Ratgeberübersicht
- Neu gegenüber dem Vergleichsstand `bd7b385`: englischer Schichtkalender 2027 und englische Kontaktseite
- Bewusst fehlende Sprachgegenstücke: `/konto-loeschen.html` und `/nutzungsbedingungen.html`; keine ungeprüften Übersetzungen von Rechtstexten erzeugt
- Nicht erreichbare oder doppelte Sitemap-Seiten: **0**
- Zur Laufzeit nicht intern verlinkte Sitemap-Seiten: **0**
- Kanonische URL-Liste: `docs/etappe-9/canonical-urls.txt`

## Behobene Fehler

1. **Kritisch:** Der Build injizierte Etappe-6-JavaScript in ein Druck-HTML-Template des deutschen Online-Schichtplaners. Das erzeugte ausgeliefertes JavaScript mit `SyntaxError`. Die Injektion verwendet jetzt den letzten echten `</body>`-Tag.
2. **Hoch:** Vorhandene Erklär-, Beispiel- und FAQ-Blöcke beim deutschen Schichtvergleich und Schichtzulagenrechner wurden wegen einer zu allgemeinen `<details>`-Prüfung nicht erzeugt. Die Prüfung erkennt jetzt gezielt `.tool-guide`; die vorhandenen Texte sind wiederhergestellt.
3. **Hoch:** Der englische Online-Schichtplaner duplizierte Kalenderlogik und lud nicht das deutsche Kernmodul. Beide Sprachversionen verwenden jetzt `shift-planner-core.js`.
4. **Mittel:** jsPDF blockierte den ersten Seitenaufbau. Das fest versionierte Modul wird erst beim PDF-Klick geladen.
5. **Mittel:** Mobile Überläufe der deutschen Startseiten-Tabs bei 320/360 px wurden beseitigt.
6. **Mittel:** Zu kleine mobile Formularschriften und fehlende zugängliche Namen dynamischer Rhythmus-/Arbeitszeitfelder wurden korrigiert.
7. **Mittel:** Nacht-Schichtmarkierungen und Methodikhinweis im Planer erhielten ausreichenden Kontrast.
8. **Niedrig:** Fehlendes Favicon im Schichtvergleich ergänzt.
9. **Niedrig:** Fehlerhafte Google-Play-Entwickler-URL auf der englischen Kontaktseite korrigiert.
10. **Performance:** Ein unnötiger nachträglicher Übersetzungslauf auf dem bereits englischen Online-Planer wurde entfernt.

## Automatisierte Prüfungen

- Gesamte Node-Testsuite: **153 bestanden, 0 fehlgeschlagen**
- Zweisprachige Werkzeugmatrix: **90/90 bestanden** – 15 Tools × 2 Sprachen × 3 Fälle
- Browseraudit: **720/720 bestanden** – 90 Seiten × 8 Breiten
- Breiten: 320, 360, 390, 430, 768, 1366, 1440 und 1920 px
- JavaScript-Ausnahmen: **0**
- Fehlgeschlagene interne HTTP-Anfragen: **0**
- Horizontale Überläufe: **0**
- Doppelte DOM-IDs: **0**
- Unbeschriftete sichtbare Formfelder: **0**
- Laufzeit-Waisen: **0**
- Statischer SEO-/Linkaudit: **0 Fehler**
- JSON-LD-Syntaxfehler: **0**
- Interne defekte Links oder Assets: **0**

## SEO- und GEO-Schutz

- Vergleichsbasis vor der Modernisierung: `bd7b385`
- Gemeinsame verglichene URLs: **88**
- Entfernte URLs: **0**
- Meta-Description-Änderungen gegenüber der Basis: **0**
- Canonical-Verluste oder -Abweichungen: **0**
- FAQ-/JSON-LD-Verluste nach Korrektur: **0**
- Die Änderungen an Titel-/Überschriftenstrukturen entsprechen den freigegebenen Etappen; verlorene vorhandene Tool-Guides wurden wiederhergestellt.
- Direkte Antworten, Formeln, Beispiele, Einschränkungen, Methodik, Quellen und FAQ bleiben im ausgelieferten HTML vorhanden.

## Sitemap, Indexierbarkeit und Weiterleitungen

- `sitemap.xml`: 90 eindeutige indexierbare Canonicals, keine Noindex-, Test-, Vorschau- oder Weiterleitungs-URLs
- `robots.txt`: vorhandene Regeln unverändert; keine unbeabsichtigte Sperre
- HTTP → HTTPS: 301
- `www` → kanonische Domain: 301
- `/en/index.html` → `/en/`: 301
- Keine erkannte Weiterleitungsschleife
- Tatsächliche Google-Indexierung wurde nicht bestätigt, da keine Search-Console-Daten vorlagen.

## Links und Downloads

- Sämtliche internen Links und alle 15 Toolziele sind im lokalen Release-Build erreichbar.
- Google-Play-Appziel bestätigt: Paket `com.masterinpocket.shiftmaestro`.
- Externe Prüfung: 10 Ziele erreichbar; BAuA und CDC antworteten auf automatisierte Prüfungen mit HTTP 403 und werden als Zugriffsbeschränkung dokumentiert, nicht als inhaltlich defekt.

## Analytics und Datenschutz

- Test mit blockierten Google-Endpunkten, damit keine Produktionsstatistik verfälscht wird.
- Vor Einwilligung: kein Google-Tag.
- Ablehnung: kein Google-Tag, Status `denied`.
- Zustimmung: Tag und Consent-Update aktiv.
- Widerruf: Status wieder `denied`.
- Ereignisse geprüft: `calculator_result_view`, `calculator_use`, `play_store_click`.
- Keine Lohnwerte, Arbeitszeiten oder individuelle Ergebnisse in Ereignisparametern; Testmarker `12345.67` wurde nicht übertragen.

## Lighthouse

Lokale mobile Lighthouse-Messung mit Microsoft Edge/Chromium:

| Seite | Performance | Accessibility | Best Practices | SEO | LCP | CLS | TBT |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Startseite DE | 100 | 100 | 100 | 100 | 1.186 ms | 0,038 | 44 ms |
| Startseite EN | 100 | 100 | 100 | 100 | 1.178 ms | 0 | 68 ms |
| Tools DE | 100 | 100 | 100 | 100 | 1.322 ms | 0 | 34 ms |
| Tools EN | 92 | 100 | 100 | 100 | 3.312 ms | 0,023 | 0 ms |
| Planer DE | 100 | 100 | 100 | 100 | 1.504 ms | 0,020 | 0 ms |
| Planer EN | 99 | 97 | 100 | 100 | 1.706 ms | 0,019 | 0 ms |

Alle Zielwerte werden erreicht. INP-Felddaten lagen nicht vor und wurden nicht geschätzt.

## Verbleibende Punkte

### Kritisch

Keine.

### Hoch

Keine.

### Mittel

Keine technisch bestätigten Fehler.

### Niedrig / redaktionell

- Englische Rechtstext-Gegenstücke für Konto-Löschung und Nutzungsbedingungen benötigen eine fachlich/juristisch freigegebene Übersetzung.
- BAuA und CDC blockieren automatisierte Linkprüfungen mit HTTP 403; manuelle Browserkontrolle bleibt sinnvoll.
- Firefox und WebKit standen in dieser Umgebung nicht zur Verfügung. Der vollständige Lauf erfolgte mit Microsoft Edge/Chromium.
- Google Search Console und echte INP-Felddaten standen nicht zur Verfügung.

## Reproduzierbare Artefakte

- `docs/etappe-9/static-audit.json`
- `docs/etappe-9/browser-audit.json`
- `docs/etappe-9/seo-history-audit.json`
- `docs/etappe-9/analytics-audit.json`
- `docs/etappe-9/tool-test-matrix.json`
- `docs/etappe-9/lighthouse/summary.json`
- `docs/etappe-9/canonical-urls.txt`

## Freigabeempfehlung

Der korrigierte Stand kann nach Review des Commits veröffentlicht werden. Etappe 9 selbst wurde gemäß Auftrag nicht deployed.
