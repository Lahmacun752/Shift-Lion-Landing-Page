const assert=require('node:assert/strict');
const core=require('../static/shift-planner-core.js');
const rhythm=['Früh','Spät','Frei','Nacht'];
assert.equal(core.shiftForDate(rhythm,'2026-06-01',new Date(2026,5,1)),'Früh');
assert.equal(core.shiftForDate(rhythm,'2026-06-01',new Date(2026,5,3)),'Frei');
assert.equal(core.shiftForDate(rhythm,'2026-06-01',new Date(2026,4,31)),'Nacht');
assert.equal(core.month(2026,5,rhythm,'2026-06-01').length,30);
console.log('shift-planner-core: shared calendar tests passed');
