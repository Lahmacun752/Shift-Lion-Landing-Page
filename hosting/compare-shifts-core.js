(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;if(root)root.CompareShiftsCore=api;})(typeof window!=='undefined'?window:null,function(){
  const DAY_MS=86400000;
  function parseDateValue(value){const match=/^(\d{4})-(\d{2})-(\d{2})$/.exec(value||'');if(!match)return null;const year=Number(match[1]),month=Number(match[2])-1,day=Number(match[3]),utc=Date.UTC(year,month,day),parsed=new Date(utc);if(parsed.getUTCFullYear()!==year||parsed.getUTCMonth()!==month||parsed.getUTCDate()!==day)return null;return utc/DAY_MS;}
  function calendarDay(date){return Date.UTC(date.getFullYear(),date.getMonth(),date.getDate())/DAY_MS;}
  function cycleValue(cycle,startValue,date){const startDay=parseDateValue(startValue);if(startDay===null||!cycle.length)return null;const diff=calendarDay(date)-startDay;return cycle[((diff%cycle.length)+cycle.length)%cycle.length];}
  return{parseDateValue,calendarDay,cycleValue};
});
