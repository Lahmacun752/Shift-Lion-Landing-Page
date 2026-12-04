const assert = require('node:assert/strict');
const places = require('../static/local-holiday-places.js');
const holidays = require('../static/german-holidays.js');

assert.equal(places.BAVARIA.length, 1708);
const augsburg = places.byId('09761000');
assert.equal(augsburg.name, 'Augsburg');
assert.equal(augsburg.assumptionDay, true);
assert.equal(holidays.getHoliday(new Date(2027, 7, 8), 'BY', {augsburg: true}).name, 'Augsburger Friedensfest');
assert.equal(holidays.getHoliday(new Date(2027, 7, 15), 'BY', {assumptionDay: true}).name, 'Mariä Himmelfahrt');
assert.ok(places.SAXONY.includes('Wittichenau'));
assert.equal(holidays.getHoliday(new Date(2027, 4, 27), 'SN', {corpusChristi: true}).name, 'Fronleichnam');

console.log('local-holiday-places: all tests passed');
