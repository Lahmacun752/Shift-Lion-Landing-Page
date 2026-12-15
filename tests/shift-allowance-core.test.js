const assert=require('node:assert/strict');
const core=require('../static/shift-allowance-core.js');
const result=core.calculate({hourlyWage:20,totalHours:160,nightHours:56,nightRate:25,sundayHours:16,sundayRate:50,holidayHours:6,holidayRate:100});
assert.deepEqual({base:result.base,night:result.night,sunday:result.sunday,holiday:result.holiday,allowances:result.allowances,total:result.total},{base:3200,night:280,sunday:160,holiday:120,allowances:560,total:3760});
assert.equal(core.allowance(20,8,25),40);
console.log('shift-allowance-core: shared calculation tests passed');
