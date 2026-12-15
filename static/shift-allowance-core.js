(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;if(root)root.ShiftAllowanceCore=api;})(typeof window!=='undefined'?window:null,function(){
  function value(input){const number=Number(input);return Number.isFinite(number)&&number>=0?number:0;}
  function allowance(hourlyWage,hours,rate){return value(hourlyWage)*value(hours)*(value(rate)/100);}
  function calculate(input={}){
    const hourlyWage=value(input.hourlyWage),totalHours=value(input.totalHours),flatAllowance=value(input.flatAllowance);
    const result={base:hourlyWage*totalHours};
    result.night=allowance(hourlyWage,input.nightHours,input.nightRate);
    result.late=allowance(hourlyWage,input.lateHours,input.lateRate);
    result.sunday=allowance(hourlyWage,input.sundayHours,input.sundayRate);
    result.holiday=allowance(hourlyWage,input.holidayHours,input.holidayRate);
    result.other=allowance(hourlyWage,input.otherHours,input.otherRate);
    result.flat=flatAllowance;
    result.allowances=result.night+result.late+result.sunday+result.holiday+result.other+result.flat;
    result.total=result.base+result.allowances;
    return result;
  }
  return{value,allowance,calculate};
});
