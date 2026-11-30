(()=>{'use strict';
const gates=[['manuscript','Final manuscript reviewed'],['metadata','Title, author, and description verified'],['cover','Cover artwork reviewed'],['format','PDF / EPUB / Kindle files checked'],['links','Table of contents and links tested'],['rights','Rights, sources, and permissions checked'],['pricing','Price and product details reviewed']];
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const csv=v=>{let s=String(v??'');if(/^[=+\-@\t\r]/.test(s))s="'"+s;return '"'+s.replace(/"/g,'""')+'"';};
function mount(){
 const root=document.querySelector('main');if(!root||!window.CreatorHub23||document.getElementById('releaseReport'))return;
 const section=document.createElement('section');section.id='releaseReport';
 section.innerHTML='<h2>Release quality report</h2><p>Read-only summary of release checklist progress. A complete checklist means ready for owner review, not approved or published.</p><button id="refreshReleaseReport" type="button">Refresh report</button> <button id="exportReleaseCsv" type="button">Export CSV</button> <button id="exportReleaseJson" type="button">Export JSON</button><div id="releaseReportSummary" aria-live="polite"></div><p id="releaseReportStatus" role="status"></p>';
 const prior=document.getElementById('releaseReadiness');if(prior)prior.after(section);else root.append(section);
 let snapshot=[];
 const status=t=>{document.getElementById('releaseReportStatus').textContent=t};
 async function build(){
  const data=await CreatorHub23.load(),checks=data.releaseChecks||{};
  snapshot=data.production.map(p=>{const saved=checks[p.id]||{},done=gates.filter(([k])=>saved[k]===true),missing=gates.filter(([k])=>saved[k]!==true);return{id:p.id,title:p.title,stage:p.stage,completed:done.length,total:gates.length,missing:missing.map(x=>x[1]),ready:missing.length===0}});
  const host=document.getElementById('releaseReportSummary');
  if(!snapshot.length){host.textContent='No ebooks in the production pipeline yet.';return}
  const ready=snapshot.filter(x=>x.ready).length,all=snapshot.reduce((n,x)=>n+x.completed,0),total=snapshot.length*gates.length;
  host.innerHTML='<p><strong>'+ready+'</strong> of '+snapshot.length+' ebooks have completed all '+gates.length+' checks · '+all+'/'+total+' checks complete overall</p>'+snapshot.map(x=>'<article><h3>'+esc(x.title)+'</h3><p>'+esc(x.stage)+' · '+x.completed+'/'+x.total+' checks · '+(x.ready?'Ready for owner review':'Checks remaining: '+x.missing.length)+'</p>'+(x.missing.length?'<details><summary>Show missing checks</summary><ul>'+x.missing.map(m=>'<li>'+esc(m)+'</li>').join('')+'</ul></details>':'')).join('');
  status('Report refreshed from local operations data. No records were changed.');
 }
 function download(name,type,body){const url=URL.createObjectURL(new Blob([body],{type})),a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}
 document.getElementById('refreshReleaseReport').addEventListener('click',()=>build().catch(e=>status(e.message||'Report refresh failed.')));
 document.getElementById('exportReleaseCsv').addEventListener('click',()=>{if(!snapshot.length)return status('Refresh the report and add an ebook first.');const rows=[['id','title','stage','checks_completed','checks_total','ready_for_owner_review','missing_checks'],...snapshot.map(x=>[x.id,x.title,x.stage,x.completed,x.total,x.ready?'yes':'no',x.missing.join('; ')])];download('gumroad-hub-release-readiness.csv','text/csv;charset=utf-8',rows.map(row=>row.map(csv).join(',')).join('\r\n'));status('CSV report exported.');});
 document.getElementById('exportReleaseJson').addEventListener('click',()=>{if(!snapshot.length)return status('Refresh the report and add an ebook first.');download('gumroad-hub-release-readiness.json','application/json',JSON.stringify({generatedAt:new Date().toISOString(),notice:'Readiness only; not approval or publication.',items:snapshot},null,2));status('JSON report exported.');});
 build().catch(e=>status(e.message||'Report could not be loaded.'));
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',mount,{once:true});else mount();
})();