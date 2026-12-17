const {spawn}=require('node:child_process');
const fs=require('node:fs');
const path=require('node:path');
const root=path.join(__dirname,'..'),hosting=path.join(root,'hosting'),output=path.join(root,'docs','etappe-9'),profile=path.join(root,'tmp','edge-etappe9-cdp');
const edge='C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const sitemap=fs.readFileSync(path.join(hosting,'sitemap.xml'),'utf8');
const pages=[...sitemap.matchAll(/<loc>https:\/\/shiftlion\.app\/(.*?)<\/loc>/g)].map(match=>match[1].endsWith('/')?`${match[1]}index.html`:match[1]||'index.html');
const widths=[320,360,390,430,768,1366,1440,1920];
async function json(url){const response=await fetch(url);if(!response.ok)throw new Error(`${response.status} ${url}`);return response.json()}
async function main(){
 fs.mkdirSync(output,{recursive:true});fs.mkdirSync(profile,{recursive:true});
 const server=spawn('python',['-m','http.server','4190','--directory','hosting'],{cwd:root,stdio:'ignore'}),browser=spawn(edge,['--headless=new','--disable-gpu','--remote-debugging-port=9336',`--user-data-dir=${profile}`,'about:blank'],{stdio:'ignore'});
 try{
  let version;for(let i=0;i<50;i++){try{version=await json('http://127.0.0.1:9336/json/version');break}catch{await wait(200)}}if(!version)throw new Error('Edge did not start');
  const target=(await json('http://127.0.0.1:9336/json/list')).find(item=>item.type==='page'),socket=new WebSocket(target.webSocketDebuggerUrl);await new Promise((resolve,reject)=>{socket.addEventListener('open',resolve,{once:true});socket.addEventListener('error',reject,{once:true})});
  let sequence=0,currentPage='',currentProblems=[],allProblems=[];const pending=new Map();socket.addEventListener('message',event=>{const message=JSON.parse(event.data),task=pending.get(message.id);if(task){pending.delete(message.id);return message.error?task.reject(new Error(message.error.message)):task.resolve(message.result)}if(message.method==='Runtime.exceptionThrown'){const detail=message.params.exceptionDetails;currentProblems.push({type:'js-exception',detail:detail.exception?.description||detail.text,url:detail.url,line:detail.lineNumber,column:detail.columnNumber})}if(message.method==='Network.responseReceived'&&message.params.response.status>=400)currentProblems.push({type:'http',status:message.params.response.status,url:message.params.response.url});if(message.method==='Network.loadingFailed'&&!message.params.canceled)currentProblems.push({type:'network',detail:message.params.errorText})});
  const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++sequence;pending.set(id,{resolve,reject});socket.send(JSON.stringify({id,method,params}))});await send('Page.enable');await send('Runtime.enable');await send('Network.enable');await send('Network.setCacheDisabled',{cacheDisabled:true});
  async function navigate(page){const url=`http://127.0.0.1:4190/${page}`,result=await send('Page.navigate',{url});if(result.errorText)throw new Error(result.errorText);for(let i=0;i<40;i++){await wait(100);const state=await send('Runtime.evaluate',{returnByValue:true,expression:`({ready:document.readyState,href:location.href})`});if(state.result.value.ready==='complete'&&state.result.value.href===url){await wait(100);return}}throw new Error(`Load timeout: ${page}`)}
  const checks=[],domLinks=new Set();
  const auditExpression=`(()=>{document.querySelectorAll('.consent-banner,.consent-settings').forEach(node=>node.remove());document.body.classList.remove('consent-open');const root=document.documentElement,visibleInputs=[...document.querySelectorAll('input,select,textarea,button,a[href]')].filter(node=>node.offsetParent),ids=[...document.querySelectorAll('[id]')].map(node=>node.id),links=[...document.querySelectorAll('a[href]')].map(a=>a.href);const first=visibleInputs[0];if(first)first.focus();const focus=first?getComputedStyle(first):null;return{overflow:root.scrollWidth>root.clientWidth+1,scrollWidth:root.scrollWidth,clientWidth:root.clientWidth,h1:document.querySelectorAll('h1').length,lang:document.documentElement.lang,smallControls:visibleInputs.filter(node=>['INPUT','SELECT','TEXTAREA'].includes(node.tagName)&&parseFloat(getComputedStyle(node).fontSize)<16).length,unlabelled:[...document.querySelectorAll('input,select,textarea')].filter(node=>node.offsetParent&&!node.labels?.length&&!node.getAttribute('aria-label')&&!node.getAttribute('aria-labelledby')).length,duplicateIds:[...new Set(ids.filter((id,index)=>ids.indexOf(id)!==index))],focusVisible:!first||focus.outlineStyle!=='none'||focus.boxShadow!=='none',links};})()`;
  for(const page of pages){
   currentPage=page;currentProblems=[];
   await send('Emulation.setDeviceMetricsOverride',{width:1440,height:900,deviceScaleFactor:1,mobile:false});await navigate(page);
   for(const width of widths){
    await send('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:width<600});await wait(30);
    const result=await send('Runtime.evaluate',{returnByValue:true,expression:auditExpression}),value=result.result.value;
    value.links.forEach(link=>{try{const url=new URL(link);if(url.origin==='http://127.0.0.1:4190')domLinks.add(url.pathname)}catch{}});delete value.links;checks.push({page,width,...value});
   }
   allProblems.push(...currentProblems.map(problem=>({page,...problem})));
  }
  const failures=checks.filter(check=>check.overflow||check.h1!==1||check.duplicateIds.length||(check.width<600&&check.smallControls)||check.unlabelled||!['de','en'].includes(check.lang));
  const sitemapPaths=pages.map(page=>page==='index.html'?'/':`/${page.replace(/index\.html$/,'')}`),orphans=sitemapPaths.filter(pathname=>pathname!=='/'&&pathname!=='/en/'&&!domLinks.has(pathname));
  const report={generatedAt:new Date().toISOString(),browser:'Microsoft Edge (Chromium)',pages:pages.length,widths,checks:checks.length,failures,consoleAndNetworkProblems:allProblems,domOrphans:orphans};fs.writeFileSync(path.join(output,'browser-audit.json'),JSON.stringify(report,null,2));
  console.log(JSON.stringify({pages:report.pages,checks:report.checks,failures:failures.length,consoleAndNetworkProblems:allProblems.length,domOrphans:orphans.length}));if(failures.length||allProblems.length)process.exitCode=1;socket.close();
 }finally{browser.kill();server.kill()}
}
main().catch(error=>{console.error(error);process.exitCode=1});
