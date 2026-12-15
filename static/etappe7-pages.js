(()=>{
  const icon='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4h14v16H5zM8 8h8M8 12h8M8 16h5"/></svg>';
  if(document.body.dataset.etappe7==='guide-index'){
    document.querySelectorAll('.guide-card-grid article').forEach(card=>{
      if(card.querySelector('.e7-icon'))return;
      const mark=document.createElement('span');mark.className='e7-icon';mark.innerHTML=icon;card.prepend(mark);
    });
  }
  if(document.body.dataset.etappe7==='app'){
    document.querySelectorAll('.feature').forEach(card=>{
      if(card.querySelector('.e7-icon'))return;
      const mark=document.createElement('span');mark.className='e7-icon';mark.innerHTML=icon;card.prepend(mark);
    });
  }
})();
