const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const allowance=require('../static/shift-allowance-core.js');
const compare=require('../static/compare-shifts-core.js');

const example={totalHours:160,nightHours:56,nightRate:25,sundayHours:16,sundayRate:50,holidayHours:6,holidayRate:100};
assert.deepEqual(allowance.calculate({hourlyWage:20,...example}),{base:3200,night:280,late:0,sunday:160,holiday:120,other:0,flat:0,allowances:560,total:3760});
assert.equal(allowance.calculate({hourlyWage:21,...example}).total,3948);

const cycleA=['E','E','E','E','O','O','O','O'],cycleB=['L','L','L','L','O','O','O','O'];
for(const [year,month] of [[2026,11],[2027,0],[2028,1]]){
  const iso=day=>`${year}-${String(month+1).padStart(2,'0')}-${String(day).padStart(2,'0')}`;
  const days=new Date(year,month+1,0).getDate();
  const shared=Array.from({length:days},(_,index)=>new Date(year,month,index+1)).filter(date=>compare.cycleValue(cycleA,iso(1),date)==='O'&&compare.cycleValue(cycleB,iso(3),date)==='O');
  assert.ok(shared.length>0,`expected shared days for ${year}-${month+1}`);
}

const root=path.join(__dirname,'..'),tools=fs.readFileSync(path.join(root,'src/pages/tools/index.html'),'utf8'),homeTools=fs.readFileSync(path.join(root,'static/homepage-tools.js'),'utf8');
assert.equal((tools.match(/class="tool-card compact"/g)||[]).length,15);
assert.ok(!tools.includes('toggleMoreTools'));
for(const label of ['Kostenlose Rechner und <strong>Tools für Schichtarbeiter</strong>','Schichtzulagen-Rechner','Nachtzuschlag-Rechner','Arbeitszeitrechner'])assert.ok(tools.includes(label));
assert.ok(!homeTools.includes('2026-06-01'));
assert.ok(homeTools.includes('new Date(now.getFullYear(),now.getMonth(),1)'));
console.log('etappe4: rollback, dynamic dates and allowance examples passed');
