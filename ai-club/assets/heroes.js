/* /heroes: latest announced round (name + title only) */
(() => {
'use strict';
const C = window.CLUB, esc = C.esc, box = document.getElementById('heroBox');
const CROWN = '<svg class="crown" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M3 8l4.5 4L12 5l4.5 7L21 8l-2 11H5z"/></svg>';
C.getJSON('/data/heroes.json').then(d => {
  const t = C.today();
  const rounds = (d.rounds || []).filter(r => r.announced && C.D(r.announced) <= t && Array.isArray(r.heroes) && r.heroes.length).sort((a,b) => C.D(b.announced) - C.D(a.announced));
  if (!rounds.length) { box.innerHTML = `<div class="panel pad hero-empty reveal">${CROWN}<h2>أول جولة أبطال بعد التدشين</h2><p>نعلن الأبطال بعد التدشين الأولي، ثم كل أسبوعين. نعرض الاسم واللقب فقط، وبموافقة صاحبه.</p></div>`; C.reveal(box); return; }
  const r = rounds[0], [star, ...rest] = r.heroes, ini = n => esc(String(n).trim()[0] || '?');
  box.innerHTML = `<div class="heroes"><div class="panel star reveal">${CROWN}<span class="av">${ini(star.name)}</span><h2>${esc(star.name)}</h2><small>${esc(star.title || 'نجم النادي')}</small><p class="muted">الجولة ${esc(r.round)} · ${C.fmt(C.D(r.announced))}</p></div>
    <ul class="hero-list">${rest.map(h => `<li class="panel reveal"><span class="av">${ini(h.name)}</span><div><b>${esc(h.name)}</b><small>${esc(h.title || 'بطل الجولة')}</small></div></li>`).join('')}</ul></div>`;
  C.reveal(box);
}).catch(() => { box.innerHTML = '<p class="empty">تعذّر تحميل الأبطال حاليًا.</p>'; });
})();
