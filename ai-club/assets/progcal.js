/* /calendar: dropdown switch (general | AI program) + the AI program calendar */
(() => {
'use strict';
const C = window.CLUB, $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], esc = C.esc;
const dd = $('#calDD'); if (!dd) return;
const btn = dd.querySelector('.dd-btn');
let loaded = false;
const LABEL = {general: 'التقويم العام', program: 'تقويم برنامج الذكاء الاصطناعي'};
function setView(v, user){
  $$('[data-view-pane]').forEach(p => { p.hidden = p.dataset.viewPane !== v; });
  $$('.dd-menu [data-view]').forEach(o => o.setAttribute('aria-selected', o.dataset.view === v));
  $('#ddLabel').textContent = LABEL[v]; dd.dataset.view = v;
  if (v === 'program' && !loaded) { loaded = true; init(); }
  if (user) try { history.replaceState(null, '', v === 'program' ? '#program' : location.pathname); } catch (e) {}
}
const close = () => { dd.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); };
btn.addEventListener('click', e => { e.stopPropagation(); const o = !dd.classList.contains('open'); dd.classList.toggle('open', o); btn.setAttribute('aria-expanded', String(o)); if (o) dd.querySelector('[aria-selected="true"]')?.focus(); });
dd.querySelectorAll('[data-view]').forEach(o => {
  o.tabIndex = 0;
  const pick = () => { setView(o.dataset.view, true); close(); btn.focus(); };
  o.addEventListener('click', e => { e.stopPropagation(); pick(); });
  o.addEventListener('keydown', e => {
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(); }
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); (e.key === 'ArrowDown' ? o.nextElementSibling : o.previousElementSibling)?.focus(); }
    if (e.key === 'Escape') { close(); btn.focus(); }
  });
});
document.addEventListener('click', close);
setView(location.hash === '#program' ? 'program' : 'general');

/* ---------- AI program calendar ---------- */
const UNIT = {'AIT-101':'#26B8B0','AIT-102':'#E5484D','AIT-103':'#5AA9E6','AIT-104':'#3D8BFF','AIT-105':'#9B7BFF','AIT-106':'#3DD68C','AIT-107':'#F2703D','AIT-108':'#EDBB5C','AIT-109':'#E36FB0','AIT-110':'#5FE0D6','AIT-111':'#C9A8FF','SFT-101':'#a78bfa'};
const ucol = u => UNIT[u] || '#93A4BC';
const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const today = C.today(), tk = iso(today);
const DAYS = ['الأحد','الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت'];
let hjDay = null, hjMon = null;
try { hjDay = new Intl.DateTimeFormat('ar-SA-u-ca-islamic-umalqura-nu-latn', {day: 'numeric'}); hjMon = new Intl.DateTimeFormat('ar-SA-u-ca-islamic-umalqura-nu-latn', {month: 'long', year: 'numeric'}); } catch (e) {}
const TICK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>';
let PLAN = {}, HOL = [], MONTHS = [], cur = null, sel = null;
const isExam = r => !!r && /^Exam/.test(r[2]);
const isProj = r => !!r && r[3] === 'SFT-101';
const holOf = k => HOL.find(h => k >= h.from && k <= h.to);
const examNo = r => r[2].replace(/\D/g, '');
const topic = r => r[4] || (isExam(r) ? r[2] : '');
const mKey = d => d.getFullYear() * 12 + d.getMonth();

function init(){
  C.getJSON('/data/program.json').then(d => {
    (d.sessions || []).forEach(r => { PLAN[r[0]] = r; });
    HOL = d.holidays || [];
    const s = C.D(d.start), e = C.D(d.end);
    for (let m = new Date(s.getFullYear(), s.getMonth(), 1); m <= e; m = new Date(m.getFullYear(), m.getMonth() + 1, 1)) MONTHS.push(m);
    jump(today);
    $('#pgPrev').addEventListener('click', () => step(-1));
    $('#pgNext').addEventListener('click', () => step(1));
    $('#pgToday').addEventListener('click', () => jump(today));
  }).catch(() => { $('#pgCells').innerHTML = '<p class="empty">تعذّر تحميل تقويم البرنامج حاليًا.</p>'; });
}
function clampMonth(d){
  const k = mKey(d), first = MONTHS[0], last = MONTHS[MONTHS.length - 1];
  if (k < mKey(first)) return first; if (k > mKey(last)) return last;
  return new Date(d.getFullYear(), d.getMonth(), 1);
}
function firstDayIn(m){
  const ks = Object.keys(PLAN).filter(k => { const d = C.D(k); return d.getFullYear() === m.getFullYear() && d.getMonth() === m.getMonth(); }).sort();
  return ks[0] || iso(m);
}
function jump(d){ cur = clampMonth(d); const t = iso(d); sel = (mKey(d) === mKey(cur)) ? t : firstDayIn(cur); render(true); }
function step(n){ const i = MONTHS.findIndex(m => mKey(m) === mKey(cur)) + n; if (i < 0 || i >= MONTHS.length) return; cur = MONTHS[i]; sel = mKey(today) === mKey(cur) ? tk : firstDayIn(cur); render(true); }
function monthRows(m){
  return Object.keys(PLAN).filter(k => { const d = C.D(k); return d.getFullYear() === m.getFullYear() && d.getMonth() === m.getMonth(); }).sort().map(k => PLAN[k]);
}
function render(scroll){
  const y = cur.getFullYear(), mo = cur.getMonth(), last = new Date(y, mo + 1, 0);
  $('#pgMonthTitle').textContent = `${C.MONTHS[mo]} ${y}`;
  $('#pgHijri').textContent = hjMon ? `${hjMon.format(cur)} – ${hjMon.format(last)}`.replace(/ هـ/g, '') + ' هـ' : '';
  $('#pgPrev').disabled = mKey(cur) === mKey(MONTHS[0]);
  $('#pgNext').disabled = mKey(cur) === mKey(MONTHS[MONTHS.length - 1]);
  /* month chips */
  $('#pgMonths').innerHTML = MONTHS.map(m => {
    const rows = monthRows(m), units = [...new Set(rows.filter(r => !isExam(r)).map(r => r[3]).filter(Boolean))].slice(0, 3);
    const dots = units.map(u => `<i style="background:${ucol(u)}"></i>`).join('') + (rows.some(isExam) ? '<i class="ex"></i>' : '');
    const on = mKey(m) === mKey(cur), now = mKey(m) === mKey(today);
    return `<button type="button" role="tab" class="pm${on ? ' on' : ''}${now ? ' now' : ''}" aria-selected="${on}" data-m="${iso(m)}"><b>${C.MONTHS[m.getMonth()]}</b><small>${m.getFullYear()}</small><span class="pm-dots">${dots}</span></button>`;
  }).join('');
  $$('#pgMonths .pm').forEach(b => b.addEventListener('click', () => { cur = C.D(b.dataset.m); sel = mKey(today) === mKey(cur) ? tk : firstDayIn(cur); render(true); }));
  if (scroll) { const on = $('#pgMonths .pm.on'); if (on) on.parentElement.scrollTo({left: on.offsetLeft - on.parentElement.clientWidth / 2 + on.clientWidth / 2, behavior: 'smooth'}); }
  /* grid */
  const start = new Date(y, mo, 1 - new Date(y, mo, 1).getDay());
  const end = new Date(y, mo, last.getDate() + (6 - last.getDay()));
  let h = '';
  for (let d = new Date(start); d <= end; d.setDate(d.getDate() + 1)) {
    const k = iso(d), r = PLAN[k], hol = holOf(k), ex = isExam(r) && !hol, pj = isProj(r) && !hol, wd = d.getDay();
    const cls = ['pc', d.getMonth() !== mo ? 'other' : '', k === tk ? 'today' : '', k < tk ? 'past' : '', wd > 4 ? 'we' : '', hol ? 'hol' : '', ex ? 'exam' : '', pj ? 'pjd' : '', r && !hol && !ex ? 'has' : '', k === sel ? 'sel' : ''].filter(Boolean).join(' ');
    let inner = `<span class="pc-top"><b>${d.getDate()}</b><small>${hjDay ? hjDay.format(d) : ''}</small></span>`;
    if (hol) inner += `<em class="pc-hol">${esc(hol.name)}</em>`;
    else if (ex) inner += `<span class="pc-ex">اختبار ${esc(examNo(r))}</span><span class="pc-t">${esc(topic(r))}</span>`;
    else if (r) inner += `${pj ? '<span class="pc-pj">مشروع</span>' : ''}<span class="pc-u">${esc(r[3])}</span><span class="pc-t">${esc(topic(r))}</span>`;
    if (r && !hol && k < tk) inner += `<i class="pc-done" title="تم أخذها">${TICK}</i>`;
    if (wd === 0 && r && !hol) inner += `<small class="pc-w">W${r[1]}</small>`;
    h += `<button type="button" class="${cls}" data-d="${k}" style="--u:${r ? ucol(r[3]) : 'transparent'}" aria-label="${DAYS[wd]} ${d.getDate()} ${C.MONTHS[d.getMonth()]}${r && !hol ? ': ' + esc(topic(r)) : hol ? ': ' + esc(hol.name) : ''}">${inner}</button>`;
  }
  $('#pgCells').innerHTML = h;
  /* list (phones) */
  const ks = [];
  for (let d = new Date(y, mo, 1); d <= last; d.setDate(d.getDate() + 1)) { const k = iso(d); if (PLAN[k] || holOf(k)) ks.push(k); }
  $('#pgList').innerHTML = ks.length ? ks.map(k => {
    const d = C.D(k), r = PLAN[k], hol = holOf(k), ex = isExam(r) && !hol;
    return `<li><button type="button" class="pl${k === tk ? ' today' : ''}${k < tk ? ' past' : ''}${hol ? ' hol' : ''}${ex ? ' exam' : ''}${k === sel ? ' sel' : ''}" data-d="${k}" style="--u:${r ? ucol(r[3]) : 'transparent'}">
      <span class="pl-d"><b>${d.getDate()}</b>${DAYS[d.getDay()]}</span>
      <span class="pl-t">${hol ? `<em>${esc(hol.name)}</em>` : ex ? `<em class="ex">اختبار ${esc(examNo(r))}</em><span>${esc(topic(r))}</span>` : `<small>${esc(r[3])}</small><span>${esc(topic(r))}</span>`}</span>
      ${r && !hol && k < tk ? `<i class="pc-done">${TICK}</i>` : ''}</button></li>`;
  }).join('') : '<li class="empty">ما فيه جلسات بهالشهر.</li>';
  $$('#pgCells .pc, #pgList .pl').forEach(b => b.addEventListener('click', () => { const d = C.D(b.dataset.d); if (mKey(d) !== mKey(cur) && MONTHS.some(m => mKey(m) === mKey(d))) cur = new Date(d.getFullYear(), d.getMonth(), 1); sel = b.dataset.d; render(false); }));
  side();
}
function side(){
  const d = C.D(sel), r = PLAN[sel], hol = holOf(sel), ex = isExam(r) && !hol;
  const st = hol ? ['hol', 'إجازة'] : ex ? ['exam', 'اختبار'] : !r ? ['none', 'ما فيه جلسة'] : sel < tk ? ['done', 'تم أخذها'] : sel === tk ? ['now', 'اليوم'] : ['soon', 'قادمة'];
  let h = `<div class="ps-day"><b class="ps-n">${d.getDate()}</b><div><b>${DAYS[d.getDay()]}</b><small>${C.MONTHS[d.getMonth()]} ${d.getFullYear()}</small><small class="hj">${C.hijri(d)}</small></div><span class="ps-st ${st[0]}">${st[1]}</span></div>`;
  if (hol) h += `<div class="ps-card hol"><small>إجازة</small><b>${esc(hol.name)}</b></div>`;
  else if (r) h += `<div class="ps-card${ex ? ' exam' : ''}" style="--u:${ucol(r[3])}"><small>${ex ? `أسبوع الاختبارات · اختبار ${esc(examNo(r))}` : `${esc(r[3])} · الجلسة ${esc(r[2])}`}</small><b class="ltr">${esc(topic(r) || r[3])}</b></div>
    <div class="ps-chips">${r[5] ? `<span>${esc(r[5])}</span>` : ''}<span>الأسبوع ${r[1]}</span>${isProj(r) ? '<span class="pj">مشروع</span>' : ''}</div>`;
  else h += `<div class="ps-card none"><b>ما فيه جلسة في هاليوم</b></div>`;
  /* the week (Sun–Thu) */
  const ws = new Date(d); ws.setDate(d.getDate() - d.getDay());
  const wk = []; for (let i = 0; i < 5; i++) { const x = new Date(ws); x.setDate(ws.getDate() + i); wk.push(x); }
  h += `<h4>أسبوعها</h4><ul class="ps-week">${wk.map(x => { const k = iso(x), rr = PLAN[k], hh = holOf(k); return `<li class="${k === sel ? 'sel' : ''}${k < tk ? ' past' : ''}${hh ? ' hol' : ''}"><button type="button" data-d="${k}"><span>${DAYS[x.getDay()]} ${x.getDate()}/${x.getMonth() + 1}</span><b class="ltr">${hh ? esc(hh.name) : rr ? esc(topic(rr) || rr[3]) : '—'}</b></button></li>`; }).join('')}</ul>`;
  const ms = monthRows(cur).filter(x => !holOf(x[0])), done = ms.filter(x => x[0] < tk).length;
  h += `<div class="ps-sum"><span><b>${ms.length}</b>جلسة بالشهر</span><span><b>${done}</b>تم أخذها</span><span><b>${ms.length - done}</b>باقية</span></div>`;
  $('#pgSide').innerHTML = h;
  $$('#pgSide .ps-week button').forEach(b => b.addEventListener('click', () => { const dd2 = C.D(b.dataset.d); if (mKey(dd2) !== mKey(cur)) cur = new Date(dd2.getFullYear(), dd2.getMonth(), 1); sel = b.dataset.d; render(false); }));
}
})();
