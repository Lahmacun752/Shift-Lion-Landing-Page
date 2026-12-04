# Shift Lion SEO and tool optimization report

Status: active implementation  
Last updated: 4 December 2026

## Executive summary

The website already has a technically solid SEO foundation: indexable pages, unique canonical URLs, a sitemap, one H1 per audited page, structured data, German/English page pairs, useful calculators and contextual app links. The strongest immediate opportunity is improving click-through rate and intent alignment on pages that already appear on page one, especially the late-shift guide, shift-allowance calculator, app page and English online shift calendar.

OpenSEO crawled 50 of 88 discoverable URLs before the free crawl limit stopped the audit. It found no critical errors in that sample. Search Console data for 29 August through 29 November 2026 was used to protect existing winners and prioritize changes.

## Starting point and measured opportunities

| Page | Clicks | Impressions | Average position | Main observation |
|---|---:|---:|---:|---|
| `/spaetschicht-tipps.html` | 13 | 4,910 | 8.3 | High visibility but only 0.26% CTR |
| `/schichtzulagen-rechner.html` | 29 | 2,652 | 18.7 | Strongest tool page and main conversion opportunity |
| `/schichtplaner.html` | 25 | 1,891 | 21.1 | Strong app-intent impressions |
| `/en/schichtplaner-online.html` | 18 | 1,163 | 17.0 | `shift calendar online` already reached position 6.1 |
| `/fruehschicht-tipps.html` | 8 | 1,931 | 8.0 | Page-one visibility with low CTR |

## Issues identified

- Two shift-comparison pages had meaningful logo images without alt text.
- Thirteen titles in the 50-page crawl were longer than the crawler's 60-character guideline.
- Seven English guide descriptions were shorter than 70 characters.
- The late-shift page had substantial page-one visibility but very low CTR.
- Several page titles targeted broad or secondary wording before the query already producing impressions.
- The shift-allowance title contained a year even though the calculator itself was not year-specific.
- The generated consent assets initially used a fixed cache key, causing old banner wording to remain in browsers.
- The crawl covered only 50 pages; the build itself validates all generated pages.

## Changes implemented so far

### Consent and analytics

- Changed the actions to `Google Analytics akzeptieren` and `Ablehnen`.
- Kept Analytics blocked until explicit consent and preserved withdrawal.
- Kept calculator values, wages, names and other entered data out of Analytics events.
- Added an Analytics-specific privacy view inside the consent dialog.
- Increased the central consent asset version to `v=5` so browsers load the new wording.

### Technical SEO

- Preserved all existing public URLs.
- Added automatic `alt="Shift Lion"` output for logo images missing alt text.
- Retained canonical, hreflang, sitemap and structured-data generation.
- Kept the build-time validation for internal links, one title, one description, one canonical and one H1.

### Search intent and snippets

| URL | Previous title/H1 focus | New title/H1 focus | Target keyword |
|---|---|---|---|
| `/spaetschicht-tipps.html` | Uhrzeiten, Schlaf und Alltagstipps | Spätschicht: Uhrzeiten, Beginn und Ende | Spätschicht / Spätschicht Zeiten |
| `/fruehschicht-tipps.html` | Uhrzeiten, Schlaf und Alltagstipps | Frühschicht: Uhrzeiten, Beginn und Ende | Frühschicht / Frühschicht Zeiten |
| `/schichtzulagen-rechner.html` | Schichtzulagen Rechner online 2026 | Schichtzulagen Rechner: Zuschläge berechnen | Schichtzulagen Rechner |
| `/en/schichtplaner-online.html` | Free Online Shift Planner & Shift Calendar | Shift Calendar Online: Free Shift Planner | Shift calendar online |
| `/schichtplaner.html` | Persönlicher Schichtkalender | Schichtkalender App für Schichtarbeiter | Schichtkalender App |
| `/schichten-vergleichen.html` | Schichten vergleichen | Schichtplaner für Paare: freie Tage finden | Schichtplaner für Paare |

### Follow-up after first production release

- Published the optimized one-page homepage and verified it on `shiftlion.app`.
- Removed the stale year `2026` from the shift-allowance calculator's source title, Open Graph title and `WebApplication` name so all machine-readable names match the visible evergreen title.
- Added Contact, Privacy and Legal notice links to both German and English shift-allowance calculator footers.
- Fixed the English localization pass so translating the label `Kontakt` to `Contact` cannot mutate the stable `/kontakt.html` URL.
- Replaced the overly tall homepage poster with the matching in-app statistics visual in German and English, constrained it to a responsive 9:16 frame and verified that its rendered dimensions preserve the source proportions without stretching.
- Aligned the generated monthly shift-pay, break, rest-period and leave calculator titles and H1 headings with their primary German and English search intents while preserving every existing URL and calculator function.
- Rebuilt all pages and reran internal-link and metadata validation successfully.

## Keyword-to-URL map

### German

| Primary keyword cluster | Canonical URL |
|---|---|
| Schichtzulagen Rechner | `/schichtzulagen-rechner.html` |
| Nachtzuschlag Rechner | `/nachtzuschlag-rechner.html` |
| Sonntagszuschlag Rechner | `/sonntagszuschlag-rechner.html` |
| Feiertagszuschlag Rechner | `/feiertagszuschlag-rechner.html` |
| Schichtlohn berechnen | `/monats-schichtlohn-rechner.html` |
| Schichtkalender online erstellen | `/schichtplaner-online.html` |
| Schichtplaner für Paare | `/schichten-vergleichen.html` |
| Arbeitszeitrechner mit Pause | `/arbeitszeitrechner.html` |
| Überstunden berechnen | `/ueberstunden-rechner.html` |
| Ruhezeit zwischen Schichten | `/ruhezeit-rechner.html` |
| Arbeitspause berechnen | `/pausenrechner.html` |
| Arbeitstage berechnen | `/arbeitstage-rechner.html` |
| Stundenlohn aus Gehalt berechnen | `/stundenlohn-rechner.html` |
| Urlaub bei Schichtarbeit berechnen | `/urlaubsanspruch-rechner.html` |
| Schichtkalender App | `/schichtplaner.html` |
| Spätschicht Zeiten | `/spaetschicht-tipps.html` |
| Frühschicht Zeiten | `/fruehschicht-tipps.html` |

### English

| Primary keyword cluster | Canonical URL |
|---|---|
| Shift allowance calculator | `/en/schichtzulagen-rechner.html` |
| Night shift allowance calculator | `/en/night-allowance-calculator.html` |
| Sunday pay calculator | `/en/sunday-allowance-calculator.html` |
| Public holiday pay calculator | `/en/holiday-allowance-calculator.html` |
| Shift pay calculator | `/en/monthly-shift-pay-calculator.html` |
| Shift calendar online | `/en/schichtplaner-online.html` |
| Shift calendar for couples | `/en/compare-shifts.html` |
| Working time calculator | `/en/working-time-calculator.html` |
| Overtime calculator | `/en/overtime-calculator.html` |
| Rest period calculator | `/en/rest-period-calculator.html` |
| Work break calculator | `/en/break-calculator.html` |
| Working days calculator | `/en/workdays-calculator.html` |
| Hourly wage calculator | `/en/hourly-wage-calculator.html` |
| Annual leave calculator | `/en/leave-entitlement-calculator.html` |

## Functional inventory

Already present and retained:

- Overnight shift calculations.
- Paid and unpaid breaks.
- Custom night-time windows.
- Optional Sunday overlap in the night calculator.
- Holiday/Sunday overlap choices and multiple holiday shifts.
- Manual shift allowances, custom rates and flat allowances.
- Gross-result explanations, examples, FAQs and related tools.
- Online monthly/yearly shift planning and shift comparison.
- Automatic Sunday-hour calculation from shift date, start, end and the exact position of an unpaid break.
- Optional night-window calculation inside the Sunday calculator, with separate base pay, Sunday premium and night-premium results.
- Shared, dependency-free date/time overlap logic with tests for overnight shifts, Sunday boundaries, breaks and year changes.
- Optional automatic single-shift mode in the combined shift-allowance calculator. It transfers paid, night, Sunday and manually flagged public-holiday hours into the existing editable gross-pay calculation while retaining the original monthly manual mode.

Implemented in later tested phases:

- Automatic German state-holiday recognition with maintained shared logic and optional local exceptions where available.
- Estimated tax-free/taxable and social-insurance-free/liable split based on § 3b EStG and § 1 SvEV, clearly separated from contractual entitlement.
- Automatic holiday, Sunday and night overlap calculations in the relevant allowance tools.
- Rotation-driven monthly shift-pay calculation with individual shift times, breaks, overlap rules, reporting and automated month-boundary tests.
- A standalone interactive `/schichtkalender-2027.html` with calendar weeks, state holidays, rotations, leave days and print/PDF output.

## Legal sources used or required

- Einkommensteuergesetz § 3b for tax treatment of Sunday, holiday and night-work supplements.
- Arbeitszeitgesetz for working time, breaks, rest periods, Sundays and holidays.
- Sozialversicherungsentgeltverordnung for social-insurance treatment.
- Bundesurlaubsgesetz for annual leave calculations.
- Official state holiday data before automatic regional holiday recognition is released.

The tools must continue to distinguish statutory rules, tax limits, collective agreements and contractual entitlements. A tax-free maximum is not presented as a general entitlement to a supplement.

## Tests completed

- Full static build completed successfully.
- Build-time internal-link and SEO validation completed successfully.
- Consent JavaScript passed `node --check`.
- `git diff --check` passed.
- Both comparison pages now build without missing image alt text.
- All 89 HTML pages reference consent assets with the current cache version.
- Priority pages were checked for the intended title and H1 output.

## Files changed in the current phase

- `build.py`
- `static/analytics-consent.js`
- `src/pages/spaetschicht-tipps.html`
- `src/pages/fruehschicht-tipps.html`
- `src/pages/en/schichtplaner-online.html`
- Generated files under `hosting/`
- `opportunities.md`
- `SEO_OPTIMIZATION_REPORT.md`

## Remaining work and order

1. Re-crawl after deployment and compare the title/alt warnings.
2. Expand short English guide descriptions without creating templated duplicates.
3. Review each calculator against the keyword-to-URL map and protect existing rankings.
4. Create a dedicated shift-planning page for care workers only after verifying that its content can add distinct value beyond the existing app and planner pages.
5. Run the final cross-device visual review, with emphasis on wide result tables and the 2027 annual calendar.
6. Complete a final language and legal-scope review of all English calculators.
7. Re-crawl the complete site and recheck Search Console after sufficient new data; do not treat same-day rankings as a trend.

## Audit limits

- OpenSEO's free crawl stopped at 50 pages, leaving 38 URLs uncrawled by that tool.
- The repository build still generated and validated the complete site.
- No traffic or conversion forecast was invented.
- Competitor text and designs were not copied.
