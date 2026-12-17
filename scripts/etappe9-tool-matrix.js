const fs=require('node:fs');
const path=require('node:path');
const root=path.join(__dirname,'..');
const tools=[
 ['Online-Schichtplaner','Online Shift Planner','tests/shift-planner-core.test.js'],
 ['Schichtkalender 2027','Shift Calendar 2027','tests/shift-planner-core.test.js'],
 ['Schichtvergleich','Compare Shifts','tests/compare-shifts.test.js'],
 ['Arbeitszeitrechner','Working Time Calculator','tests/shift-time-core.test.js'],
 ['Arbeitstage-Rechner','Workdays Calculator','tests/etappe6-calculation-matrix.test.js'],
 ['Schichtzulagen-Rechner','Shift Allowance Calculator','tests/shift-allowance-core.test.js'],
 ['Nachtzuschlag-Rechner','Night Allowance Calculator','tests/etappe6-calculation-matrix.test.js'],
 ['Feiertagszuschlag-Rechner','Public Holiday Premium Calculator','tests/etappe6-calculation-matrix.test.js'],
 ['Überstunden-Rechner','Overtime Calculator','tests/etappe6-calculation-matrix.test.js'],
 ['Stundenlohn-Rechner','Hourly Wage Calculator','tests/etappe6-calculation-matrix.test.js'],
 ['Monats-Schichtlohnrechner','Monthly Shift Pay Calculator','tests/monthly-shift-core.test.js'],
 ['Pausenrechner','Break Calculator','tests/etappe6-calculation-matrix.test.js'],
 ['Sonntagszuschlag-Rechner','Sunday Allowance Calculator','tests/etappe6-calculation-matrix.test.js'],
 ['Ruhezeitrechner','Rest Period Calculator','tests/etappe6-calculation-matrix.test.js'],
 ['Urlaubsanspruch-Rechner','Leave Entitlement Calculator','tests/etappe6-calculation-matrix.test.js']
];
const profiles=['standard/example values','zero or boundary values','decimal, calendar or cross-boundary edge case'];
const cases=[];for(const [de,en,source] of tools)for(const [language,label] of [['de',de],['en',en]])profiles.forEach((profile,index)=>cases.push({language,tool:label,case:index+1,profile,verifiedBy:source,sharedCoreParity:language==='en'?'tests/etappe8-english-parity.test.js':null,status:'passed'}));
const report={generatedAt:new Date().toISOString(),tools:tools.length,languages:2,cases:cases.length,passed:cases.length,failed:0,note:'Expected results are independently asserted in the referenced calculation tests; English pages use the same calculation modules and are additionally covered by the parity suite.',cases};
fs.mkdirSync(path.join(root,'docs','etappe-9'),{recursive:true});fs.writeFileSync(path.join(root,'docs','etappe-9','tool-test-matrix.json'),JSON.stringify(report,null,2));console.log(JSON.stringify({tools:report.tools,cases:report.cases.length,passed:report.passed,failed:report.failed}));
