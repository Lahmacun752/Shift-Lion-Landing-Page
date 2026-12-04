(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.MonthlyShiftCore=api})(typeof globalThis!=='undefined'?globalThis:this,function(){
  const normalizeCycle=value=>String(value||'').split(',').map(item=>item.trim().toUpperCase()).filter(Boolean);
  const tokenForDate=(tokens,reference,date)=>{const diff=Math.round((Date.UTC(date.getFullYear(),date.getMonth(),date.getDate())-Date.UTC(reference.getFullYear(),reference.getMonth(),reference.getDate()))/86400000);return tokens[((diff%tokens.length)+tokens.length)%tokens.length]};
  const datesForMonth=(year,month)=>Array.from({length:new Date(year,month+1,0).getDate()},(_,index)=>new Date(year,month,index+1));
  return{normalizeCycle,tokenForDate,datesForMonth};
});
