const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const root = path.join(__dirname, '..');
const read = relative => fs.readFileSync(path.join(root, relative), 'utf8');
const de = [
  'schichtplaner-online.html','schichtkalender-2027.html','schichten-vergleichen.html',
  'arbeitszeitrechner.html','arbeitstage-rechner.html','schichtzulagen-rechner.html',
  'nachtzuschlag-rechner.html','feiertagszuschlag-rechner.html','ueberstunden-rechner.html',
  'stundenlohn-rechner.html','monats-schichtlohn-rechner.html','pausenrechner.html',
  'sonntagszuschlag-rechner.html','ruhezeit-rechner.html','urlaubsanspruch-rechner.html'
];
const en = [
  'en/schichtplaner-online.html','en/compare-shifts.html','en/working-time-calculator.html',
  'en/workdays-calculator.html','en/schichtzulagen-rechner.html','en/night-allowance-calculator.html',
  'en/holiday-allowance-calculator.html','en/overtime-calculator.html','en/hourly-wage-calculator.html',
  'en/monthly-shift-pay-calculator.html','en/break-calculator.html','en/sunday-allowance-calculator.html',
  'en/rest-period-calculator.html','en/leave-entitlement-calculator.html'
];
const special = new Set([
  'schichtplaner-online.html','schichtkalender-2027.html','schichten-vergleichen.html','schichtzulagen-rechner.html',
  'en/schichtplaner-online.html','en/compare-shifts.html','en/schichtzulagen-rechner.html'
]);

assert.equal(de.length, 15);
assert.equal(en.length, 14);
for (const page of [...de, ...en]) {
  const html = read(path.join('hosting', page));
  assert.ok(!html.includes('class="tool-guide-app"'), `${page}: duplicate guide app link remains`);
  if (special.has(page)) {
    assert.ok(html.includes('data-cta-position="result"'), `${page}: result CTA is missing`);
  } else {
    assert.ok(html.includes('/tool-foundation.js?v=14'), `${page}: shared result CTA controller is missing`);
    assert.equal((html.match(/<section class="app-cta"/g) || []).length, 1, `${page}: expected exactly one movable app block`);
  }
}

const foundation = read('static/tool-foundation.js');
assert.ok(foundation.includes('data-cta-position="result"'));
assert.ok(foundation.includes('Shift Lion für Android ansehen'));
assert.ok(foundation.includes('View Shift Lion for Android'));
assert.ok(foundation.includes('Nicht jeden Monat neu rechnen.'));

console.log('result-cta: all 29 tool pages covered');
