(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;if(root)root.ShiftPlannerCore=api;})(typeof window!=='undefined'?window:null,function(){
  const DAY_MS=86400000;
  function parseDate(value){const match=/^(\d{4})-(\d{2})-(\d{2})$/.exec(value||'');if(!match)return null;const date=new Date(Number(match[1]),Number(match[2])-1,Number(match[3]));return Number.isNaN(date.getTime())?null:date;}
  function daysBetween(start,target){return Math.floor((Date.UTC(target.getFullYear(),target.getMonth(),target.getDate())-Date.UTC(start.getFullYear(),start.getMonth(),start.getDate()))/DAY_MS);}
  function positiveModulo(number,divisor){return((number%divisor)+divisor)%divisor;}
  function shiftForDate(rhythm,startValue,date){const start=startValue instanceof Date?startValue:parseDate(startValue);if(!start||!rhythm?.length)return null;return rhythm[positiveModulo(daysBetween(start,date),rhythm.length)];}
  function month(year,monthIndex,rhythm,startValue){const count=new Date(year,monthIndex+1,0).getDate();return Array.from({length:count},(_,index)=>{const date=new Date(year,monthIndex,index+1);return{date,shift:shiftForDate(rhythm,startValue,date)};});}
  return{parseDate,daysBetween,positiveModulo,shiftForDate,month};
});
