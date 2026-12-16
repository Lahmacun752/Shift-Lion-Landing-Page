const {spawn}=require('node:child_process');
const fs=require('node:fs');
const path=require('node:path');
const root=path.join(__dirname,'..'),output=path.join(root,'docs','etappe-8-previews'),profile=path.join(root,'tmp','edge-etappe8-cdp');
const edge='C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe';
const sitemap=fs.readFileSync(path.join(root,'hosting','sitemap.xml'),'utf8');
const pages=[...sitemap.matchAll(/<loc>https:\/\/shiftlion\.app\/(en\/.*?)<\/loc>/g)].map(match=>match[1].endsWith('/')?`${match[1]}index.html`:match[1]);
const previews=[
 ['homepage','en/index.html'],['homepage-tools','en/index.html?tool=allowance#allowance'],['tools','en/tools/index.html'],
 ['allowances','en/schichtzulagen-rechner.html'],['compare','en/compare-shifts.html'],['planner','en/schichtplaner-online.html'],
 ['guides','en/guides/index.html'],['guide','en/calculate-night-shift-allowance.html'],['app','en/schichtplaner.html']
];
const widths=[320,360,390,430,768,1366,1920],shots=[['desktop',1440,1100],['mobile',390,844]],wait=ms=>new Promise(r=>setTimeout(r,ms));
async function json(url){const response=await fetch(url);if(!response.ok)throw new Error(`${response.status} ${url}`);return response.json()}
async function main(){
 fs.mkdirSync(output,{recursive:true});fs.mkdirSync(profile,{recursive:true});
 const server=spawn('python',['-m','http.server','4188','--directory','hosting'],{cwd:root,stdio:'ignore'}),browser=spawn(edge,['--headless=new','--disable-gpu','--remote-debugging-port=9335',`--user-data-dir=${profile}`,'about:blank'],{stdio:'ignore'});
 try{
  let version;for(let i=0;i<40;i++){try{version=await json('http://127.0.0.1:9335/json/version');break}catch{await wait(250)}}if(!version)throw new Error('Edge did not start');
  const target=(await json('http://127.0.0.1:9335/json/list')).find(item=>item.type==='page'),socket=new WebSocket(target.webSocketDebuggerUrl);await new Promise((resolve,reject)=>{socket.addEventListener('open',resolve,{once:true});socket.addEventListener('error',reject,{once:true})});
  let seq=0;const pending=new Map();socket.addEventListener('message',event=>{const message=JSON.parse(event.data),task=pending.get(message.id);if(task){pending.delete(message.id);message.error?task.reject(new Error(message.error.message)):task.resolve(message.result)}});const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq;pending.set(id,{resolve,reject});socket.send(JSON.stringify({id,method,params}))});await send('Page.enable');
  async function navigate(url){await send('Page.navigate',{url});for(let i=0;i<30;i++){await wait(100);const state=await send('Runtime.evaluate',{returnByValue:true,expression:`({ready:document.readyState,href:location.href})`});if(state.result.value.ready==='complete'&&state.result.value.href===url)return}throw new Error(`Page did not finish loading: ${url}`)}
  const audit=[];for(const page of pages)for(const width of widths){await send('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<600});await navigate(`http://127.0.0.1:4188/${page}`);const check=await send('Runtime.evaluate',{returnByValue:true,expression:`(()=>{document.querySelectorAll('.consent-banner,.cookie-banner,[data-consent-banner]').forEach(n=>n.remove());const r=document.documentElement,inputs=[...document.querySelectorAll('input,select,textarea')].filter(n=>n.offsetParent);return{overflow:r.scrollWidth>r.clientWidth+1,scrollWidth:r.scrollWidth,clientWidth:r.clientWidth,smallInputs:inputs.filter(n=>parseFloat(getComputedStyle(n).fontSize)<16).length,h1:document.querySelectorAll('h1').length,english:document.documentElement.lang==='en',asset:[...document.styleSheets].some(s=>s.href&&s.href.includes('etappe8-en.css'))}})()`});audit.push({page,width,...check.result.value})}
  for(const [name,page] of previews)for(const [view,width,height] of shots){await send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:view==='mobile'});await send('Page.navigate',{url:`http://127.0.0.1:4188/${page}`});await wait(650);await send('Runtime.evaluate',{expression:`document.querySelectorAll('.consent-banner,.cookie-banner,[data-consent-banner]').forEach(n=>n.remove());scrollTo(0,0)`});const capture=await send('Page.captureScreenshot',{format:'png',fromSurface:true,captureBeyondViewport:false});fs.writeFileSync(path.join(output,`${name}-${view}.png`),Buffer.from(capture.data,'base64'))}
  await send('Page.navigate',{url:'http://127.0.0.1:4188/en/tools/'});await wait(500);const search=await send('Runtime.evaluate',{returnByValue:true,expression:`(()=>{const input=document.querySelector('#toolSearch');input.value='night shift';input.dispatchEvent(new Event('input',{bubbles:true}));return{visible:[...document.querySelectorAll('.tool-card')].filter(c=>!c.hidden&&getComputedStyle(c).display!=='none').length,total:document.querySelectorAll('.tool-card').length}})()`});
  const failures=audit.filter(item=>item.overflow||(item.width<600&&item.smallInputs)||item.h1!==1||!item.english||!item.asset),report={pages:pages.length,widths,checks:audit.length,failures,search:search.result.value};fs.writeFileSync(path.join(output,'audit.json'),JSON.stringify(report,null,2));socket.close();if(failures.length)throw new Error(`Audit failed: ${JSON.stringify(failures.slice(0,10))}`);if(!report.search.visible||report.search.visible>=report.search.total)throw new Error(`Search failed: ${JSON.stringify(report.search)}`);
 }finally{browser.kill();server.kill()}
 console.log(`Etappe 8: ${pages.length*widths.length} responsive checks and ${previews.length*shots.length} screenshots`);
}
main().catch(error=>{console.error(error);process.exitCode=1});
