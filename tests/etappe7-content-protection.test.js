const test = require('node:test');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const { execFileSync } = require('node:child_process');

const baseline = 'a6f73c8';
const pages = {
  'ratgeber/index.html':'guide-index',
  'arbeitstage-schichtrhythmus-berechnen.html':'guide','arbeitszeit-mit-pause-berechnen.html':'guide',
  'feiertagszuschlag-nachtschicht.html':'guide','gemeinsame-freie-tage-schichtplan.html':'guide',
  'nachtzuschlag-berechnen.html':'guide','schichtplan-online-erstellen.html':'guide','schichtzulagen-berechnen.html':'guide',
  'stundenlohn-aus-gehalt-berechnen.html':'guide','ueberstunden-auszahlen-oder-freizeit.html':'guide',
  'fruehschicht-tipps.html':'guide','spaetschicht-tipps.html':'guide','nachtschicht-tipps.html':'guide',
  'schichtarbeit-alltag.html':'guide','schichtarbeit-beziehung.html':'guide','schichtarbeit-ernaehrung.html':'guide',
  'schichtarbeit-familie.html':'guide','schichtarbeit-fitness.html':'guide','schichtarbeit-schlaf.html':'guide','schichtarbeit-stress.html':'guide',
  'schichtplaner.html':'app','dienstplan-app.html':'app','fuer-schichtarbeiter.html':'app',
  'methodik.html':'info','kontakt.html':'info','impressum.html':'legal','datenschutz.html':'legal',
  'konto-loeschen.html':'legal','nutzungsbedingungen.html':'legal'
};
const normalize = value => value.replace(/\s+/g,' ').trim();
const visibleText = value => normalize(value
  .replace(/<script\b[\s\S]*?<\/script>/gi,' ')
  .replace(/<style\b[\s\S]*?<\/style>/gi,' ')
  .replace(/<svg\b[\s\S]*?<\/svg>/gi,' ')
  .replace(/<[^>]+>/g,' '));
const attributes = value => Object.fromEntries(
  [...value.matchAll(/([\w:-]+)\s*=\s*(["'])(.*?)\2/g)].map(([,key,,entry]) => [key.toLowerCase(),entry])
);
const fingerprint = html => {
  const head = html.match(/<head\b[\s\S]*?<\/head>/i)?.[0] || '';
  const metadata = [
    ...(head.match(/<title>[\s\S]*?<\/title>/gi) || []),
    ...(head.match(/<meta\s+(?:name|property)="(?:description|og:[^"]+|twitter:[^"]+)"[^>]*>/gi) || []),
    ...(head.match(/<link rel="(?:canonical|alternate)"[^>]*>/gi) || []),
    ...(head.match(/<script type="application\/ld\+json">[\s\S]*?<\/script>/gi) || [])
  ].map(normalize);
  const headings = [...html.matchAll(/<(h[1-6])\b[^>]*>([\s\S]*?)<\/\1>/gi)]
    .map(([,level,content]) => [level.toLowerCase(),visibleText(content)]);
  const links = [...html.matchAll(/<a\b([^>]*)>([\s\S]*?)<\/a>/gi)]
    .map(([,attrs,content]) => [attributes(attrs).href || '',visibleText(content)]);
  const body = html.match(/<body\b[^>]*>([\s\S]*?)<\/body>/i)?.[1] || html;
  const semantic = {metadata,headings,links,text:visibleText(body)};
  return crypto.createHash('sha256').update(JSON.stringify(semantic)).digest('hex');
};

for (const [file,family] of Object.entries(pages)) {
  test(`${file}: editorial and SEO/GEO content is unchanged`, () => {
    const before = execFileSync('git',['show',`${baseline}:hosting/${file}`],{encoding:'utf8'});
    const after = fs.readFileSync(path.join(__dirname,'..','hosting',file),'utf8');
    assert.equal(fingerprint(after),fingerprint(before));
    assert.match(after,new RegExp(`data-etappe7="${family}"`));
    assert.match(after,/\/etappe7-pages\.css\?v=1/);
    assert.match(after,/\/etappe7-pages\.js\?v=1/);
  });
}

test('inventory contains 46 German URLs: 29 Etappe 7 and 17 previously modernized', () => {
  const sitemap = fs.readFileSync(path.join(__dirname,'..','hosting','sitemap.xml'),'utf8');
  const german = [...sitemap.matchAll(/<loc>https:\/\/shiftlion\.app\/(?!en\/)(.*?)<\/loc>/g)];
  assert.equal(german.length,46);
  assert.equal(Object.keys(pages).length,29);
  assert.equal(german.length-Object.keys(pages).length,17);
});

test('English, homepage, tool overview and calculators do not load Etappe 7 assets', () => {
  const excluded=['index.html','tools/index.html','nachtzuschlag-rechner.html','en/guides/index.html','en/schichtplaner.html'];
  for(const file of excluded){
    const html=fs.readFileSync(path.join(__dirname,'..','hosting',file),'utf8');
    assert.doesNotMatch(html,/data-etappe7|etappe7-pages\.(?:css|js)/,file);
  }
});

test('guide overview keeps search, categories, all nine cards and daily-life links', () => {
  const html=fs.readFileSync(path.join(__dirname,'..','hosting','ratgeber','index.html'),'utf8');
  assert.match(html,/id="guideSearch"/);
  assert.equal((html.match(/data-filter=/g)||[]).length,4);
  assert.equal((html.match(/<article data-category=/g)||[]).length,9);
  assert.equal((html.match(/class="guide-daily-life"/g)||[]).length,1);
  assert.match(html,/\/guide-index\.js\?v=1/);
});
