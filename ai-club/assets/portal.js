/* Leaders portal: per-department password, data decrypted in the browser (AES-GCM, PBKDF2).
   The encrypted files live in /portal/data/<dept>.json; tools/ewa-ai-club/portal_encrypt.py makes them. */
(() => {
'use strict';
const C = window.CLUB, $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], esc = C.esc;
const KEY = 'aiclub-portal';
const ST = {todo: 'قيد الانتظار', doing: 'قيد التنفيذ', done: 'مكتملة'};
const ORDER = ['todo', 'doing', 'done'];
const MONTHS_RANGE = [[2026, 9], [2026, 10], [2026, 11], [2027, 0], [2027, 1], [2027, 2], [2027, 3]];
const ub64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const today = C.today();
const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const fmt = s => { const d = C.D(s); return `${d.getDate()} ${C.MONTHS[d.getMonth()]}`; };
const ini = n => esc(String(n || '').trim().charAt(0) || '•');

async function unlock(dept, pw){
  const r = await fetch(`/portal/data/${dept}.json`, {cache: 'no-cache'});
  if (!r.ok) throw new Error('net');
  const box = await r.json();
  const base = await crypto.subtle.importKey('raw', new TextEncoder().encode(pw), 'PBKDF2', false, ['deriveKey']);
  const key = await crypto.subtle.deriveKey({name: 'PBKDF2', hash: 'SHA-256', salt: ub64(box.salt), iterations: box.iter}, base, {name: 'AES-GCM', length: 256}, false, ['decrypt']);
  let plain;
  try { plain = await crypto.subtle.decrypt({name: 'AES-GCM', iv: ub64(box.iv)}, key, ub64(box.ct)); }
  catch (e) { throw new Error('pw'); }
  return JSON.parse(new TextDecoder().decode(plain));
}

/* ---------- login ---------- */
const form = $('#ptForm'), err = $('#ptErr'), go = $('#ptGo'), pwIn = $('#ptPw');
$('#ptEye').addEventListener('click', () => { const s = pwIn.type === 'password'; pwIn.type = s ? 'text' : 'password'; $('#ptEye').setAttribute('aria-label', s ? 'إخفاء كلمة السر' : 'إظهار كلمة السر'); pwIn.focus(); });
form.addEventListener('submit', async e => {
  e.preventDefault();
  const dept = form.dept.value, pw = pwIn.value;
  if (!pw) { err.textContent = 'اكتب كلمة السر.'; pwIn.focus(); return; }
  err.textContent = ''; go.disabled = true; go.textContent = 'جاري التحقق…';
  try {
    const data = await unlock(dept, pw);
    try { sessionStorage.setItem(KEY, JSON.stringify({dept, pw})); } catch (x) {}
    start(dept, data);
  } catch (x) {
    err.textContent = x.message === 'pw' ? 'كلمة السر غير صحيحة لهذا القسم.' : 'تعذّر تحميل البوابة. تأكد من الاتصال وجرّب مرة ثانية.';
    pwIn.select();
  } finally { go.disabled = false; go.textContent = 'دخول'; }
});

/* ---------- app ---------- */
let DEPTS = [], cur = 0, isAdmin = false, tab = 'board', q = '', calM = null, monthSel = null;
function start(dept, data){
  isAdmin = !!data.admin;
  DEPTS = isAdmin ? data.depts : [data];
  cur = isAdmin ? -1 : 0;
  $('#ptLogin').hidden = true; $('#ptApp').hidden = false; pwIn.value = '';
  $('#ptDepts').hidden = !isAdmin;
  const m = new Date(today.getFullYear(), today.getMonth(), 1);
  calM = clampM(m); monthSel = iso(calM).slice(0, 7);
  render();
}
$('#ptOut').addEventListener('click', () => {
  try { sessionStorage.removeItem(KEY); } catch (x) {}
  DEPTS = []; $('#ptView').innerHTML = ''; $('#ptApp').hidden = true; $('#ptLogin').hidden = false; pwIn.focus();
});
$$('.ps-nav [data-tab]').forEach(b => b.addEventListener('click', () => { tab = b.dataset.tab; render(); }));
$('#ptQ').addEventListener('input', e => { q = e.target.value.trim().toLowerCase(); render(); });

const D = () => DEPTS[cur];
const tasksOf = d => (d.tasks || []).filter(t => !q || [t.title, t.tag, t.owner, t.note].join(' ').toLowerCase().includes(q));
const allTasks = () => cur === -1 ? DEPTS.flatMap(d => tasksOf(d).map(t => ({...t, _d: d}))) : tasksOf(D()).map(t => ({...t, _d: D()}));
const pct = ts => ts.length ? Math.round(ts.filter(t => t.status === 'done').length / ts.length * 100) : 0;
function clampM(m){
  const [fy, fm] = MONTHS_RANGE[0], [ly, lm] = MONTHS_RANGE[MONTHS_RANGE.length - 1];
  const k = m.getFullYear() * 12 + m.getMonth();
  if (k < fy * 12 + fm) return new Date(fy, fm, 1);
  if (k > ly * 12 + lm) return new Date(ly, lm, 1);
  return m;
}

function render(){
  /* admin tabs */
  if (isAdmin) {
    $('#ptDepts').innerHTML = `<button type="button" role="tab" data-i="-1" aria-selected="${cur === -1}">نظرة عامة</button>` +
      DEPTS.map((d, i) => `<button type="button" role="tab" data-i="${i}" aria-selected="${cur === i}" style="--k:${esc(d.color)}"><span class="ltr">${esc(d.name)}</span></button>`).join('');
    $$('#ptDepts [data-i]').forEach(b => b.addEventListener('click', () => { cur = +b.dataset.i; render(); }));
  }
  $$('.ps-nav [data-tab]').forEach(b => { if (b.dataset.tab === tab) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current'); });
  const d = cur === -1 ? null : D();
  document.querySelector('.pt').style.setProperty('--k', d ? d.color : '#9d8cf2');
  $('#ptDeptName').textContent = isAdmin ? 'إدارة النادي' : `${d.name} · ${d.ar}`;
  $('#ptLeader').innerHTML = d ? `<span class="av">${ini(d.leader)}</span><div><b>${esc(d.leader || '')}</b><small>قائد القسم</small></div>` : `<span class="av">★</span><div><b>إدارة النادي</b><small>كل الأقسام</small></div>`;
  const ts = allTasks();
  $('#ptTitle').innerHTML = d ? `<span class="ltr">${esc(d.name)}</span> · ${esc(d.ar)}` : 'نظرة عامة على الأقسام';
  $('#ptSub').innerHTML = `${ts.length ? `<span class="pill-k">${pct(ts)}% مكتمل</span>` : '<span class="pill-k idle">بانتظار المهام</span>'}${d && d.updated ? `<span>آخر تحديث: ${fmt(d.updated)}</span>` : ''}`;
  const v = $('#ptView');
  if (cur === -1 && tab === 'board') v.innerHTML = overview();
  else if (tab === 'board') v.innerHTML = board(ts);
  else if (tab === 'months') v.innerHTML = months(ts);
  else if (tab === 'cal') v.innerHTML = cal(ts);
  else v.innerHTML = files();
  v.querySelectorAll('[data-m]').forEach(b => b.addEventListener('click', () => { monthSel = b.dataset.m; render(); }));
  v.querySelectorAll('[data-cm]').forEach(b => b.addEventListener('click', () => { calM = clampM(new Date(calM.getFullYear(), calM.getMonth() + (+b.dataset.cm), 1)); render(); }));
  v.querySelectorAll('[data-go]').forEach(b => b.addEventListener('click', () => { cur = +b.dataset.go; tab = 'board'; render(); }));
}

const empty = (t, s) => `<div class="pt-empty">${C.ROBOT}<b>${t}</b><p>${s}</p></div>`;
function card(t){
  const late = t.due && t.status !== 'done' && C.D(t.due) < today;
  return `<article class="tk" style="--k:${esc(t._d.color)}">
    ${t.tag ? `<span class="tk-tag">${esc(t.tag)}</span>` : ''}${cur === -1 ? `<span class="tk-dept ltr">${esc(t._d.name)}</span>` : ''}
    <h4>${t.status === 'done' ? '<i class="tk-ok" aria-label="مكتملة"></i>' : ''}${esc(t.title)}</h4>
    ${t.note ? `<p>${esc(t.note)}</p>` : ''}
    <div class="tk-foot">${t.due ? `<span class="tk-due${late ? ' late' : ''}">${late ? 'متأخرة · ' : ''}${fmt(t.due)}</span>` : '<span class="tk-due">بدون موعد</span>'}${t.owner ? `<span class="av sm" title="${esc(t.owner)}">${ini(t.owner)}</span>` : ''}</div></article>`;
}
function board(ts){
  if (!ts.length) return empty(q ? 'ما فيه مهام تطابق البحث' : 'اللوحة فاضية للحين', q ? 'جرّب كلمة ثانية.' : 'مهام القسم تنضاف هنا قريبًا: قيد الانتظار، وقيد التنفيذ، والمكتملة.');
  const cols = ORDER.map(s => { const l = ts.filter(t => t.status === s).sort((a, b) => (a.due || '9') < (b.due || '9') ? -1 : 1);
    return `<section class="col ${s}"><header><i></i><b>${ST[s]}</b><span>${l.length}</span></header>${l.map(card).join('') || '<p class="col-empty">ما فيه مهام</p>'}</section>`; }).join('');
  const done = ts.filter(t => t.status === 'done').length, p = pct(ts);
  const soon = ts.filter(t => t.due && t.status !== 'done' && C.D(t.due) >= today).sort((a, b) => a.due < b.due ? -1 : 1).slice(0, 3);
  const late = ts.filter(t => t.due && t.status !== 'done' && C.D(t.due) < today).length;
  return `<div class="bd"><div class="cols">${cols}</div><aside class="bd-stats">
    <div class="sc"><small>نسبة الإنجاز</small><div class="ring" style="--p:${p}"><b>${p}%</b></div><span>${done} من ${ts.length} مهمة</span></div>
    <div class="sc"><small>قريبة التسليم</small>${soon.length ? `<ul>${soon.map(t => `<li><b>${esc(t.title)}</b><span>${fmt(t.due)}</span></li>`).join('')}</ul>` : '<p class="muted">ما فيه مهام قريبة.</p>'}</div>
    <div class="sc${late ? ' warn' : ''}"><small>متأخرة</small><strong>${late}</strong></div></aside></div>`;
}
function overview(){
  return `<div class="ov">${DEPTS.map((d, i) => { const ts = d.tasks || [], p = pct(ts), c = s => ts.filter(t => t.status === s).length;
    return `<button type="button" class="ov-c" data-go="${i}" style="--k:${esc(d.color)}"><div class="ring sm" style="--p:${p}"><b>${p}%</b></div>
      <div><b class="ltr">${esc(d.name)}</b><small>${esc(d.ar)} · ${esc(d.leader || '')}</small>
      <span class="ov-n"><i class="todo"></i>${c('todo')}<i class="doing"></i>${c('doing')}<i class="done"></i>${c('done')}</span></div></button>`; }).join('')}</div>
    <p class="muted" style="margin-top:14px">اضغط على أي قسم تشوف لوحته.</p>`;
}
function months(ts){
  const chips = MONTHS_RANGE.map(([y, m]) => { const k = `${y}-${String(m + 1).padStart(2, '0')}`, l = ts.filter(t => (t.due || '').startsWith(k)), p = pct(l);
    return `<button type="button" class="mc${k === monthSel ? ' on' : ''}" data-m="${k}"><b>${C.MONTHS[m]}</b><small>${y}</small><span class="bar"><i style="width:${p}%"></i></span><em>${l.length} مهمة</em></button>`; }).join('');
  const l = ts.filter(t => (t.due || '').startsWith(monthSel)).sort((a, b) => a.due < b.due ? -1 : 1);
  const list = l.length ? ORDER.map(s => { const g = l.filter(t => t.status === s); return g.length ? `<h4 class="mh ${s}"><i></i>${ST[s]} · ${g.length}</h4><div class="ml">${g.map(card).join('')}</div>` : ''; }).join('')
    : empty('ما فيه مهام بهالشهر', 'المهام اللي موعدها في هالشهر تطلع هنا.');
  return `<div class="mcs">${chips}</div>${list}`;
}
function cal(ts){
  const y = calM.getFullYear(), m = calM.getMonth(), first = new Date(y, m, 1), days = new Date(y, m + 1, 0).getDate();
  const [fy, fm] = MONTHS_RANGE[0], [ly, lm] = MONTHS_RANGE[MONTHS_RANGE.length - 1];
  let h = '';
  for (let i = 0; i < first.getDay(); i++) h += '<span class="cc pad"></span>';
  for (let d = 1; d <= days; d++) {
    const k = iso(new Date(y, m, d)), l = ts.filter(t => t.due === k);
    h += `<span class="cc${k === iso(today) ? ' today' : ''}"><b>${d}</b>${l.map(t => `<em class="${t.status}" title="${esc(t.title)}">${esc(t.title)}</em>`).join('')}</span>`;
  }
  return `<div class="pcal panel"><div class="pcal-h"><button class="icon-btn" type="button" data-cm="-1" aria-label="الشهر السابق"${y * 12 + m <= fy * 12 + fm ? ' disabled' : ''}>›</button>
    <b>${C.MONTHS[m]} ${y}</b><button class="icon-btn" type="button" data-cm="1" aria-label="الشهر التالي"${y * 12 + m >= ly * 12 + lm ? ' disabled' : ''}>‹</button></div>
    <div class="pcal-d"><span>أحد</span><span>اثنين</span><span>ثلاثاء</span><span>أربعاء</span><span>خميس</span><span>جمعة</span><span>سبت</span></div>
    <div class="pcal-g">${h}</div>
    <div class="pcal-lg"><span><i class="todo"></i>${ST.todo}</span><span><i class="doing"></i>${ST.doing}</span><span><i class="done"></i>${ST.done}</span></div></div>`;
}
function files(){
  const list = cur === -1 ? DEPTS.flatMap(d => (d.files || []).map(f => ({...f, _d: d}))) : (D().files || []).map(f => ({...f, _d: D()}));
  const fl = list.filter(f => !q || [f.title, f.note, f.type].join(' ').toLowerCase().includes(q));
  if (!fl.length) return empty('ما فيه ملفات للحين', 'ملفات القسم تنضاف هنا كروابط خاصة للقادة.');
  return `<div class="fg">${fl.map(f => { const ok = /^https:\/\//.test(f.url || '');
    return `<a class="fc panel" ${ok ? `href="${esc(f.url)}" target="_blank" rel="noopener noreferrer"` : ''} style="--k:${esc(f._d.color)}"><span class="ft">${esc(f.type || 'ملف')}</span>
      <b>${esc(f.title)}</b>${f.note ? `<p>${esc(f.note)}</p>` : ''}${cur === -1 ? `<small class="ltr">${esc(f._d.name)}</small>` : ''}<span class="fo">افتح ↗</span></a>`; }).join('')}</div>`;
}

/* resume the session in this tab */
try {
  const s = JSON.parse(sessionStorage.getItem(KEY) || 'null');
  if (s && s.dept && s.pw) unlock(s.dept, s.pw).then(d => start(s.dept, d)).catch(() => sessionStorage.removeItem(KEY));
} catch (x) {}
})();
