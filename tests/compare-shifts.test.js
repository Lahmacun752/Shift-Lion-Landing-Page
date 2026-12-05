const assert = require('node:assert/strict');
const { cycleValue } = require('../static/compare-shifts.js');

process.env.TZ = 'Europe/Berlin';
const localDate = value => new Date(`${value}T00:00:00`);
const sharedDates = (startA, cycleA, startB, cycleB, dates) => dates.filter(value => {
  const date = localDate(value);
  return cycleValue(cycleA, startA, date) === 'O' && cycleValue(cycleB, startB, date) === 'O';
});

assert.deepEqual(
  sharedDates('2027-03-27',['E','O'],'2027-03-27',['E','O'],['2027-03-27','2027-03-28','2027-03-29','2027-03-30','2027-03-31']),
  ['2027-03-28','2027-03-30'],
  'DST start must not shift the calendar-day position'
);
assert.deepEqual(
  sharedDates('2027-10-30',['E','O'],'2027-10-30',['E','O'],['2027-10-30','2027-10-31','2027-11-01','2027-11-02']),
  ['2027-10-31','2027-11-02'],
  'DST end and month boundary must keep alternating days'
);
assert.equal(cycleValue(['E','L','O'],'2027-05-10',localDate('2027-05-09')),'O','day before start must wrap backwards');
assert.equal(cycleValue(['E','L','O'],'2027-05-10',localDate('2027-05-10')),'E','start date must remain cycle day 1');
assert.equal(cycleValue(['E','O'],'',localDate('2027-03-28')),null,'empty start date must be invalid');

console.log('compare-shifts: calendar-day regression tests passed');
