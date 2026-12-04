(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.ShiftTimeCore = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  const MINUTE = 60000;

  function parseDateTime(date, time) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || !/^\d{2}:\d{2}$/.test(time)) return null;
    const value = new Date(`${date}T${time}:00`);
    return Number.isFinite(value.getTime()) ? value : null;
  }

  function nextMidnight(value) {
    return new Date(value.getFullYear(), value.getMonth(), value.getDate() + 1);
  }

  function overlapMinutes(startA, endA, startB, endB) {
    return Math.max(0, Math.min(endA, endB) - Math.max(startA, startB)) / MINUTE;
  }

  function intervalMinutesForWeekday(start, end, weekday) {
    let cursor = new Date(start.getFullYear(), start.getMonth(), start.getDate());
    let minutes = 0;
    while (cursor < end) {
      const boundary = nextMidnight(cursor);
      if (cursor.getDay() === weekday) minutes += overlapMinutes(start, end, cursor, boundary);
      cursor = boundary;
    }
    return minutes;
  }

  function intervalMinutesForDateKeys(start, end, dateKeys) {
    const wanted = new Set(dateKeys || []);
    let cursor = new Date(start.getFullYear(), start.getMonth(), start.getDate());
    let minutes = 0;
    while (cursor < end) {
      const boundary = nextMidnight(cursor);
      const key = `${cursor.getFullYear()}-${String(cursor.getMonth()+1).padStart(2,'0')}-${String(cursor.getDate()).padStart(2,'0')}`;
      if (wanted.has(key)) minutes += overlapMinutes(start,end,cursor,boundary);
      cursor = boundary;
    }
    return minutes;
  }

  function recurringWindowMinutes(start, end, windowStart, windowEnd) {
    const startParts = windowStart.split(':').map(Number);
    const endParts = windowEnd.split(':').map(Number);
    if (startParts.length !== 2 || endParts.length !== 2 || startParts.some(Number.isNaN) || endParts.some(Number.isNaN)) return 0;
    let cursor = new Date(start.getFullYear(), start.getMonth(), start.getDate() - 1);
    const last = nextMidnight(end);
    let minutes = 0;
    while (cursor <= last) {
      const windowFrom = new Date(cursor.getFullYear(), cursor.getMonth(), cursor.getDate(), startParts[0], startParts[1]);
      let windowTo = new Date(cursor.getFullYear(), cursor.getMonth(), cursor.getDate(), endParts[0], endParts[1]);
      if (windowTo <= windowFrom) windowTo.setDate(windowTo.getDate() + 1);
      minutes += overlapMinutes(start, end, windowFrom, windowTo);
      cursor.setDate(cursor.getDate() + 1);
    }
    return minutes;
  }

  function recurringWindowMinutesForDateKeys(start,end,windowStart,windowEnd,dateKeys){
    const wanted=new Set(dateKeys||[]);let cursor=new Date(start.getFullYear(),start.getMonth(),start.getDate()),minutes=0;
    while(cursor<end){const boundary=nextMidnight(cursor),key=`${cursor.getFullYear()}-${String(cursor.getMonth()+1).padStart(2,'0')}-${String(cursor.getDate()).padStart(2,'0')}`;
      if(wanted.has(key)){const from=new Date(Math.max(start,cursor)),to=new Date(Math.min(end,boundary));minutes+=recurringWindowMinutes(from,to,windowStart,windowEnd)}cursor=boundary}
    return minutes;
  }

  function calculateShift(options) {
    const start = parseDateTime(options.date, options.start);
    let end = parseDateTime(options.date, options.end);
    if (!start || !end) throw new Error('invalid-date-time');
    if (end <= start) end.setDate(end.getDate() + 1);
    const grossMinutes = (end - start) / MINUTE;
    if (grossMinutes <= 0 || grossMinutes > 24 * 60) throw new Error('invalid-duration');

    const breakMinutes = Math.max(0, Number(options.breakMinutes) || 0);
    let breakStart = null;
    let breakEnd = null;
    if (breakMinutes > 0) {
      breakStart = parseDateTime(options.date, options.breakStart || '');
      if (!breakStart) throw new Error('missing-break-start');
      if (breakStart < start) breakStart.setDate(breakStart.getDate() + 1);
      breakEnd = new Date(breakStart.getTime() + breakMinutes * MINUTE);
      if (breakStart < start || breakEnd > end) throw new Error('break-outside-shift');
    }

    const deductBreak = (minutesForInterval) => {
      if (!breakStart) return minutesForInterval;
      return Math.max(0, minutesForInterval - overlapMinutes(start, end, breakStart, breakEnd));
    };
    const sundayGross = intervalMinutesForWeekday(start, end, 0);
    const sundayBreak = breakStart ? intervalMinutesForWeekday(breakStart, breakEnd, 0) : 0;
    const nightGross = recurringWindowMinutes(start, end, options.nightStart || '22:00', options.nightEnd || '06:00');
    const nightBreak = breakStart ? recurringWindowMinutes(breakStart, breakEnd, options.nightStart || '22:00', options.nightEnd || '06:00') : 0;
    const holidayGross = intervalMinutesForDateKeys(start,end,options.holidayDates);
    const holidayBreak = breakStart ? intervalMinutesForDateKeys(breakStart,breakEnd,options.holidayDates) : 0;
    const nightHolidayGross=recurringWindowMinutesForDateKeys(start,end,options.nightStart||'22:00',options.nightEnd||'06:00',options.holidayDates);
    const nightHolidayBreak=breakStart?recurringWindowMinutesForDateKeys(breakStart,breakEnd,options.nightStart||'22:00',options.nightEnd||'06:00',options.holidayDates):0;

    return {
      start,
      end,
      grossMinutes,
      paidMinutes: grossMinutes - breakMinutes,
      sundayMinutes: Math.max(0, sundayGross - sundayBreak),
      nightMinutes: Math.max(0, nightGross - nightBreak),
      holidayMinutes: Math.max(0, holidayGross - holidayBreak),
      nightHolidayMinutes:Math.max(0,nightHolidayGross-nightHolidayBreak),
      breakMinutes,
      breakStart,
      breakEnd,
    };
  }

  return { calculateShift, intervalMinutesForWeekday, intervalMinutesForDateKeys, overlapMinutes, recurringWindowMinutes, recurringWindowMinutesForDateKeys };
});
