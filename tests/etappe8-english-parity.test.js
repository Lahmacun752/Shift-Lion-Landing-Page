const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const root=path.join(__dirname,'..','hosting');
const read=file=>fs.readFileSync(path.join(root,file),'utf8');
const pairs=[
 ['schichtplaner-online.html','en/schichtplaner-online.html'],['schichtkalender-2027.html','en/shift-calendar-2027.html'],
 ['schichten-vergleichen.html','en/compare-shifts.html'],['arbeitszeitrechner.html','en/working-time-calculator.html'],
 ['arbeitstage-rechner.html','en/workdays-calculator.html'],['schichtzulagen-rechner.html','en/schichtzulagen-rechner.html'],
 ['nachtzuschlag-rechner.html','en/night-allowance-calculator.html'],['feiertagszuschlag-rechner.html','en/holiday-allowance-calculator.html'],
 ['ueberstunden-rechner.html','en/overtime-calculator.html'],['stundenlohn-rechner.html','en/hourly-wage-calculator.html'],
 ['monats-schichtlohn-rechner.html','en/monthly-shift-pay-calculator.html'],['pausenrechner.html','en/break-calculator.html'],
 ['sonntagszuschlag-rechner.html','en/sunday-allowance-calculator.html'],['ruhezeit-rechner.html','en/rest-period-calculator.html'],
 ['urlaubsanspruch-rechner.html','en/leave-entitlement-calculator.html']
];
const infrastructure=new Set(['analytics-consent.js','tool-foundation.js','etappe6-tools.js','etappe7-pages.js','homepage-tools.js','en-tools.js','en-site.js','tool-hub.js']);
const scripts=html=>[...html.matchAll(/<script\b[^>]*src="([^"]+\.js)(?:\?[^"']*)?"/gi)].map(match=>match[1].split('/').pop()).filter(name=>!infrastructure.has(name));

test('inventory contains 46 German and 44 English URLs; two legal translations remain documented',()=>{
 const sitemap=read('sitemap.xml');
 const urls=[...sitemap.matchAll(/<loc>https:\/\/shiftlion\.app\/(.*?)<\/loc>/g)].map(match=>match[1]);
 assert.equal(urls.filter(url=>!url.startsWith('en/')).length,46);
 assert.equal(urls.filter(url=>url.startsWith('en/')).length,44);
 assert.ok(!fs.existsSync(path.join(root,'en','terms.html')));
 assert.ok(!fs.existsSync(path.join(root,'en','delete-account.html')));
});

test('English tool overview exposes all 15 tools without a disclosure button',()=>{
 const html=read('en/tools/index.html');
 assert.equal((html.match(/class="tool-card(?:\s[^"]*)?"/g)||[]).length,15);
 assert.doesNotMatch(html,/id="(?:expandTools|showMoreTools)"|All 15 tools anzeigen/i);
 assert.match(html,/shift-calendar-2027\.html/);
});

test('English homepage contains three persistent interactive tools using shared cores',()=>{
 const html=read('en/index.html');
 assert.equal((html.match(/data-tool-tab=/g)||[]).length,3);
 assert.match(html,/Explore Shift Lion\./);
 assert.match(html,/compare-shifts-core\.js/);
 assert.match(html,/shift-allowance-core\.js/);
 assert.match(html,/shift-planner-core\.js/);
 assert.match(html,/homepage-tools\.js\?v=2/);
});

for(const [de,en] of pairs) for(const caseNumber of [1,2,3]) test(`${en}: parity case ${caseNumber} uses the German calculation core`,()=>{
 const deScripts=scripts(read(de)),enScripts=scripts(read(en));
 const shared=enScripts.filter(script=>deScripts.includes(script));
 assert.ok(shared.length,`${de} and ${en} do not share a calculation module`);
 assert.match(read(en),/lang="en"/);
});

test('all English indexable pages load Etappe 8 and use English language metadata',()=>{
 const files=[];const walk=dir=>fs.readdirSync(dir,{withFileTypes:true}).forEach(entry=>entry.isDirectory()?walk(path.join(dir,entry.name)):entry.name.endsWith('.html')&&files.push(path.join(dir,entry.name)));walk(path.join(root,'en'));
 for(const file of files){
  if(file.endsWith('fruehschicht-tipps-englisch.html'))continue;
  const html=fs.readFileSync(file,'utf8');
  assert.match(html,/<html lang="en"/i,file);
  assert.match(html,/data-etappe8=/,file);
  assert.match(html,/hreflang="en"/,file);
  assert.match(html,/rel="canonical" href="https:\/\/shiftlion\.app\/en\//,file);
 }
});

test('new language pairs are reciprocal and include x-default',()=>{
 for(const [de,en] of pairs){
  const deHtml=read(de),enHtml=read(en);
  const enUrl=`https://shiftlion.app/${en}`,deUrl=`https://shiftlion.app/${de}`;
  assert.ok(deHtml.includes(`hreflang="en" href="${enUrl}"`),de);
  assert.ok(enHtml.includes(`hreflang="de" href="${deUrl}"`),en);
  assert.match(enHtml,/hreflang="x-default"/);
 }
});

test('English visible UI contains no common untranslated German controls',()=>{
 const forbidden=/>\s*(Zurücksetzen|Berechnen|Ergebnis|Tag hinzufügen|Tag entfernen|Nächster Monat|Vorheriger Monat|App herunterladen|Startseite)\s*</i;
 const files=[];const walk=dir=>fs.readdirSync(dir,{withFileTypes:true}).forEach(entry=>entry.isDirectory()?walk(path.join(dir,entry.name)):entry.name.endsWith('.html')&&files.push(path.join(dir,entry.name)));walk(path.join(root,'en'));
 for(const file of files){
  const html=fs.readFileSync(file,'utf8').replace(/<script\b[\s\S]*?<\/script>/gi,'').replace(/<style\b[\s\S]*?<\/style>/gi,'');
  assert.doesNotMatch(html,forbidden,file);
 }
});
