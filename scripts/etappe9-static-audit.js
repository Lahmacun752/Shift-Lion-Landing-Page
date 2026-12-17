const fs=require('node:fs');
const path=require('node:path');
const root=path.join(__dirname,'..'),hosting=path.join(root,'hosting');
const read=file=>fs.readFileSync(path.join(hosting,file),'utf8');
const sitemap=read('sitemap.xml');
const urls=[...sitemap.matchAll(/<loc>(https:\/\/shiftlion\.app\/[^<]*)<\/loc>/g)].map(m=>m[1]);
const toFile=url=>{const pathname=new URL(url,'https://shiftlion.app').pathname;return pathname==='/'?'index.html':pathname.endsWith('/')?`${pathname.slice(1)}index.html`:pathname.slice(1)};
const normalizeHref=(href,source)=>{try{const url=new URL(href,`https://shiftlion.app/${source}`);if(url.origin!=='https://shiftlion.app')return null;return url.pathname}catch{return null}};
const exists=pathname=>{const relative=pathname==='/'?'index.html':pathname.endsWith('/')?`${pathname.slice(1)}index.html`:pathname.slice(1);return fs.existsSync(path.join(hosting,decodeURIComponent(relative)))};
const report={generatedAt:new Date().toISOString(),summary:{sitemap:urls.length,de:0,en:0,tools:0,guides:0},errors:[],warnings:[],orphans:[],canonicalUrls:[],externalLinks:[]};
const incoming=new Map(urls.map(url=>[new URL(url).pathname,0])),canonicals=new Map();
for(const url of urls){
 const file=toFile(url),html=read(file),pathname=new URL(url).pathname,isEn=pathname.startsWith('/en/');
 const visibleHtml=html.replace(/<script\b[\s\S]*?<\/script>/gi,'').replace(/<style\b[\s\S]*?<\/style>/gi,'');
 report.summary[isEn?'en':'de']++;
 if(/(?:rechner|calculator|schichtplaner-online|shift-calendar-2027|compare-shifts|schichten-vergleichen)/.test(pathname))report.summary.tools++;
 if(/(?:ratgeber|guides|tipps|shift-work|schichtarbeit|berechnen|calculate|plan-erstellen|create-shift)/.test(pathname))report.summary.guides++;
 const title=(html.match(/<title>([\s\S]*?)<\/title>/i)||[])[1],description=(html.match(/<meta\s+name="description"\s+content="([^"]*)"/i)||[])[1];
 const canonical=(html.match(/<link\s+rel="canonical"\s+href="([^"]+)"/i)||[])[1];
 if(!title)report.errors.push({type:'missing-title',file});if(!description)report.errors.push({type:'missing-description',file});
 if(!canonical)report.errors.push({type:'missing-canonical',file});else{report.canonicalUrls.push(canonical);canonicals.set(canonical,(canonicals.get(canonical)||[]).concat(file));if(canonical!==url)report.errors.push({type:'canonical-mismatch',file,expected:url,actual:canonical})}
 const expectedLang=isEn?'en':'de',lang=(html.match(/<html\s+[^>]*lang="([^"]+)"/i)||[])[1];if(lang!==expectedLang)report.errors.push({type:'lang',file,expectedLang,actual:lang});
 const h1=(visibleHtml.match(/<h1\b/gi)||[]).length;if(h1!==1)report.errors.push({type:'h1-count',file,count:h1});
 const ids=[...visibleHtml.matchAll(/\sid="([^"]+)"/gi)].map(m=>m[1]),duplicates=[...new Set(ids.filter((id,i)=>ids.indexOf(id)!==i))];if(duplicates.length)report.errors.push({type:'duplicate-ids',file,ids:duplicates});
 for(const match of html.matchAll(/<script\b[^>]*type="application\/ld\+json"[^>]*>([\s\S]*?)<\/script>/gi)){try{JSON.parse(match[1])}catch(error){report.errors.push({type:'invalid-jsonld',file,message:error.message})}}
 const alternates=[...html.matchAll(/<link\s+rel="alternate"\s+hreflang="([^"]+)"\s+href="([^"]+)"/gi)];for(const [,language,target] of alternates){if(!exists(new URL(target).pathname))report.errors.push({type:'broken-hreflang',file,language,target})}
 const links=[...html.matchAll(/<a\b[^>]*href="([^"]+)"/gi)].map(m=>m[1]);for(const href of links){if(/^(mailto:|tel:|javascript:|#)/i.test(href))continue;const internal=normalizeHref(href,file);if(internal){if(!exists(internal))report.errors.push({type:'broken-internal-link',file,href});else if(incoming.has(internal))incoming.set(internal,incoming.get(internal)+1)}else if(/^https?:/i.test(href))report.externalLinks.push({file,href})}
 const assets=[...html.matchAll(/<(?:img|script|link)\b[^>]*(?:src|href)="([^"]+)"/gi)].map(m=>m[1]);for(const href of assets){if(!href.startsWith('/')||href.startsWith('//'))continue;const pathname=new URL(href,'https://shiftlion.app').pathname;if(!exists(pathname))report.errors.push({type:'missing-asset',file,href})}
 if(/<meta\s+name="robots"\s+content="[^"]*noindex/i.test(html))report.errors.push({type:'sitemap-noindex',file});
}
for(const [canonical,files] of canonicals)if(files.length>1)report.errors.push({type:'duplicate-canonical',canonical,files});
report.orphans=[...incoming].filter(([pathname,count])=>count===0&&pathname!=='/'&&pathname!=='/en/').map(([pathname])=>pathname);
report.externalLinks=[...new Map(report.externalLinks.map(item=>[item.href,item])).values()];
report.summary.errors=report.errors.length;report.summary.warnings=report.warnings.length;report.summary.orphans=report.orphans.length;report.summary.externalLinks=report.externalLinks.length;
fs.mkdirSync(path.join(root,'docs','etappe-9'),{recursive:true});fs.writeFileSync(path.join(root,'docs','etappe-9','static-audit.json'),JSON.stringify(report,null,2));
fs.writeFileSync(path.join(root,'docs','etappe-9','canonical-urls.txt'),`${report.canonicalUrls.join('\n')}\n`);
console.log(JSON.stringify(report.summary));if(report.errors.length){console.error(JSON.stringify(report.errors.slice(0,20),null,2));process.exitCode=1}
