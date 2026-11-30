(()=>{'use strict';
const gates=[
 ['manuscript','Final manuscript reviewed'],
 ['metadata','Title, author, and description verified'],
 ['cover','Cover artwork reviewed'],
 ['format','PDF / EPUB / Kindle files checked'],
 ['links','Table of contents and links tested'],
 ['rights','Rights, sources, and permissions checked'],
 ['pricing','Price and product details reviewed']
];
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function mount(){
 const root=document.querySelector('main');
 if(!root||!window.CreatorHub23||document.getElementById('releaseReadiness'))return;
 const section=document.createElement('section');section.id='releaseReadiness';
 section.innerHTML='<h2>Release readiness checklist</h2><p>Track editorial and product QA for each item in the production pipeline. Checks are stored in the existing local operations record. Completing this checklist does not approve or publish a product.</p><div id="releaseItems"></div><p id="releaseStatus" role="status" aria-live="polite"></p>';
 const campaign=root.querySelector('section');if(campaign)campaign.before(section);else root.append(section);
 const status=t=>{document.getElementById('releaseStatus').textContent=t};
 async function render(){
  const state=await CreatorHub23.load();state.releaseChecks=state.releaseChecks||{};
  const host=document.getElementById('releaseItems');
  if(!state.production.length){host.textContent='Add an ebook to the production pipeline to begin its checklist.';return}
  host.innerHTML=state.production.map(item=>{
   const saved=state.releaseChecks[item.id]||{};
   const count=gates.filter(([key])=>saved[key]===true).length;
   return '<article class="release-item" data-product="'+esc(item.id)+'"><h3>'+esc(item.title)+'</h3><p>Pipeline stage: '+esc(item.stage)+' · '+count+'/'+gates.length+' checks complete</p>'+gates.map(([key,label])=>'<label><input type="checkbox" data-gate="'+key+'" '+(saved[key]===true?'checked':'')+'> '+label+'</label><br>').join('')+'</article>';
  }).join('');
 }
 document.getElementById('releaseItems').addEventListener('change',async e=>{
  const gate=e.target.dataset.gate,card=e.target.closest('[data-product]');
  if(!gate||!card)return;
  try{
   const state=await CreatorHub23.load();state.releaseChecks=state.releaseChecks||{};
   const item=state.production.find(p=>p.id===card.dataset.product);if(!item)throw Error('Production item no longer exists.');
   state.releaseChecks[item.id]=state.releaseChecks[item.id]||{};
   if(e.target.checked)state.releaseChecks[item.id][gate]=true;else delete state.releaseChecks[item.id][gate];
   await CreatorHub23.save(state);await render();status('Checklist saved locally. Production stage and approval status were not changed.');
  }catch(err){e.target.checked=!e.target.checked;status(err.message||'Could not save checklist.')}
 });
 render().catch(e=>status(e.message||'Could not load release checklist.'));
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',mount,{once:true});else mount();
})();