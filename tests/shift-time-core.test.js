const assert = require('node:assert/strict');
const { calculateShift } = require('../static/shift-time-core.js');

function close(actual, expected) {
  assert.ok(Math.abs(actual - expected) < 0.001, `${actual} !== ${expected}`);
}

let result = calculateShift({ date: '2026-12-06', start: '08:00', end: '16:00', breakStart: '12:00', breakMinutes: 30 });
close(result.paidMinutes, 450);
close(result.sundayMinutes, 450);

result = calculateShift({ date: '2026-12-05', start: '22:00', end: '06:00', breakStart: '02:00', breakMinutes: 30 });
close(result.paidMinutes, 450);
close(result.sundayMinutes, 330);
close(result.nightMinutes, 450);

result = calculateShift({ date: '2026-12-06', start: '22:00', end: '06:00', breakStart: '02:00', breakMinutes: 30 });
close(result.sundayMinutes, 120);
close(result.nightMinutes, 450);

result = calculateShift({ date: '2026-12-31', start: '22:00', end: '06:00', breakStart: '02:00', breakMinutes: 30 });
close(result.paidMinutes, 450);

result = calculateShift({ date: '2027-10-02', start: '22:00', end: '06:00', breakStart: '02:00', breakMinutes: 30, nightStart:'22:00', nightEnd:'06:00', holidayDates:['2027-10-03'] });
close(result.holidayMinutes,330);
close(result.nightHolidayMinutes,330);

assert.throws(() => calculateShift({ date: '2026-12-06', start: '08:00', end: '16:00', breakMinutes: 30 }), /missing-break-start/);
assert.throws(() => calculateShift({ date: '2026-12-06', start: '08:00', end: '16:00', breakStart: '17:00', breakMinutes: 30 }), /break-outside-shift/);

console.log('shift-time-core: all tests passed');
