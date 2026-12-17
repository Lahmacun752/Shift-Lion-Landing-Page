const test = require('node:test');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');

const expected = {
  'nachtzuschlag-rechner.html':'666ab76b115d0c888e51068f8fa7f6c0b0e7bc11ca0044bafed516e02a324c89',
  'feiertagszuschlag-rechner.html':'53cc4d85dd21a775c5334d63bf2eb4e579e7da25b11a85bb7fd0460e1c472934',
  'sonntagszuschlag-rechner.html':'909150084faf43a88a5781baef357095fc9ce8bfdf488f1bf44d9546ecf40ee3',
  'ueberstunden-rechner.html':'2964f485f914723dad14202b9fe4446fae6901264cd8cd2c25b797ea1081f477',
  'stundenlohn-rechner.html':'b3e80db966ee4d56ed7f2773d3ff7d550e09748dd9af5a7627371d78107fd128',
  'monats-schichtlohn-rechner.html':'d76a462512cc15ee0961abd1c306d753cf742aeeb68b1bfab4297bd271a167df',
  'arbeitszeitrechner.html':'1cd110cbd342a8a0d971331ee70f2cb988ab9385378ebf7db3260df27033728e',
  'arbeitstage-rechner.html':'4ef08d24f6e8e0a0733e48ec1caa0ee1968bcd907b05dd7d72439e32248b40c6',
  'pausenrechner.html':'02514eb2df2aab88578c49513ee04480bf15fe827a8d43f930ea36a301eda915',
  'ruhezeit-rechner.html':'277f39b512bc2fc2ea09a7cb32b955fff86b90530dfffad8e0916f9dffb4a347',
  'urlaubsanspruch-rechner.html':'59cccd5766139459ffb6671db496b83a14520ab800f1c420d58ed29fedc2a8f4',
  // Etappe 9 restored the pre-modernization guide/FAQ block that the build had skipped.
  'schichtplaner-online.html':'5b56497d519dfaeb3985520b0654c164c33c15c3a149ec794610c48b165170f4',
  'schichtkalender-2027.html':'c8164f312a3038bc84ca42e540d6ee4d48842139e0cd631e0dcd1b691a226bf6'
};
const patterns = [
  /<title>[\s\S]*?<\/title>/gi,
  /<meta name="description"[^>]*>/gi,
  /<link rel="canonical"[^>]*>/gi,
  /<link rel="alternate"[^>]*>/gi,
  /<script type="application\/ld\+json">[\s\S]*?<\/script>/gi,
  /<h[123][^>]*>[\s\S]*?<\/h[123]>/gi,
  /<(?:section|p)[^>]*class="(?:tool-guide|tool-article-link|info-card|hint)[^"]*"[^>]*>[\s\S]*?<\/(?:section|p)>/gi
];

for (const [file, hash] of Object.entries(expected)) {
  test(`${file}: protected SEO/GEO content is unchanged`, () => {
    const html = fs.readFileSync(path.join(__dirname, '..', 'hosting', file), 'utf8');
    const protectedParts = patterns.flatMap(pattern => html.match(pattern) || []);
    const actual = crypto.createHash('sha256').update(protectedParts.join('\n')).digest('hex');
    assert.equal(actual, hash);
    assert.match(html, /data-etappe6="(?:pay|time|planning)"/);
    assert.match(html, /\/etappe6-tools\.css\?v=1/);
  });
}

test('English tool pages do not load Etappe 6 styles', () => {
  const root = path.join(__dirname, '..', 'hosting', 'en');
  for (const file of fs.readdirSync(root).filter(name => name.endsWith('.html'))) {
    const html = fs.readFileSync(path.join(root, file), 'utf8');
    assert.doesNotMatch(html, /data-etappe6|etappe6-tools\.css/, file);
  }
});
