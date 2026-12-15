(() => {
'use strict';
document.documentElement.classList.add('js');

const JOIN_URL = 'https://docs.google.com/forms/d/e/1FAIpQLSePc471euGqAoPDGPiZRloigD1MBk50SrgGM7idbElst44Fdg/viewform';
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const MONTHS = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر'];
const DAYS = ['الأحد','الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت'];
const D = s => { const [y,m,d] = s.split('-').map(Number); return new Date(y, m-1, d); };
const startOfToday = () => { const t = new Date(); t.setHours(0,0,0,0); return t; };
const fmtDate = d => `${DAYS[d.getDay()]} ${d.getDate()} ${MONTHS[d.getMonth()]} ${d.getFullYear()}`;

/* links */
$$('[data-join]').forEach(a => { a.href = JOIN_URL; a.target = '_blank'; a.rel = 'noopener'; });

/* theme: same key as the home page */
const root = document.documentElement;
const MOON = '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>';
const SUN = '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>';
function setTheme(t){
  root.dataset.theme = t;
  $('#themeIco').innerHTML = t === 'dark' ? MOON : SUN;
  $('meta[name=theme-color]').content = t === 'dark' ? '#071B35' : '#f5f8fb';
  try { localStorage.setItem('aiclub-theme', t); } catch (e) {}
}
let saved = null; try { saved = localStorage.getItem('aiclub-theme'); } catch (e) {}
setTheme(saved === 'light' ? 'light' : 'dark');
$('#themeBtn').addEventListener('click', () => setTheme(root.dataset.theme === 'dark' ? 'light' : 'dark'));

/* reveal on scroll */
const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(e => {
  if (e.isIntersecting){ e.target.classList.add('in'); io.unobserve(e.target); }
}), {rootMargin:'0px 0px -8% 0px'}) : null;
$$('.reveal').forEach(el => io ? io.observe(el) : el.classList.add('in'));

/* events: this department's events + the club's next dated events */
const mine = (document.body.dataset.dept || '').split(' ').filter(Boolean);
const li = e => `<li class="card ev">
  <div class="d ${e.d ? '' : 'tbd'}">${e.d ? `<b>${e.d.getDate()}</b><small>${MONTHS[e.d.getMonth()]}</small>` : '<b>يُعلن الموعد</b>'}</div>
  <div><div class="tags"><span class="tag">${esc(e.type)}</span>${e.ph ? `<span class="tag">${esc(e.ph.title)}</span>` : ''}</div>
  <h3>${esc(e.title)}</h3><p>${e.d ? fmtDate(e.d) + ' · ' : ''}${esc(e.desc)}</p></div></li>`;
fetch('/data/events.json', {cache:'no-cache'}).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(data => {
  const today = startOfToday(), phases = data.phases || [];
  const all = (data.events || []).map(e => {
    const d = e.date ? D(e.date) : null, end = e.end ? D(e.end) : d;
    const ph = phases.find(p => p.id === e.phase);
    const past = d ? end < today : (ph ? D(ph.end) < today : false);
    return {...e, d, ph, past, depts: [].concat(e.dept || [])};
  }).filter(e => !e.past);
  const order = (a,b) => (a.d || (a.ph ? D(a.ph.start) : 0)) - (b.d || (b.ph ? D(b.ph.start) : 0));
  const deptList = all.filter(e => e.depts.some(x => mine.includes(x))).sort(order);
  const clubList = all.filter(e => e.d && !e.depts.length).sort(order).slice(0, 3);
  $('#deptEvents').innerHTML = deptList.length ? deptList.map(li).join('') : '<li class="empty">تُعلن فعاليات القسم قريبًا على قنوات النادي.</li>';
  $('#clubEvents').innerHTML = clubList.length ? clubList.map(li).join('') : '<li class="empty">تُعلن فعاليات النادي القادمة قريبًا.</li>';
}).catch(() => {
  $('#deptEvents').innerHTML = '<li class="empty">تعذّر تحميل الفعاليات حاليًا.</li>';
  $('#clubEvents').innerHTML = '';
});
})();
