const { spawn } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');

const root = path.join(__dirname, '..');
const output = path.join(root, 'docs', 'etappe-6-previews');
const profile = path.join(root, 'tmp', 'edge-etappe6-cdp');
const edge = 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe';
const pages = [
  'nachtzuschlag-rechner.html','feiertagszuschlag-rechner.html','sonntagszuschlag-rechner.html',
  'ueberstunden-rechner.html','stundenlohn-rechner.html','monats-schichtlohn-rechner.html',
  'arbeitszeitrechner.html','arbeitstage-rechner.html','pausenrechner.html','ruhezeit-rechner.html',
  'urlaubsanspruch-rechner.html','schichtplaner-online.html','schichtkalender-2027.html'
];
const viewports = [{name:'desktop',width:1440,height:1100,scale:1},{name:'mobile',width:390,height:844,scale:1}];
const wait = ms => new Promise(resolve => setTimeout(resolve, ms));

async function endpoint(url, options) {
  const response = await fetch(url, options);
  if (!response.ok) throw new Error(`${response.status} ${url}`);
  return response.json();
}

async function main() {
  fs.mkdirSync(output, {recursive:true});
  fs.mkdirSync(profile, {recursive:true});
  const server = spawn('python', ['-m','http.server','4186','--directory','hosting'], {cwd:root,stdio:'ignore'});
  const browser = spawn(edge, ['--headless=new','--disable-gpu','--remote-debugging-port=9333',`--user-data-dir=${profile}`,'about:blank'], {stdio:'ignore'});
  try {
    let version;
    for (let attempt=0;attempt<40;attempt++) {
      try { version = await endpoint('http://127.0.0.1:9333/json/version'); break; } catch { await wait(250); }
    }
    if (!version) throw new Error('Edge DevTools endpoint did not start');
    const targets = await endpoint('http://127.0.0.1:9333/json/list');
    const target = targets.find(item => item.type === 'page');
    if (!target) throw new Error('No Edge page target found');
    const socket = new WebSocket(target.webSocketDebuggerUrl);
    await new Promise((resolve,reject) => { socket.addEventListener('open',resolve,{once:true}); socket.addEventListener('error',reject,{once:true}); });
    let sequence=0;
    const pending=new Map();
    socket.addEventListener('message',event=>{const message=JSON.parse(event.data);if(message.id&&pending.has(message.id)){const {resolve,reject}=pending.get(message.id);pending.delete(message.id);message.error?reject(new Error(message.error.message)):resolve(message.result);}});
    const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++sequence;pending.set(id,{resolve,reject});socket.send(JSON.stringify({id,method,params}));});
    await send('Page.enable');
    const audit=[];
    for (const page of pages) for (const viewport of viewports) {
      await send('Emulation.setDeviceMetricsOverride',{width:viewport.width,height:viewport.height,deviceScaleFactor:viewport.scale,mobile:viewport.name==='mobile'});
      await send('Page.navigate',{url:`http://127.0.0.1:4186/${page}`});
      await wait(900);
      await send('Runtime.evaluate',{expression:`document.querySelectorAll('.consent-banner,.cookie-banner,[data-consent-banner]').forEach(node=>node.remove());scrollTo(0,0);`});
      await wait(150);
      const check=await send('Runtime.evaluate',{returnByValue:true,expression:`(()=>{const root=document.documentElement,controls=[...document.querySelectorAll('input,select,textarea')],small=controls.filter(node=>parseFloat(getComputedStyle(node).fontSize)<16).length;return{overflow:root.scrollWidth>root.clientWidth+1,scrollWidth:root.scrollWidth,clientWidth:root.clientWidth,smallInputs:small}})()`});
      audit.push({page,viewport:viewport.name,...check.result.value});
      const capture=await send('Page.captureScreenshot',{format:'png',fromSurface:true,captureBeyondViewport:false});
      fs.writeFileSync(path.join(output,`${page.replace('.html','')}-${viewport.name}.png`),Buffer.from(capture.data,'base64'));
    }
    socket.close();
    const failures=audit.filter(item=>item.overflow||(item.viewport==='mobile'&&item.smallInputs));
    fs.writeFileSync(path.join(output,'audit.json'),JSON.stringify(audit,null,2));
    if(failures.length)throw new Error(`Responsive audit failed: ${JSON.stringify(failures)}`);
  } finally {
    browser.kill();
    server.kill();
  }
  console.log(`Etappe 6 previews: ${pages.length*viewports.length} files in ${output}`);
}

main().catch(error=>{console.error(error);process.exitCode=1;});
