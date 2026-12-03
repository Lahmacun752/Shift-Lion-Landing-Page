(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.SfnTaxCore=api})(typeof globalThis!=='undefined'?globalThis:this,function(){
  function splitSegments(segments){
    return segments.reduce((sum,segment)=>{
      const actual=Math.max(0,Number(segment.actual)||0),taxCap=Math.max(0,Number(segment.taxCap)||0),svCap=Math.max(0,Number(segment.svCap)||0);
      const taxFree=Math.min(actual,taxCap),svFree=Math.min(actual,taxCap,svCap);
      sum.total+=actual;sum.taxFree+=taxFree;sum.taxable+=actual-taxFree;sum.svFree+=svFree;sum.svLiable+=actual-svFree;return sum;
    },{total:0,taxFree:0,taxable:0,svFree:0,svLiable:0});
  }
  function caps(minutes,wage,rate){const hours=Math.max(0,minutes)/60;return{taxCap:hours*Math.min(Math.max(0,wage),50)*rate/100,svCap:hours*Math.min(Math.max(0,wage),25)*rate/100}}
  return{splitSegments,caps};
});
