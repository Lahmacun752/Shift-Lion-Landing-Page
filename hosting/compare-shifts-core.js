(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;if(root)root.CompareShiftsCore=api;})(typeof window!=='undefined'?window:null,function(){
  const DAY_MS=86400000;
  function parseDateValue(value){const match=/^(\d{4})-(\d{2})-(\d{2})$/.exec(value||'');if(!match)return null;const year=Number(match[1]),month=Number(match[2])-1,day=Number(match[3]),utc=Date.UTC(year,month,day),parsed=new Date(utc);if(parsed.getUTCFullYear()!==year||parsed.getUTCMonth()!==month||parsed.getUTCDate()!==day)return null;return utc/DAY_MS;}
  function calendarDay(date){return Date.UTC(date.getFullYear(),date.getMonth(),date.getDate())/DAY_MS;}
  function cycleValue(cycle,startValue,date){const startDay=parseDateValue(startValue);if(startDay===null||!cycle.length)return null;const diff=calendarDay(date)-startDay;return cycle[((diff%cycle.length)+cycle.length)%cycle.length];}
  function addDays(date,amount){return new Date(date.getFullYear(),date.getMonth(),date.getDate()+amount);}
  function startOfWeek(date){const day=(date.getDay()+6)%7;return addDays(date,-day);}
  function rangeDates(start,count){return Array.from({length:Math.max(0,count)},(_,index)=>addDays(start,index));}
  function isSharedOff(date,cycles,startValues){return cycleValue(cycles[0],startValues[0],date)==='O'&&cycleValue(cycles[1],startValues[1],date)==='O';}
  function sharedDates(dates,cycles,startValues){return dates.filter(date=>isSharedOff(date,cycles,startValues));}
  function sharedWeekendCount(year,month,cycles,startValues){const days=new Date(year,month+1,0).getDate();let total=0;for(let day=1;day<=days;day++){const saturday=new Date(year,month,day);if(saturday.getDay()===6&&isSharedOff(saturday,cycles,startValues)&&isSharedOff(addDays(saturday,1),cycles,startValues))total++;}return total;}
  function nextSharedDate(from,cycles,startValues,maxDays=3660){for(let index=0;index<=maxDays;index++){const date=addDays(from,index);if(isSharedOff(date,cycles,startValues))return date;}return null;}
  return{parseDateValue,calendarDay,cycleValue,addDays,startOfWeek,rangeDates,isSharedOff,sharedDates,sharedWeekendCount,nextSharedDate};
});
