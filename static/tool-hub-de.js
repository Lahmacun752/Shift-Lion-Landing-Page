(()=>{
  const search=document.querySelector('#toolSearch'),clearSearch=document.querySelector('#clearSearch'),resetFilters=document.querySelector('#resetFilters'),buttons=[...document.querySelectorAll('.filter')],cards=[...document.querySelectorAll('.tool-card')],count=document.querySelector('#resultCount'),empty=document.querySelector('.empty');
  let category='all';
  const normalize=value=>(value||'').toLocaleLowerCase('de').normalize('NFD').replace(/[\u0300-\u036f]/g,'');
  const update=()=>{const query=normalize(search?.value.trim());let shown=0;cards.forEach(card=>{const categories=(card.dataset.category||'').split(/\s+/),searchable=normalize(`${card.textContent} ${card.dataset.search||''}`),visible=(category==='all'||categories.includes(category))&&(!query||searchable.includes(query));card.hidden=!visible;if(visible)shown++;});if(count)count.textContent=count.dataset.template.replace('{count}',shown).replace('{total}',cards.length);empty?.classList.toggle('visible',shown===0);if(clearSearch)clearSearch.hidden=!search?.value;};
  const chooseCategory=next=>{category=next;buttons.forEach(button=>{const active=button.dataset.category===category;button.classList.toggle('active',active);button.setAttribute('aria-pressed',String(active));});update();};
  const reset=()=>{if(search)search.value='';chooseCategory('all');search?.focus();};
  search?.addEventListener('input',update);clearSearch?.addEventListener('click',()=>{if(search)search.value='';update();search?.focus();});resetFilters?.addEventListener('click',reset);buttons.forEach(button=>button.addEventListener('click',()=>chooseCategory(button.dataset.category)));update();
})();
document.querySelector('#toolSearch')?.setAttribute('aria-label','Tools durchsuchen');
