/* shared helpers for data-driven pages */
(() => {
'use strict';
const C = window.CLUB;
C.D = s => { const [y,m,d] = s.split('-').map(Number); return new Date(y, m-1, d); };
C.today = () => { const t = new Date(); t.setHours(0,0,0,0); return t; };
C.fmt = d => `${C.DAYS[d.getDay()]} ${d.getDate()} ${C.MONTHS[d.getMonth()]} ${d.getFullYear()}`;
let hijri = null; try { hijri = new Intl.DateTimeFormat('ar-SA-u-ca-islamic-umalqura-nu-latn', {day: 'numeric', month: 'long', year: 'numeric'}); } catch (e) {}
C.hijri = d => hijri ? hijri.format(d).replace(/\s?هـ$/, '') + ' هـ' : '';
C.getJSON = url => fetch(url, {cache: 'no-cache'}).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); });
C.events = () => C.getJSON('/data/events.json').then(data => {
  const t = C.today(), phases = (data.phases || []).map(p => ({...p, s: C.D(p.start), e: C.D(p.end)}));
  const events = (data.events || []).map(e => {
    const d = e.date ? C.D(e.date) : null, end = e.end ? C.D(e.end) : d, ph = phases.find(p => p.id === e.phase);
    return {...e, d, end, ph, past: d ? end < t : (ph ? ph.e < t : false), depts: [].concat(e.dept || [])};
  });
  return {phases, events};
});
C.order = (a, b) => (a.d || (a.ph ? a.ph.s : 0)) - (b.d || (b.ph ? b.ph.s : 0));
C.evItem = (e, opts = {}) => `<li class="ev${e.past ? ' past' : ''}">
  <div class="d ${e.d ? '' : 'tbd'}">${e.d ? `<b>${e.d.getDate()}</b><small>${C.MONTHS[e.d.getMonth()]}</small>` : '<b>يُعلن<br>الموعد</b>'}</div>
  <div class="ev-b"><div class="tags"><span class="tag">${C.esc(e.type)}</span>${e.ph ? `<span class="tag">${C.esc(e.ph.title)}</span>` : ''}${e.past ? '<span class="tag">انتهت</span>' : ''}</div>
  <h3>${C.esc(e.title)}</h3><p>${e.d ? `${C.fmt(e.d)} · <span class="hj">${C.hijri(e.d)}</span><br>` : ''}${C.esc(e.desc)}</p>
  ${e.img ? `<a class="ev-img" href="${C.esc(e.img)}" target="_blank" rel="noopener" aria-label="افتح صورة ${C.esc(e.title)}"><img src="${C.esc(e.img)}" alt="صورة ${C.esc(e.title)}" loading="lazy"${e.imgW ? ` width="${+e.imgW}" height="${+e.imgH}"` : ''}></a>` : ''}
  ${e.slug ? `<a class="ev-more" href="/events/${C.esc(e.slug)}">التفاصيل ←</a>` : ''}
  ${opts.ics && e.d && !e.past ? `<button class="ics" type="button" data-ics="${C.esc(e.title)}|${e.date}|${e.end || ''}">+ أضف لتقويمك</button>` : ''}</div></li>`;
/* .ics download for one all-day event */
document.addEventListener('click', ev => {
  const b = ev.target.closest('[data-ics]'); if (!b) return;
  const [title, start, end] = b.dataset.ics.split('|');
  const day = s => s.replace(/-/g, ''), next = s => { const d = C.D(s); d.setDate(d.getDate() + 1); return d.getFullYear() + String(d.getMonth()+1).padStart(2,'0') + String(d.getDate()).padStart(2,'0'); };
  const ics = ['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//EWA AI Club//AR','BEGIN:VEVENT',`UID:${day(start)}-${encodeURIComponent(title).slice(0,40)}@ewa-ai.vercel.app`,
    `DTSTAMP:${new Date().toISOString().replace(/[-:]/g,'').slice(0,15)}Z`,`DTSTART;VALUE=DATE:${day(start)}`,`DTEND;VALUE=DATE:${next(end || start)}`,
    `SUMMARY:${title.replace(/[,;]/g, ' ')} · نادي الذكاء الاصطناعي`,'URL:https://ewa-ai.vercel.app/calendar','END:VEVENT','END:VCALENDAR'].join('\r\n');
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([ics], {type: 'text/calendar'})); a.download = 'ewa-ai-club-' + start + '.ics';
  document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
});
})();
