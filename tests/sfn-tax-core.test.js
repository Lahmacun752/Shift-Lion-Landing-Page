const assert=require('node:assert/strict');
const {splitSegments,caps}=require('../static/sfn-tax-core.js');
let cap=caps(60,20,125),result=splitSegments([{actual:25,...cap}]);
assert.deepEqual(result,{total:25,taxFree:25,taxable:0,svFree:25,svLiable:0});
cap=caps(60,60,125);result=splitSegments([{actual:75,...cap}]);
assert.equal(result.taxFree,62.5);assert.equal(result.taxable,12.5);assert.equal(result.svFree,31.25);assert.equal(result.svLiable,43.75);
console.log('sfn-tax-core: all tests passed');
