(()=>{
  if(document.body.dataset.etappe6Layout!=='split')return;
  const calculator=document.querySelector('.calculator');
  if(!calculator)return;
  setTimeout(()=>{
    const result=calculator.querySelector('.summary,.results,[class*="result-summary"]');
    if(!result||result.closest('.etappe6-result-column'))return;
    const column=document.createElement('div');
    column.className='etappe6-result-column';
    result.insertAdjacentElement('beforebegin',column);
    column.append(result);
    const actions=calculator.querySelector('.result-share,.result-actions,.tool-result-actions');
    if(actions)column.append(actions);
    const app=calculator.querySelector('.app-cta,.result-download-cta,.result-app-card');
    if(app)column.append(app);
  },0);
})();
