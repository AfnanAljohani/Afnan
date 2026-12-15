/* EWA AI Club — shared behaviour: theme, nav, page transitions, robot eyes, robot chatbot */
(() => {
'use strict';
const root = document.documentElement;
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const JOIN_URL = 'https://docs.google.com/forms/d/e/1FAIpQLSePc471euGqAoPDGPiZRloigD1MBk50SrgGM7idbElst44Fdg/viewform';
const MONTHS = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر'];
const DAYS = ['الأحد','الاثنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت'];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

const ROBOT = `<svg class="robot" viewBox="0 0 120 120" aria-hidden="true"><g class="r-sig"><circle cx="60" cy="13" r="9"/><circle cx="60" cy="13" r="14"/></g><path class="r-line" d="M60 30V17"/><circle class="r-ant" cx="60" cy="13" r="4.5"/><path class="r-line r-head" d="M36 30H84L94 40V76L84 88H36L26 76V40Z"/><path class="r-line" d="M26 58H18M94 58H102"/><circle class="r-ear" cx="14.5" cy="58" r="4"/><circle class="r-ear" cx="105.5" cy="58" r="4"/><path class="r-line r-circ" d="M48 56L60 46L72 56L68 72H52Z"/><g class="r-nodes"><circle cx="36" cy="30" r="3"/><circle cx="84" cy="30" r="3"/><circle cx="94" cy="40" r="3"/><circle cx="94" cy="76" r="3"/><circle cx="84" cy="88" r="3"/><circle cx="36" cy="88" r="3"/><circle cx="26" cy="76" r="3"/><circle cx="26" cy="40" r="3"/><circle cx="60" cy="46" r="2.6"/><circle cx="52" cy="72" r="2.6"/><circle cx="68" cy="72" r="2.6"/></g><g class="r-eyes"><circle class="r-ring" cx="48" cy="56" r="7"/><circle class="r-ring" cx="72" cy="56" r="7"/><circle class="r-pupil" cx="48" cy="56" r="3.6"/><circle class="r-pupil" cx="72" cy="56" r="3.6"/></g></svg>`;
window.CLUB = { ROBOT, JOIN_URL, MONTHS, DAYS, esc };

/* join links */
$$('[data-join]').forEach(a => { a.href = JOIN_URL; a.target = '_blank'; a.rel = 'noopener'; });

/* theme (the join page is always light) */
const fixed = document.body.dataset.theme;
const MOON = '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>';
const SUN = '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>';
function setTheme(t, save){
  root.dataset.theme = t;
  const ico = $('#themeIco'); if (ico) ico.innerHTML = t === 'dark' ? MOON : SUN;
  const m = $('meta[name=theme-color]'); if (m) m.content = t === 'dark' ? '#07111d' : '#f3f6fa';
  if (save) { try { localStorage.setItem('aiclub-theme', t); } catch (e) {} }
}
let saved = null; try { saved = localStorage.getItem('aiclub-theme'); } catch (e) {}
setTheme(fixed || (saved === 'light' ? 'light' : 'dark'));
$('#themeBtn')?.addEventListener('click', () => setTheme(root.dataset.theme === 'dark' ? 'light' : 'dark', true));

/* nav: active link, "more" menu, mobile menu */
const here = location.pathname.replace(/\.html$/, '').replace(/\/$/, '') || '/';
$$('.links a, .mnav a').forEach(a => {
  const p = (a.getAttribute('href') || '').replace(/\/$/, '') || '/';
  if (p === here || (p !== '/' && here.startsWith(p + '/'))) a.setAttribute('aria-current', 'page');
});
$$('.nav .more').forEach(m => {
  const b = $('button', m);
  b.addEventListener('click', e => { e.stopPropagation(); m.classList.toggle('open'); b.setAttribute('aria-expanded', m.classList.contains('open')); });
});
document.addEventListener('click', () => $$('.more.open').forEach(m => m.classList.remove('open')));
const mnav = $('.mnav');
$('.menu-btn')?.addEventListener('click', () => { mnav.classList.add('open'); $('.x', mnav)?.focus(); });
$('.mnav .x')?.addEventListener('click', () => mnav.classList.remove('open'));

/* page transitions: the robot outline draws itself */
const veil = document.createElement('div');
veil.className = 'veil'; veil.setAttribute('aria-hidden', 'true'); veil.innerHTML = ROBOT;
document.body.appendChild(veil);
requestAnimationFrame(() => requestAnimationFrame(() => root.classList.remove('entering')));
window.addEventListener('pageshow', e => { if (e.persisted) { veil.classList.remove('on'); root.classList.remove('entering'); } });
document.addEventListener('click', e => {
  const a = e.target.closest('a[href]');
  if (!a || reduced || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
  const url = new URL(a.href, location.href);
  if (a.target === '_blank' || url.origin !== location.origin || a.hasAttribute('download')) return;
  if (url.pathname === location.pathname) return;
  if (/\.(pdf|png|jpe?g|zip)$/i.test(url.pathname)) return;
  e.preventDefault();
  veil.classList.add('on');
  setTimeout(() => { location.href = url.href; }, 420);
});

/* reveal on scroll */
const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(x => {
  if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); }
}), {rootMargin: '0px 0px -8% 0px'}) : null;
window.CLUB.reveal = (scope = document) => $$('.reveal:not(.in)', scope).forEach(el => io ? io.observe(el) : el.classList.add('in'));
window.CLUB.reveal();

/* robot eyes follow the cursor */
if (!reduced) {
  let raf = 0, mx = 0, my = 0;
  addEventListener('pointermove', e => { mx = e.clientX; my = e.clientY; if (!raf) raf = requestAnimationFrame(look); }, {passive: true});
  function look(){
    raf = 0;
    $$('svg.robot').forEach(s => {
      const r = s.getBoundingClientRect(); if (!r.width || r.bottom < 0 || r.top > innerHeight) return;
      const dx = mx - (r.left + r.width / 2), dy = my - (r.top + r.height * .47);
      const d = Math.hypot(dx, dy) || 1, k = Math.min(1, d / 260) * 2.4;
      s.style.setProperty('--ex', (dx / d * k).toFixed(2) + 'px');
      s.style.setProperty('--ey', (dy / d * k).toFixed(2) + 'px');
    });
  }
}

/* ===== the club robot: answers from the site's own content (no external AI) ===== */
const norm = s => String(s).toLowerCase().replace(/[ً-ْـ]/g, '').replace(/[أإآ]/g, 'ا').replace(/ة/g, 'ه').replace(/ى/g, 'ي').replace(/[؟?!.,،]/g, ' ');
const DEPTS = [
  {k:['ai lab','لاب','تدريب','التطوير','ورش','ورشه','دورات'], t:'AI Lab · التدريب والتطوير', u:'/stations/ai-lab', d:'ورش تطبيقية بدل المحاضرات، وجلسة AI Byte كل أسبوع، ودورات لكل المستويات.'},
  {k:['forge','مشاريع','مشروع','نموذج'], t:'AI Forge · المشاريع', u:'/stations/ai-forge-visions#forge', d:'يحوّل الأفكار لمشاريع ونماذج أولية بفرق متعددة المهارات.'},
  {k:['visions','رويه','الرؤي','رؤى'], t:'Visions · الرؤى', u:'/stations/ai-forge-visions#visions', d:'يستقبل أفكار المتدربين ويقيّمها ويرافق صاحبها لين النموذج الأولي.\nومن مشاريعه: الشاشة التدريبية الذكية، والتحضير الذكي، ومأمن، ورؤية السلامة. <a href="/projects">المشاريع ←</a>'},
  {k:['creative','studio','تصميم','استوديو','ستوديو'], t:'Creative Studio · التصميم والفعاليات', u:'/stations/creative-studio', d:'فعاليات النادي وتصاميمه ومحتواه المرئي.'},
  {k:['speaker','خطابه','القاء','عرض','تقديم'], t:'AI Speaker · الخطابة والإلقاء', u:'/stations/ai-speaker', d:'جلسة إلقاء كل أسبوع، ونجهّزك تعرض فكرتك بثقة.'},
  {k:['connect','علاقات','تسويق','شراكات','خبراء'], t:'AI Connect · العلاقات العامة', u:'/stations/ai-connect', d:'الخبراء والشراكات وإعلانات النادي.'},
];
let EVENTS = null;
function loadEvents(){
  if (!EVENTS) EVENTS = fetch('/data/events.json', {cache: 'no-cache'}).then(r => r.ok ? r.json() : {events: []}).catch(() => ({events: []}));
  return EVENTS;
}
function nextEvents(data, n = 2){
  const t = new Date(); t.setHours(0,0,0,0);
  return (data.events || []).filter(e => e.date).map(e => { const [y,m,d] = e.date.split('-').map(Number); return {...e, d: new Date(y, m-1, d)}; })
    .filter(e => e.d >= t).sort((a,b) => a.d - b.d).slice(0, n);
}
let PROJECTS = null;
function loadProjects(){
  if (!PROJECTS) PROJECTS = fetch('/data/projects.json', {cache: 'no-cache'}).then(r => r.ok ? r.json() : {}).then(d => d.projects || []).catch(() => []);
  return PROJECTS;
}
const has = (q, words) => words.some(w => q.includes(norm(w)));
async function answer(raw){
  const q = norm(raw);
  if (has(q, ['السلام','هلا','مرحبا','اهلا','هاي','صباح','مساء'])) return 'هلا والله! أنا روبوت النادي.\nاسألني عن الأقسام، أو الفعالية الجاية، أو كيف تنضم.';
  if (has(q, ['شكرا','مشكور','يعطيك','تسلم'])) return 'العفو! إذا عندك سؤال ثاني أنا هنا.';
  if (has(q, ['مشاريع النادي','مشاريعكم','وش المشاريع','مشاريع حقيقيه','الشاشه','التحضير','تحضير','منصه الحضور'])) {
    const pj = await loadProjects();
    if (!pj.length) return 'مشاريع النادي تلقاها في <a href="/projects">صفحة المشاريع</a>.';
    return 'من مشاريع قسم Visions:\n' + pj.map(p => `• <b>${esc(p.title)}</b>: ${esc(p.summary)}`).join('\n') + '\n<a href="/projects">شوف المشاريع ←</a>';
  }
  const dep = DEPTS.find(d => has(q, d.k));
  if (dep && !has(q, ['اقسام','الاقسام','كل الاقسام'])) return `<b>${dep.t}</b>\n${dep.d}\n<a href="${dep.u}">افتح صفحة القسم ←</a>`;
  if (has(q, ['قسم','اقسام','الاقسام','فريق'])) return 'عندنا خمس أقسام:\n' + DEPTS.filter(d => d.t !== 'Visions · الرؤى').map(d => `• <a href="${d.u}">${d.t.replace('AI Forge · المشاريع','AI Forge & Visions · المشاريع والرؤى')}</a>`).join('\n') + '\nوممثل المتدربين (Trainee Voice) يوصل ملاحظاتكم لإدارة النادي.';
  if (has(q, ['متي','فعاليه','فعاليات','التدشين','الدوره','موعد','تقويم','الجايه','القادمه','وقت'])) {
    const ev = nextEvents(await loadEvents());
    if (!ev.length) return 'ما فيه فعاليات معلنة الحين. تابع <a href="/calendar">التقويم</a>.';
    return 'الفعاليات الجاية:\n' + ev.map(e => `• <b>${esc(e.title)}</b> · ${DAYS[e.d.getDay()]} ${e.d.getDate()} ${MONTHS[e.d.getMonth()]}`).join('\n') + '\n<a href="/calendar">شوف التقويم كامل ←</a>';
  }
  if (has(q, ['انضم','اسجل','تسجيل','سجل','اشترك','عضويه','عضو'])) return `النادي مفتوح لكل متدربي أكاديمية الطاقة والمياه.\nسجّل من النموذج، واختر القسم اللي يناسبك.\n<a href="${JOIN_URL}" target="_blank" rel="noopener">نموذج التسجيل ←</a>`;
  if (has(q, ['فكره','فكرتي','ابتكار','اقتراح'])) return 'عندك فكرة؟ قسم Visions يستقبلها ويقيّمها ويرافقك لين النموذج الأولي.\n<a href="/stations/ai-forge-visions#visions">قسم Visions ←</a>';
  if (has(q, ['رئيس','قائد','قاده','مشرف','مستشار','نائب','مين يدير'])) return 'قيادة النادي:\n• رئيسة النادي: أفنان الجهني\n• نائبة الرئيسة: سارة الشمراني\n• مستشار النادي: فهد اليامي\n• المشرف: د. مو مدواني\nوكل قسم له قائد، تلقاه في <a href="/stations">صفحة الأقسام</a>.';
  if (has(q, ['سيره ذاتيه','سيرتي','مقابله','وظيفه','وظيفي','مهارات شخصيه','مهاراتي','اطور نفسي','تطوير نفسي','لينكد'])) return 'في <a href="/library#prompts">مكتبة البرومبتات</a> تلقى برومبتات جاهزة لتطوير مهاراتك الشخصية، ولتجهيز سيرتك والتدرّب على المقابلات وخطة أول 90 يوم في الوظيفة.';
  if (has(q, ['برومبت','مكتبه','مصادر','منصات','اتعلم','كورس'])) return 'في <a href="/library">المكتبة</a> تلقى منصات تعلّم موثوقة وبرومبتات جاهزة لكل قسم.';
  if (has(q, ['وش النادي','عن النادي','هدف','اهداف','رساله','ليش'])) return 'نادي تطبيقي ينقل التعلّم من القاعة إلى المشروع والأثر، ويديره المتدربون تحت مظلة قسم الابتكار والإبداع.\n<a href="/about">اعرف أكثر ←</a>';
  if (has(q, ['شكوي','ملاحظه','استفسار','مشكله','اقترح'])) return 'ممثل المتدربين (Trainee Voice) يستقبل ملاحظاتكم ويوصلها لإدارة النادي، ويتابع الرد عليها.';
  return 'ما عندي جواب أكيد على هذا للحين.\nجرّب تسألني عن: الأقسام، الفعالية الجاية، أو كيف تنضم.';
}
window.CLUB.answer = answer;
window.CLUB.ask = async function(text, list){
  const me = document.createElement('div'); me.className = 'msg me'; me.textContent = text; list.appendChild(me);
  const bot = document.createElement('div'); bot.className = 'msg bot-m'; bot.innerHTML = '<span class="typing" aria-label="يكتب"><i></i><i></i><i></i></span>'; list.appendChild(bot);
  list.scrollTop = list.scrollHeight;
  const [html] = await Promise.all([answer(text), new Promise(r => setTimeout(r, reduced ? 0 : 650))]);
  bot.innerHTML = html; list.scrollTop = list.scrollHeight;
};

/* floating launcher (every page except /ask) */
if (!document.body.hasAttribute('data-no-bot')) {
  const bot = document.createElement('div');
  bot.className = 'bot';
  bot.innerHTML = `
    <div class="bot-panel" role="dialog" aria-label="روبوت النادي">
      <div class="bp-head">${ROBOT}<div><b>روبوت النادي</b><small><i></i>يرد من محتوى الموقع <span class="beta">BETA</span></small></div>
        <button class="x" type="button" aria-label="إغلاق"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg></button></div>
      <div class="bp-msgs" aria-live="polite"><div class="msg bot-m">هلا! أنا روبوت النادي. وش ودّك تعرف؟</div></div>
      <div class="bp-quick"><button class="chip" type="button">وش أقسام النادي؟</button><button class="chip" type="button">متى الفعالية الجاية؟</button><button class="chip" type="button">كيف أنضم؟</button></div>
      <form class="bp-form"><input type="text" placeholder="اكتب سؤالك…" aria-label="سؤالك" maxlength="200"><button class="send" type="submit" aria-label="إرسال"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 2 11 13M22 2l-7 20-4-9-9-4 20-7z"/></svg></button></form>
    </div>
    <span class="bot-bubble">عندك سؤال؟</span>
    <button class="bot-btn" type="button" aria-label="افتح روبوت النادي" aria-expanded="false">${ROBOT}</button>`;
  document.body.appendChild(bot);
  const list = $('.bp-msgs', bot), input = $('input', bot), btn = $('.bot-btn', bot);
  const toggle = open => { bot.classList.toggle('open', open); btn.setAttribute('aria-expanded', open); if (open) setTimeout(() => input.focus(), 50); };
  btn.addEventListener('click', () => toggle(!bot.classList.contains('open')));
  $('.x', bot).addEventListener('click', () => toggle(false));
  $$('.bp-quick .chip', bot).forEach(c => c.addEventListener('click', () => window.CLUB.ask(c.textContent, list)));
  $('form', bot).addEventListener('submit', e => { e.preventDefault(); const v = input.value.trim(); if (v) { input.value = ''; window.CLUB.ask(v, list); } });
  addEventListener('keydown', e => { if (e.key === 'Escape') toggle(false); });
  let seen = false; try { seen = sessionStorage.getItem('aiclub-bot-hello'); } catch (e) {}
  if (!seen) setTimeout(() => { bot.classList.add('hello'); try { sessionStorage.setItem('aiclub-bot-hello', '1'); } catch (e) {} setTimeout(() => bot.classList.remove('hello'), 5200); }, 1800);
}
})();
