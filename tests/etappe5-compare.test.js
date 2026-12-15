const test = require('node:test');
const assert = require('node:assert/strict');
const core = require('../static/compare-shifts-core.js');

process.env.TZ = 'Europe/Berlin';
const date = value => new Date(`${value}T12:00:00`);

test('identical 4 early / 4 off rotations share four days per cycle', () => {
  const days = core.rangeDates(date('2026-06-01'), 8);
  assert.equal(core.sharedDates(days, [['E','E','E','E','O','O','O','O'],['E','E','E','E','O','O','O','O']], ['2026-06-01','2026-06-01']).length, 4);
});

test('opposing rotations have no shared day off', () => {
  const days = core.rangeDates(date('2026-06-01'), 8);
  assert.equal(core.sharedDates(days, [['E','E','E','E','O','O','O','O'],['O','O','O','O','L','L','L','L']], ['2026-06-01','2026-06-01']).length, 0);
});

test('different starts and long independent rotations stay aligned', () => {
  const cycles = [['E','E','L','L','N','O','O'],['L','L','L','N','N','O','O','O','E','E','O']];
  const starts = ['2026-01-30','2026-02-02'];
  const days = core.rangeDates(date('2026-01-25'), 180);
  const expected = days.filter(day => {
    const serial = d => Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 86400000;
    const startSerial = value => Date.parse(`${value}T00:00:00Z`) / 86400000;
    return cycles.every((cycle,index) => cycle[((serial(day)-startSerial(starts[index]))%cycle.length+cycle.length)%cycle.length] === 'O');
  });
  assert.deepEqual(core.sharedDates(days, cycles, starts).map(core.calendarDay), expected.map(core.calendarDay));
});

test('leap day and month boundaries are calendar-day safe', () => {
  const days = core.rangeDates(date('2028-02-27'), 5);
  assert.deepEqual(days.map(d => [d.getFullYear(),d.getMonth()+1,d.getDate()]), [[2028,2,27],[2028,2,28],[2028,2,29],[2028,3,1],[2028,3,2]]);
});

test('next shared day never precedes today', () => {
  const today = date('2026-12-15');
  const next = core.nextSharedDate(today, [['E','O'],['E','O']], ['2026-12-14','2026-12-14']);
  assert.ok(core.calendarDay(next) >= core.calendarDay(today));
  assert.equal(core.calendarDay(next), core.calendarDay(date('2026-12-15')));
});

test('shared weekend belongs to the month of its Saturday', () => {
  const alwaysOff = [['O'],['O']];
  assert.equal(core.sharedWeekendCount(2026, 7, alwaysOff, ['2026-01-01','2026-01-01']), 5);
});
