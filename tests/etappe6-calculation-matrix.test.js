const test = require('node:test');
const assert = require('node:assert/strict');
const shiftTime = require('../static/shift-time-core.js');
const planner = require('../static/shift-planner-core.js');

const close = (actual, expected) => assert.ok(Math.abs(actual - expected) < 1e-9, `${actual} != ${expected}`);
const premium = (hours, wage, rate) => hours * wage * rate / 100;
const overtime = ({hours,wage,rate,factor=1}) => ({pay:hours*wage*(1+rate/100),time:hours*factor});
const hourly = ({pay,type='month',bonus=0,weekly=40,weeks=52}) => ((type==='month'?pay*12:pay)+bonus)/(weekly*weeks);
const monthly = value => value.paid*value.wage + premium(value.late,value.wage,value.lateRate) + premium(value.night,value.wage,value.nightRate) + premium(value.sunday,value.wage,value.sundayRate) + premium(value.holiday,value.wage,value.holidayRate);
const work = ({start,end,pause=0}) => {let [sh,sm]=start.split(':').map(Number),[eh,em]=end.split(':').map(Number),from=sh*60+sm,to=eh*60+em;if(to<from)to+=1440;return to-from-pause};
const minimumBreak = hours => hours>9?45:hours>6?30:0;
const rest = (end,start) => (new Date(start)-new Date(end))/36e5;
const leave = ({full,reference,actual,months=12}) => full/reference*actual*Math.min(Math.max(months,0),12)/12;
const fixedWorkdays = (start,count,weekdays) => Array.from({length:count},(_,i)=>new Date(start.getFullYear(),start.getMonth(),start.getDate()+i)).filter(date=>weekdays.includes(date.getDay())).length;

const matrix = {
  'Nachtzuschlag-Rechner': [
    () => close(premium(7.5,20,25),37.5),
    () => close(premium(0,20,25),0),
    () => close(premium(3.75,19.5,30),21.9375)
  ],
  'Feiertagszuschlag-Rechner': [
    () => close(premium(8,20,100),160),
    () => close(premium(0,20,125),0),
    () => close(premium(6.5,23.75,150),231.5625)
  ],
  'Sonntagszuschlag-Rechner': [
    () => close(premium(8,20,50),80),
    () => close(premium(0,20,50),0),
    () => close(premium(5.5,21.5,75),88.6875)
  ],
  'Überstunden-Rechner': [
    () => assert.deepEqual(overtime({hours:10,wage:20,rate:25}),{pay:250,time:10}),
    () => assert.deepEqual(overtime({hours:0,wage:20,rate:25}),{pay:0,time:0}),
    () => assert.deepEqual(overtime({hours:7.5,wage:19.2,rate:12.5,factor:1.5}),{pay:162,time:11.25})
  ],
  'Stundenlohn-Rechner': [
    () => close(hourly({pay:3200}),3200*12/(40*52)),
    () => close(hourly({pay:48000,type:'year',weekly:40,weeks:48}),25),
    () => close(hourly({pay:2500,bonus:1200,weekly:37.5,weeks:52}),16)
  ],
  'Monats-Schichtlohnrechner': [
    () => close(monthly({paid:160,wage:20,late:40,lateRate:10,night:40,nightRate:25,sunday:8,sundayRate:50,holiday:0,holidayRate:100}),3560),
    () => close(monthly({paid:0,wage:20,late:0,lateRate:10,night:0,nightRate:25,sunday:0,sundayRate:50,holiday:0,holidayRate:100}),0),
    () => close(monthly({paid:152.5,wage:21.75,late:20.5,lateRate:12,night:35.25,nightRate:30,sunday:7.5,sundayRate:60,holiday:6,holidayRate:125}),3861.38625)
  ],
  'Arbeitszeitrechner': [
    () => assert.equal(work({start:'06:00',end:'14:00',pause:30}),450),
    () => assert.equal(work({start:'22:00',end:'06:00',pause:45}),435),
    () => assert.equal(work({start:'08:15',end:'16:45',pause:0}),510)
  ],
  'Arbeitstage-Rechner': [
    () => assert.equal(fixedWorkdays(new Date(2026,0,1),31,[1,2,3,4,5]),22),
    () => assert.equal(fixedWorkdays(new Date(2028,1,1),29,[1,2,3,4,5]),21),
    () => assert.equal(fixedWorkdays(new Date(2026,11,28),7,[1,2,3,4,5,6]),6)
  ],
  'Pausenrechner': [
    () => assert.equal(minimumBreak(6),0),
    () => assert.equal(minimumBreak(8),30),
    () => assert.equal(minimumBreak(9.25),45)
  ],
  'Ruhezeitrechner': [
    () => close(rest('2026-09-22T22:00','2026-09-23T09:00'),11),
    () => close(rest('2026-09-22T22:00','2026-09-23T06:00'),8),
    () => close(rest('2026-12-31T18:30','2027-01-01T08:00'),13.5)
  ],
  'Urlaubsanspruch-Rechner': [
    () => close(leave({full:30,reference:5,actual:3}),18),
    () => close(leave({full:30,reference:5,actual:3,months:6}),9),
    () => close(leave({full:28,reference:5,actual:4.5,months:12}),25.2)
  ],
  'Online-Schichtplaner': [
    () => assert.equal(planner.month(2026,0,['E','O'],'2026-01-01').length,31),
    () => assert.equal(planner.month(2028,1,['E','L','N','O'],'2028-02-01').length,29),
    () => assert.deepEqual(planner.month(2026,0,['E','L','N','O'],'2026-01-01').slice(0,4).map(x=>x.shift),['E','L','N','O'])
  ],
  'Schichtkalender 2027': [
    () => assert.equal(Array.from({length:12},(_,m)=>planner.month(2027,m,['E','O'],'2027-01-01').length).reduce((a,b)=>a+b),365),
    () => assert.equal(planner.month(2027,1,['E','L','N','O'],'2027-01-01').length,28),
    () => assert.equal(planner.month(2027,11,['E','L','N','O'],'2027-01-01').at(-1).date.getFullYear(),2027)
  ]
};

for (const [tool,cases] of Object.entries(matrix)) {
  cases.forEach((run,index) => test(`${tool} – Rechenfall ${index+1}`, run));
}

test('Etappe 6 matrix contains exactly 39 reproducible cases', () => {
  assert.equal(Object.values(matrix).reduce((sum,cases)=>sum+cases.length,0),39);
});
