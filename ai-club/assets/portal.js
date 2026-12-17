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

const LOGINS = {pv: ['projects', 'visions']};   // one department, each leader keeps their own password
async function unlock(dept, pw){
  if (LOGINS[dept]) {
    for (const name of LOGINS[dept]) { try { return await unlock(name, pw); } catch (x) { if (x.message !== 'pw') throw x; } }
    throw new Error('pw');
  }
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
let DEPTS = [], cur = 0, isAdmin = false, ROLE = 'dept', ME = null, tab = 'board', q = '', calM = null, monthSel = null, per = null, wk = null;
function start(dept, data){
  isAdmin = !!data.admin; ROLE = data.role || (isAdmin ? 'admin' : 'dept'); ME = data;
  DEPTS = isAdmin ? data.depts : [data];
  cur = isAdmin ? -1 : 0;
  $('#ptLogin').hidden = true; $('#ptApp').hidden = false; pwIn.value = '';
  $('#ptDepts').hidden = !isAdmin;
  $('#ptProfTab').hidden = !(isAdmin && DEPTS.some(x => x.profile));
  if (tab === 'profile' && $('#ptProfTab').hidden) tab = 'board';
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
  const roleTitle = ROLE === 'admin' ? 'رئيسة النادي' : (ME.role_title || '');
  $('#ptDeptName').textContent = isAdmin ? roleTitle + (ROLE === 'admin' ? ' · كل الصلاحيات' : ' · عرض فقط') : `${d.name} · ${d.ar}`;
  $('#ptLeader').innerHTML = d ? `<span class="av">${ini(d.leader)}</span><div><b>${esc(d.leader || '')}</b><small>${(d.leader || '').includes('·') ? 'قادة القسم' : 'قائد القسم'}</small></div>` : `<span class="av">★</span><div><b>${esc(ROLE === 'admin' ? 'إدارة النادي' : (ME.person || roleTitle))}</b><small>${esc(roleTitle)}</small></div>`;
  const nn = newsList().length; $('#ptNewsN').hidden = !nn; $('#ptNewsN').textContent = nn;
  const ts = allTasks();
  $('#ptTitle').innerHTML = d ? `<span class="ltr">${esc(d.name)}</span> · ${esc(d.ar)}` : 'نظرة عامة على الأقسام';
  $('#ptSub').innerHTML = `${ts.length ? `<span class="pill-k">${pct(ts)}% مكتمل</span>` : '<span class="pill-k idle">بانتظار المهام</span>'}${d && d.updated ? `<span>آخر تحديث: ${fmt(d.updated)}</span>` : ''}`;
  if (tab === 'profile') { const c = DEPTS.find(x => x.profile); $('#ptTitle').textContent = 'ملف النادي'; $('#ptSub').innerHTML = c && c.updated ? `<span>آخر تحديث: ${fmt(c.updated)}</span>` : ''; }
  const v = $('#ptView');
  if (cur === -1 && tab === 'board') v.innerHTML = overview();
  else if (tab === 'board') v.innerHTML = board(ts);
  else if (tab === 'weekly') v.innerHTML = weekly();
  else if (tab === 'meet') v.innerHTML = meetings();
  else if (tab === 'news') { v.innerHTML = news(); loadNewsImages(v); }
  else if (tab === 'profile') v.innerHTML = profile();
  else if (tab === 'months') v.innerHTML = months(ts);
  else if (tab === 'cal') v.innerHTML = cal(ts);
  else v.innerHTML = files();
  v.querySelectorAll('[data-m]').forEach(b => b.addEventListener('click', () => { monthSel = b.dataset.m; render(); }));
  v.querySelectorAll('[data-cm]').forEach(b => b.addEventListener('click', () => { calM = clampM(new Date(calM.getFullYear(), calM.getMonth() + (+b.dataset.cm), 1)); render(); }));
  v.querySelectorAll('[data-go]').forEach(b => b.addEventListener('click', () => { cur = +b.dataset.go; tab = 'board'; render(); }));
  v.querySelectorAll('[data-per]').forEach(b => b.addEventListener('click', () => { per = +b.dataset.per; wk = null; render(); }));
  v.querySelectorAll('[data-wk]').forEach(b => b.addEventListener('click', () => { wk = Math.max(0, Math.min(WEEKS().length - 1, wk + (+b.dataset.wk))); render(); }));
  v.querySelectorAll('[data-file]').forEach(b => b.addEventListener('click', () => openFile(b)));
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
const FT_ICON = {PDF: 'PDF', 'صورة': 'IMG', PowerPoint: 'PPT', HTML: 'HTML', Markdown: 'MD', Excel: 'XLS'};
const fdate = s => { if (!s) return ''; const d = C.D(s); return `${d.getDate()} ${C.MONTHS[d.getMonth()]} ${d.getFullYear()}`; };
const fsize = n => n > 1e6 ? `${(n / 1e6).toFixed(1)} م.ب` : `${Math.max(1, Math.round(n / 1e3))} ك.ب`;
const canView = f => f.mime === 'application/pdf' || /^image\//.test(f.mime || '') || /^text\/plain/.test(f.mime || '');
function fileRow(f, key, extra = ''){
  return `<article class="fr${f.selected ? ' sel' : ''}"><span class="fr-ic">${FT_ICON[f.type] || 'FILE'}</span>
    <div class="fr-b"><b>${esc(f.title)}</b>${extra}<small>${fdate(f.date)}${f.size ? ` · ${fsize(f.size)}` : ''}${f.note ? ` · ${esc(f.note)}` : ''}</small></div>
    <div class="fr-act">${canView(f) ? `<button type="button" class="btn btn-ghost btn-sm" data-file="${esc(f.id)}" data-k="${esc(key)}" data-mime="${esc(f.mime)}" data-name="${esc(f.name)}" data-act="view">عرض</button>` : ''}
    <button type="button" class="btn btn-ghost btn-sm" data-file="${esc(f.id)}" data-k="${esc(key)}" data-mime="${esc(f.mime)}" data-name="${esc(f.name)}" data-act="dl">تحميل</button></div></article>`;
}
function files(){
  const d = cur === -1 ? DEPTS[0] : D();
  const sh = d && d.shared, out = [];
  const box = (b, cls, head) => {
    const xs = b.files.filter(f => !q || [f.title, f.note, f.cat].join(' ').toLowerCase().includes(q));
    if (xs.length) out.push(`<section class="fsec ${cls}"><h3>${head}</h3>${[...new Set(xs.map(f => f.cat))].map(c => `<h4 class="fcat">${esc(c)}</h4>` + xs.filter(f => f.cat === c).sort((a, b2) => a.date < b2.date ? 1 : -1).map(f => fileRow(f, b.key)).join('')).join('')}</section>`);
  };
  if (ME && ME.lead && ME.lead.files.length && (cur === -1 || (d && d.dept === 'club')))
    box(ME.lead, 'fsec-l', '🔒 ملفات قيادة النادي <span>للرئيسة والنائبة والمستشار · الأحدث أولًا</span>');
  if (ME && ME.secret && ME.secret.files.length && (cur === -1 || (d && d.dept === 'club'))) {
    const xs = ME.secret.files.filter(f => !q || [f.title, f.note, f.cat].join(' ').toLowerCase().includes(q));
    if (xs.length) out.push(`<section class="fsec fsec-x"><h3>🔒 ملفات القيادة السرية <span>لرئيسة النادي فقط · الأحدث أولًا · ما تظهر للنائبة ولا للمستشار ولا للأقسام</span></h3>${[...new Set(xs.map(f => f.cat))].map(c => `<h4 class="fcat">${esc(c)}</h4>` + xs.filter(f => f.cat === c).sort((a, b) => a.date < b.date ? 1 : -1).map(f => fileRow(f, ME.secret.key)).join('')).join('')}</section>`);
  }
  if (sh && sh.files.length) {
    const fl = sh.files.filter(f => !q || [f.title, f.note, f.cat].join(' ').toLowerCase().includes(q));
    const cats = [...new Set(fl.map(f => f.cat))];
    out.push(`<section class="fsec"><h3>ملفات النادي المشتركة <span>لكل الأقسام · الأحدث أولًا</span></h3>${cats.map(c => `<h4 class="fcat">${esc(c)}</h4>` +
      fl.filter(f => f.cat === c).sort((a, b) => a.date < b.date ? 1 : -1).map(f => fileRow(f, sh.key)).join('')).join('') || '<p class="muted">ما فيه ملفات تطابق البحث.</p>'}</section>`);
  }
  if (cur === -1) out.push('<p class="muted">اختر قسمًا من الأعلى تشوف خطط مرشحيه وملفاته.</p>');
  else if (d.dept !== 'club') {
    const dc = (d.docs || []).filter(f => !q || [f.title, f.note, f.cat].join(' ').toLowerCase().includes(q));
    if (dc.length) { const cats = [...new Set(dc.map(f => f.cat))];
      out.push(`<section class="fsec"><h3>ملفات القسم</h3>${cats.map(c => `<h4 class="fcat">${esc(c)}</h4>` + dc.filter(f => f.cat === c).map(f => fileRow(f, f.key)).join('')).join('')}</section>`); }
    const pl = (d.plans || []).filter(f => !q || [f.title, f.person, f.note].join(' ').toLowerCase().includes(q));
    const sel = pl.filter(f => f.selected), rest = pl.filter(f => !f.selected);
    let h = '';
    if (d.plans_link) h += `<article class="fr sel"><span class="fr-ic">PDF</span><div class="fr-b"><b>${esc(d.plans_link.title)}</b><span class="fr-who">${esc(d.plans_link.person)} <em class="ok">الخطة المعتمدة ✓</em></span><small>${fdate(d.plans_link.date)} · ${esc(d.plans_link.note)}</small></div><div class="fr-act"><a class="btn btn-ghost btn-sm" href="${esc(d.plans_link.url)}" target="_blank" rel="noopener">عرض</a></div></article>`;
    h += sel.map(f => fileRow(f, f.key || d.docs_key, `<span class="fr-who">${esc(f.person)} · ${esc(f.role)} <em class="ok">الخطة المعتمدة ✓</em></span>`)).join('');
    if (rest.length) h += `<h4 class="fcat">خطط المرشحين الآخرين</h4>` + rest.map(f => fileRow(f, f.key || d.docs_key, `<span class="fr-who">${esc(f.person)} · ${esc(f.role)}</span>`)).join('');
    if (isAdmin && ROLE !== 'admin') h += '<p class="muted">خطط المرشحين الآخرين تظهر لرئيسة النادي وقائد القسم فقط.</p>';
    out.push(`<section class="fsec"><h3>خطط مرشحي القسم <span>والخطة اللي ترشّحت</span></h3>${h || '<p class="muted">ما وصلت خطط مرشحين لهالقسم للحين.</p>'}</section>`);
    const links = (d.files || []).filter(f => /^https:\/\//.test(f.url || ''));
    if (links.length) out.push(`<section class="fsec"><h3>روابط القسم</h3>${links.map(f => `<article class="fr"><span class="fr-ic">LINK</span><div class="fr-b"><b>${esc(f.title)}</b><small>${esc(f.note || '')}</small></div><div class="fr-act"><a class="btn btn-ghost btn-sm" href="${esc(f.url)}" target="_blank" rel="noopener noreferrer">افتح ↗</a></div></article>`).join('')}</section>`);
  }
  return out.join('') || empty('ما فيه ملفات للحين', 'ملفات النادي تنضاف هنا.');
}
/* encrypted files: fetch, decrypt in the browser, then view or download */
async function fileBlob(id, keyB64, mime){
  const r = await fetch(`/portal/files/${id}.bin`, {cache: 'no-cache'});
  if (!r.ok) throw new Error('net');
  const buf = new Uint8Array(await r.arrayBuffer());
  const key = await crypto.subtle.importKey('raw', ub64(keyB64), 'AES-GCM', false, ['decrypt']);
  const plain = await crypto.subtle.decrypt({name: 'AES-GCM', iv: buf.slice(0, 12)}, key, buf.slice(12));
  return new Blob([plain], {type: mime || 'application/octet-stream'});
}
async function openFile(b){
  const {file, k, mime, name, act} = b.dataset;
  const isImg = /^image\//.test(mime), win = act === 'view' && !isImg ? window.open('about:blank', '_blank') : null;
  const label = b.textContent; b.disabled = true; b.textContent = 'جاري الفتح…';
  try {
    const url = URL.createObjectURL(await fileBlob(file, k, mime));
    setTimeout(() => URL.revokeObjectURL(url), 120000);
    if (act === 'view' && isImg) lightbox(url, name);
    else if (act === 'view' && win) win.location.href = url;
    else { const a = document.createElement('a'); a.href = url; a.download = name || 'file'; document.body.appendChild(a); a.click(); a.remove(); }
  } catch (x) { if (win) win.close(); alert('تعذّر فتح الملف. جرّب مرة ثانية.'); }
  finally { b.disabled = false; b.textContent = label; }
}
function lightbox(url, name){
  const lb = document.createElement('div'); lb.className = 'lb'; lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-label', name || 'صورة');
  lb.innerHTML = `<button type="button" class="icon-btn lb-x" aria-label="إغلاق">✕</button><img alt="${esc(name || '')}">`;
  lb.querySelector('img').src = url;
  const close = () => { lb.remove(); removeEventListener('keydown', esc_); };
  const esc_ = e => { if (e.key === 'Escape') close(); };
  lb.addEventListener('click', e => { if (e.target === lb || e.target.closest('.lb-x')) close(); });
  addEventListener('keydown', esc_);
  document.body.appendChild(lb); lb.querySelector('.lb-x').focus();
}
/* club profile (leadership only): milestones with dates, leadership, department heads, projects, links */
const PST = {done: 'تم', wait: 'معلّق', set: 'موعد', plan: 'خطة', next: 'قادم'};
const pdate = (s, e, label) => label || (e ? `${fdate(s).replace(/ \d{4}$/, C.D(s).getFullYear() === C.D(e).getFullYear() ? '' : ' ' + C.D(s).getFullYear())} – ${fdate(e)}` : fdate(s));
function profile(){
  const c = DEPTS.find(x => x.profile), p = c && c.profile;
  if (!p) return empty('ملف النادي', 'ما فيه بيانات للحين.');
  const tl = p.timeline.map(t => { const st = t.end ? (iso(today) > t.end ? 'past' : iso(today) >= t.date ? 'now' : '') : (iso(today) > t.date ? 'past' : iso(today) === t.date ? 'now' : '');
    return `<li class="tl-i ${esc(t.state)} ${st}"><span class="tl-dot"></span><div class="tl-b"><time>${esc(pdate(t.date, t.end, t.label))}</time><b>${esc(t.title)}</b>${t.note ? `<small>${esc(t.note)}</small>` : ''}</div><em class="tl-s ${esc(t.state)}">${PST[t.state] || ''}</em></li>`; }).join('');
  const link = (title, url, by) => `<article class="fr"><span class="fr-ic">LINK</span><div class="fr-b"><b>${esc(title)}</b>${by ? `<small>إعداد ${esc(by)}</small>` : ''}</div>${/^https:\/\//.test(url || '') ? `<div class="fr-act"><a class="btn btn-ghost btn-sm" href="${esc(url)}" target="_blank" rel="noopener noreferrer">افتح ↗</a></div>` : ''}</article>`;
  const kcol = k => (DEPTS.find(x => x.dept === k) || {}).color || '#9d8cf2';
  const person = x => `<div class="cp-p"><span class="av">${ini(x.name.replace(/^(د|م)\.\s*/, ''))}</span><div><b>${esc(x.name)}</b><span class="cp-role">${esc(x.role)}${x.org ? ` <em class="ltr">${esc(x.org)}</em>` : ''}</span>${(x.tasks || []).length ? `<ul class="cp-ul">${x.tasks.map(t => `<li>${esc(t)}</li>`).join('')}</ul>` : ''}</div></div>`;
  return `<div class="cp">
    <p class="cp-src">${esc(p.source)}</p>
    <div class="cp-stats">${p.stats.map(([n, l]) => `<div class="panel"><b>${esc(n)}</b><span>${esc(l)}</span></div>`).join('')}</div>
    <section class="panel cp-sec"><h3>سجل النادي والتواريخ</h3><ol class="tl">${tl}</ol></section>
    <section class="cp-sec"><h3>مين يسوي وش؟ <span class="cp-sub">${esc(p.people_source || '')}</span></h3>
      <div class="cp-groups">${(p.people || []).map(g => `<section class="panel cp-g"><h4>${esc(g.group)}</h4>${g.people.map(person).join('')}</section>`).join('')}</div></section>
    <section class="panel cp-sec"><h3>أبرز الإنجازات</h3><ul class="cp-ul">${p.achievements.map(a => `<li>${esc(a)}</li>`).join('')}</ul></section>
    <section class="cp-sec"><h3>الأقسام: القادة والمساعدين ومهامهم</h3><div class="cp-heads">${p.heads.map(h => `<article class="panel cp-h" style="--k:${esc(kcol(h.k))}"><small class="ltr">${esc(h.en)}</small><h4>${esc(h.name)}</h4>
      ${(h.leads || []).map(person).join('')}
      ${(h.assist || []).length ? `<h5>${h.assist.length > 1 ? 'المساعدين' : 'المساعد'}</h5><ul class="cp-as">${h.assist.map(a => `<li><b>${esc(a.name)}</b><span>${esc(a.task)}</span></li>`).join('')}</ul>` : ''}
      ${(h.collab || []).length ? `<h5>متعاونون · قسم ونادي الابتكار</h5><ul class="cp-as">${h.collab.map(a => `<li><b>${esc(a.name)}</b><span>${esc(a.task)}</span></li>`).join('')}</ul>` : ''}
      ${(h.plan || []).length ? `<details class="cp-plan"><summary>من خطة القسم</summary><ul class="cp-ul">${h.plan.map(x => `<li>${esc(x)}</li>`).join('')}</ul></details>` : ''}</article>`).join('')}</div></section>
    <div class="cp-two">
      <section class="panel cp-sec"><h3>مشاريع تحت مظلة النادي</h3>${p.projects.map(x => link(x.title, x.url, x.by)).join('')}${p.projects_note ? `<p class="muted">${esc(p.projects_note)}</p>` : ''}</section>
      <section class="panel cp-sec"><h3>الروابط</h3>${p.links.map(x => link(x.title, x.url)).join('')}</section>
    </div>
    <section class="panel cp-sec"><h3>الملفات المرفقة ومن أعدّها</h3><ul class="cp-prep">${p.prepared.map(([w, x]) => `<li><b>${esc(w)}</b><span>${esc(x)}</span></li>`).join('')}</ul></section>
  </div>`;
}
/* announcements: club-wide + the department's own */
function newsList(){
  const d = cur === -1 ? DEPTS[0] : D(); if (!d) return [];
  const sh = (d.shared && d.shared.news) || [];
  const own = cur === -1 ? DEPTS.flatMap(x => (x.news || []).map(n => ({...n, _d: x}))) : (d.news || []).map(n => ({...n, _d: d}));
  return [...sh, ...own].sort((a, b) => a.date < b.date ? 1 : a.date > b.date ? -1 : (!!b._d - !!a._d));
}
function news(){
  const l = newsList(); if (!l.length) return empty('ما فيه إعلانات', 'إعلانات النادي وتاسكات القسم تطلع هنا.');
  const d = cur === -1 ? DEPTS[0] : D(), key = d.shared && d.shared.key;
  return `<div class="nw-list">${l.map(n => `<article class="nw panel${n._d ? ' own' : ''}" style="--k:${esc(n._d ? n._d.color : '#9d8cf2')}">
    <header><span class="nw-d">${fdate(n.date)}</span>${n._d ? `<span class="tk-tag">${cur === -1 ? `<span class="ltr">${esc(n._d.name)}</span>` : 'خاص بقسمك'}</span>` : '<span class="tk-tag">لكل الأقسام</span>'}</header>
    <h3>${esc(n.title)}</h3><p>${esc(n.body)}</p>
    ${n.file && key ? `<button type="button" class="nw-img" data-nimg="${esc(n.file)}" data-k="${esc(key)}" aria-label="تكبير الصورة"><span>تُحمَّل الصورة…</span></button>` : ''}</article>`).join('')}</div>`;
}
async function loadNewsImages(root){
  for (const b of root.querySelectorAll('[data-nimg]')) {
    try {
      const url = URL.createObjectURL(await fileBlob(b.dataset.nimg, b.dataset.k, 'image/jpeg'));
      b.innerHTML = `<img src="${url}" alt="">`; b.addEventListener('click', () => lightbox(url, ''));
    } catch (x) { b.innerHTML = '<span>تعذّر تحميل الصورة</span>'; }
  }
}
/* club meetings (shared with every department) */
function meetings(){
  const d = cur === -1 ? DEPTS[0] : D(), sh = d && d.shared;
  const ms = ((sh && sh.meetings) || []).filter(m => !q || [m.title, m.type, ...(m.attendees || []), ...(m.points || []).flat(2)].join(' ').toLowerCase().includes(q)).sort((a, b) => a.date < b.date ? 1 : -1);
  if (!ms.length) return empty(q ? 'ما فيه اجتماعات تطابق البحث' : 'ما فيه اجتماعات للحين', 'ملخصات اجتماعات النادي وملفاتها تنضاف هنا.');
  const byId = Object.fromEntries((sh.files || []).map(f => [f.id, f]));
  return `<div class="mt-list">${ms.map(m => { const dd = C.D(m.date), ref = m.ref && byId[m.ref];
    return `<article class="mt panel"><header><div class="mt-d"><b>${dd.getDate()}</b><small>${C.MONTHS[dd.getMonth()]}</small></div>
      <div><span class="tk-tag">${esc(m.type || 'اجتماع')}</span>${m.time ? `<span class="mt-time">${esc(m.time)}</span>` : ''}<h3>${esc(m.title)}</h3><small>${C.fmt(dd)}</small></div></header>
      ${(m.attendees || []).length ? `<div class="mt-who"><b>الحضور:</b>${m.attendees.map(a => `<span>${esc(a)}</span>`).join('')}</div>` : ''}
      <div class="mt-pts">${(m.points || []).map(([h, items]) => `<section><h4>${esc(h)}</h4><ul>${items.map(x => `<li>${esc(x)}</li>`).join('')}</ul></section>`).join('')}</div>
      ${(m.confirm || []).length ? `<p class="mt-chk"><b>تحتاج تأكيد:</b> ${m.confirm.map(esc).join(' · ')}</p>` : ''}
      ${(m.files || []).length || ref ? `<div class="mt-files">${(m.files || []).map(f => fileRow(f, sh.key)).join('')}${ref ? fileRow(ref, sh.key) : ''}</div>` : ''}</article>`; }).join('')}</div>`;
}
/* weekly plan */
const WEEKS = () => { const d = DEPTS.find(x => x.weekly); return d ? d.weekly.periods.flatMap((p, pi) => p.weeks.map(w => ({...w, pi}))) : []; };
const curWeek = ws => { const t = iso(today); let i = 0; ws.forEach((w, k) => { if (w.start <= t) i = k; }); return i; };
function weekly(){
  const all = WEEKS(); if (!all.length) return empty('الخطة الأسبوعية', 'تنضاف قريبًا.');
  if (cur === -1 || (D() && D().dept === 'club')) {
    if (wk === null) wk = curWeek(all);
    const w = all[wk], depts = DEPTS.filter(x => x.weekly);
    return `<div class="wk-nav"><button class="icon-btn" type="button" data-wk="-1" aria-label="الأسبوع السابق"${wk === 0 ? ' disabled' : ''}>›</button>
      <div><b>${esc(w.label)}</b>${w.note ? `<small>${esc(w.note)}</small>` : ''}</div><button class="icon-btn" type="button" data-wk="1" aria-label="الأسبوع التالي"${wk === all.length - 1 ? ' disabled' : ''}>‹</button></div>
      <div class="wk-all">${depts.map(x => { const ww = x.weekly.periods.flatMap(p => p.weeks)[wk];
        return `<article class="wk" style="--k:${esc(x.color)}"><h4 class="ltr">${esc(x.name)}</h4><ul>${(ww.items || []).map(t => `<li>${esc(t)}</li>`).join('')}</ul></article>`; }).join('')}</div>`;
  }
  const d = D(), W = d.weekly; if (!W) return empty('الخطة الأسبوعية', 'تنضاف قريبًا.');
  const t = iso(today);
  if (per === null) { per = 0; W.periods.forEach((p, i) => { if (p.weeks[0].start <= t) per = i; }); }
  const P = W.periods[per];
  const chips = W.periods.map((p, i) => `<button type="button" class="mc${i === per ? ' on' : ''}" data-per="${i}"><b>${esc(p.title)}</b><em>${p.weeks.length} أسابيع</em></button>`).join('');
  const nowI = (() => { let k = -1; P.weeks.forEach((w, i) => { if (w.start <= t) k = i; }); const n = P.weeks[k + 1]; return n && n.start <= t ? -1 : k; })();
  return `<p class="wk-src">${esc(W.source)} · <span class="muted">قابلة للتعديل حسب القاعات والموافقات</span></p><div class="mcs">${chips}</div>
    <div class="wk-list">${P.weeks.map((w, i) => `<article class="wk${i === nowI ? ' now' : ''}"><header><b>${esc(w.label)}</b>${i === nowI ? '<span class="now-t">هذا الأسبوع</span>' : ''}${w.note ? `<small>${esc(w.note)}</small>` : ''}</header>
      <ul>${w.items.map(x => `<li>${esc(x)}</li>`).join('')}</ul></article>`).join('')}</div>`;
}

/* resume the session in this tab */
try {
  const s = JSON.parse(sessionStorage.getItem(KEY) || 'null');
  if (s && s.dept && s.pw) unlock(s.dept, s.pw).then(d => start(s.dept, d)).catch(() => sessionStorage.removeItem(KEY));
} catch (x) {}
})();
