const { spawn } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');

const root = path.join(__dirname, '..');
const output = path.join(root, 'docs', 'etappe-7-previews');
const profile = path.join(root, 'tmp', 'edge-etappe7-cdp');
const edge = 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe';
const pages = [
  'ratgeber/index.html','arbeitstage-schichtrhythmus-berechnen.html','arbeitszeit-mit-pause-berechnen.html',
  'feiertagszuschlag-nachtschicht.html','gemeinsame-freie-tage-schichtplan.html','nachtzuschlag-berechnen.html',
  'schichtplan-online-erstellen.html','schichtzulagen-berechnen.html','stundenlohn-aus-gehalt-berechnen.html',
  'ueberstunden-auszahlen-oder-freizeit.html','fruehschicht-tipps.html','spaetschicht-tipps.html',
  'nachtschicht-tipps.html','schichtarbeit-alltag.html','schichtarbeit-beziehung.html',
  'schichtarbeit-ernaehrung.html','schichtarbeit-familie.html','schichtarbeit-fitness.html',
  'schichtarbeit-schlaf.html','schichtarbeit-stress.html','schichtplaner.html','dienstplan-app.html',
  'fuer-schichtarbeiter.html','methodik.html','kontakt.html','impressum.html','datenschutz.html',
  'konto-loeschen.html','nutzungsbedingungen.html'
];
const representative = new Set([
  'ratgeber/index.html','nachtzuschlag-berechnen.html','gemeinsame-freie-tage-schichtplan.html',
  'spaetschicht-tipps.html','schichtplaner.html','methodik.html','kontakt.html','impressum.html','datenschutz.html'
]);
const widths = [320,360,390,430,768,1366,1920];
const screenshots = [{name:'desktop',width:1440,height:1100},{name:'mobile',width:390,height:844}];
const wait = ms => new Promise(resolve => setTimeout(resolve, ms));

async function endpoint(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`${response.status} ${url}`);
  return response.json();
}

async function main() {
  fs.mkdirSync(output, {recursive:true});
  fs.mkdirSync(profile, {recursive:true});
  const server = spawn('python', ['-m','http.server','4187','--directory','hosting'], {cwd:root,stdio:'ignore'});
  const browser = spawn(edge, ['--headless=new','--disable-gpu','--remote-debugging-port=9334',`--user-data-dir=${profile}`,'about:blank'], {stdio:'ignore'});
  try {
    let version;
    for (let attempt=0;attempt<40;attempt++) {
      try { version = await endpoint('http://127.0.0.1:9334/json/version'); break; } catch { await wait(250); }
    }
    if (!version) throw new Error('Edge DevTools endpoint did not start');
    const targets = await endpoint('http://127.0.0.1:9334/json/list');
    const target = targets.find(item => item.type === 'page');
    if (!target) throw new Error('No Edge page target found');
    const socket = new WebSocket(target.webSocketDebuggerUrl);
    await new Promise((resolve,reject) => { socket.addEventListener('open',resolve,{once:true}); socket.addEventListener('error',reject,{once:true}); });
    let sequence=0;
    const pending=new Map();
    socket.addEventListener('message',event=>{const message=JSON.parse(event.data);if(message.id&&pending.has(message.id)){const task=pending.get(message.id);pending.delete(message.id);message.error?task.reject(new Error(message.error.message)):task.resolve(message.result);}});
    const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++sequence;pending.set(id,{resolve,reject});socket.send(JSON.stringify({id,method,params}));});
    await send('Page.enable');
    const audit=[];
    for (const page of pages) for (const width of widths) {
      await send('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<600});
      await send('Page.navigate',{url:`http://127.0.0.1:4187/${page}`});
      await wait(220);
      const check=await send('Runtime.evaluate',{returnByValue:true,expression:`(()=>{document.querySelectorAll('.consent-banner,.cookie-banner,[data-consent-banner]').forEach(node=>node.remove());const root=document.documentElement,interactive=[...document.querySelectorAll('input,select,textarea,button,a')].filter(node=>node.offsetParent),smallInputs=interactive.filter(node=>/^(INPUT|SELECT|TEXTAREA)$/.test(node.tagName)&&parseFloat(getComputedStyle(node).fontSize)<16).length;return{overflow:root.scrollWidth>root.clientWidth+1,scrollWidth:root.scrollWidth,clientWidth:root.clientWidth,smallInputs,hasH1:!!document.querySelector('h1'),assetLoaded:[...document.styleSheets].some(sheet=>sheet.href&&sheet.href.includes('etappe7-pages.css'))}})()`});
      audit.push({page,width,...check.result.value});
    }
    for (const page of representative) for (const viewport of screenshots) {
      await send('Emulation.setDeviceMetricsOverride',{width:viewport.width,height:viewport.height,deviceScaleFactor:1,mobile:viewport.name==='mobile'});
      await send('Page.navigate',{url:`http://127.0.0.1:4187/${page}`});
      await wait(650);
      await send('Runtime.evaluate',{expression:`document.querySelectorAll('.consent-banner,.cookie-banner,[data-consent-banner]').forEach(node=>node.remove());scrollTo(0,0);`});
      const capture=await send('Page.captureScreenshot',{format:'png',fromSurface:true,captureBeyondViewport:false});
      const name=page.replace(/\//g,'-').replace('.html','').replace(/index$/,'overview');
      fs.writeFileSync(path.join(output,`${name}-${viewport.name}.png`),Buffer.from(capture.data,'base64'));
    }
    await send('Page.navigate',{url:'http://127.0.0.1:4187/ratgeber/index.html'});
    await wait(500);
    const searchCheck=await send('Runtime.evaluate',{returnByValue:true,expression:`(()=>{const input=document.querySelector('#guideSearch');input.value='Nacht';input.dispatchEvent(new Event('input',{bubbles:true}));const visible=[...document.querySelectorAll('article[data-category]')].filter(card=>!card.hidden).length;input.value='';input.dispatchEvent(new Event('input',{bubbles:true}));return{visible,total:document.querySelectorAll('article[data-category]').length}})()`});
    socket.close();
    const failures=audit.filter(item=>item.overflow||item.smallInputs||!item.hasH1||!item.assetLoaded);
    const report={pages:pages.length,widths,checks:audit.length,failures,guideSearch:searchCheck.result.value};
    fs.writeFileSync(path.join(output,'audit.json'),JSON.stringify(report,null,2));
    if(failures.length)throw new Error(`Responsive audit failed: ${JSON.stringify(failures.slice(0,12))}`);
    if(!report.guideSearch.visible||report.guideSearch.visible>=report.guideSearch.total)throw new Error(`Guide search failed: ${JSON.stringify(report.guideSearch)}`);
  } finally {
    browser.kill();
    server.kill();
  }
  console.log(`Etappe 7: ${pages.length*widths.length} responsive checks and ${representative.size*screenshots.length} screenshots`);
}

main().catch(error=>{console.error(error);process.exitCode=1;});
