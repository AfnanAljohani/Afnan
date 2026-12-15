/* /ideas: gallery from data/ideas.json with search and filters */
(() => {
'use strict';
const C = window.CLUB, $ = s => document.querySelector(s), esc = C.esc;
const SECTORS = {energy:'الطاقة', water:'المياه', health:'الصحة', education:'التعليم', industry:'الصناعة', environment:'البيئة', community:'المجتمع'};
const STAGES = {idea:['فكرة',1], prototype:['نموذج أولي',2], project:['مشروع',3]};
const DEPT = {Projects:['AI Forge · المشاريع','#e7b85c'], Visions:['Visions · الرؤى','#22b0ad']};
let IDEAS = [], fS = 'all', fT = 'all', q = '';
const chips = (box, map, cur, key) => { $(box).innerHTML = [['all','الكل'], ...Object.entries(map).map(([k,v]) => [k, Array.isArray(v) ? v[0] : v])].map(([k,l]) => `<button class="chip" type="button" data-${key}="${k}" aria-pressed="${k === cur}">${l}</button>`).join(''); };
function render(){
  const n = s => String(s).toLowerCase();
  const list = IDEAS.filter(i => (fS === 'all' || i.sector === fS) && (fT === 'all' || i.stage === fT) && (!q || n([i.title, i.problem, i.solution, SECTORS[i.sector]].join(' ')).includes(q)));
  $('#ideaGrid').innerHTML = list.length ? list.map((i, k) => {
    const st = STAGES[i.stage] || ['—', 0], dp = DEPT[i.department] || [i.department, '#22b0ad'];
    return `<article class="panel idea reveal" style="--k:${dp[1]}"><div class="top"><span class="num">${String(k+1).padStart(2,'0')}</span><span class="tag">${esc(SECTORS[i.sector] || i.sector)}</span>${i.example ? '<span class="tag ex">مثال</span>' : ''}</div>
      <h3>${esc(i.title)}</h3><dl><dt>المشكلة</dt><dd>${esc(i.problem)}</dd><dt>الحل</dt><dd>${esc(i.solution)}</dd></dl>
      <div class="meta"><span class="stage" aria-label="المرحلة: ${st[0]}"><i class="${st[1]>=1?'on':''}"></i><i class="${st[1]>=2?'on':''}"></i><i class="${st[1]>=3?'on':''}"></i> ${st[0]}</span><span class="ltr dept">${esc(dp[0])}</span></div></article>`;
  }).join('') : '<p class="empty" style="grid-column:1/-1">ما فيه أفكار تطابق البحث حاليًا.</p>';
  C.reveal($('#ideaGrid'));
}
chips('#fSector', SECTORS, fS, 's'); chips('#fStage', STAGES, fT, 't');
$('#fSector').addEventListener('click', e => { const b = e.target.closest('[data-s]'); if (!b) return; fS = b.dataset.s; document.querySelectorAll('#fSector .chip').forEach(x => x.setAttribute('aria-pressed', x === b)); render(); });
$('#fStage').addEventListener('click', e => { const b = e.target.closest('[data-t]'); if (!b) return; fT = b.dataset.t; document.querySelectorAll('#fStage .chip').forEach(x => x.setAttribute('aria-pressed', x === b)); render(); });
$('#ideaSearch').addEventListener('input', e => { q = e.target.value.trim().toLowerCase(); render(); });
C.getJSON('/data/ideas.json').then(d => {
  IDEAS = Array.isArray(d.ideas) ? d.ideas : [];
  if (IDEAS.some(i => i.example)) { const n = $('#ideasNote'); n.hidden = false; n.textContent = 'البطاقات الحالية أمثلة توضيحية فقط، وتُستبدل بأفكار الأعضاء الحقيقية بعد موافقة أصحابها.'; }
  render();
}).catch(() => { $('#ideaGrid').innerHTML = '<p class="empty">تعذّر تحميل الأفكار حاليًا.</p>'; });
})();
