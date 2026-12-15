/* /calendar: month grid (Gregorian + Hijri), phases, upcoming/past list with .ics */
(() => {
'use strict';
const C = window.CLUB, $ = s => document.querySelector(s);
let EV = [], PH = [], view = 'up', cur = null;
let hMonth = null; try { hMonth = new Intl.DateTimeFormat('ar-SA-u-ca-islamic-umalqura-nu-latn', {month: 'long', year: 'numeric'}); } catch (e) {}
let hDay = null; try { hDay = new Intl.DateTimeFormat('ar-SA-u-ca-islamic-umalqura-nu-latn', {day: 'numeric'}); } catch (e) {}
const same = (a, b) => a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate();
function month(){
  const y = cur.getFullYear(), m = cur.getMonth(), first = new Date(y, m, 1), days = new Date(y, m + 1, 0).getDate(), t = C.today();
  $('#calTitle').textContent = `${C.MONTHS[m]} ${y}`;
  $('#calHijri').textContent = hMonth ? `${hMonth.format(first)} – ${hMonth.format(new Date(y, m, days))}`.replace(/ هـ/g, '') + ' هـ' : '';
  let html = '';
  for (let i = 0; i < first.getDay(); i++) html += '<span class="cell pad"></span>';
  for (let d = 1; d <= days; d++) {
    const date = new Date(y, m, d);
    const evs = EV.filter(e => e.d && date >= e.d && date <= (e.end || e.d));
    const ph = PH.find(p => date >= p.s && date <= p.e);
    html += `<span class="cell${same(date, t) ? ' today' : ''}${evs.length ? ' has' : ''}${ph ? ' ph-' + ph.id : ''}" role="gridcell"${evs.length ? ` title="${C.esc(evs.map(e => e.title).join('، '))}"` : ''}>
      <b>${d}</b><small>${hDay ? hDay.format(date) : ''}</small>${evs.map(e => `<em>${C.esc(e.title)}</em>`).join('')}</span>`;
  }
  $('#calCells').innerHTML = html;
}
function list(){
  const items = EV.filter(e => view === 'past' ? e.past : !e.past).sort(C.order);
  if (view === 'past') items.reverse();
  $('#evList').innerHTML = items.length ? items.map(e => C.evItem(e, {ics: true})).join('') : `<li class="empty">${view === 'past' ? 'ما فيه فعاليات سابقة بعد.' : 'تُعلن الفعاليات القادمة قريبًا.'}</li>`;
}
document.querySelectorAll('[data-ev]').forEach(b => b.addEventListener('click', () => { view = b.dataset.ev; document.querySelectorAll('[data-ev]').forEach(x => x.setAttribute('aria-pressed', x === b)); list(); }));
$('#calPrev').addEventListener('click', () => { cur = new Date(cur.getFullYear(), cur.getMonth() - 1, 1); month(); });
$('#calNext').addEventListener('click', () => { cur = new Date(cur.getFullYear(), cur.getMonth() + 1, 1); month(); });
C.events().then(({events, phases}) => {
  EV = events; PH = phases; const t = C.today();
  const next = events.filter(e => e.d && !e.past).sort(C.order)[0];
  cur = new Date((next ? next.d : t).getFullYear(), (next ? next.d : t).getMonth(), 1);
  $('#phases').innerHTML = phases.map((p, i) => { const st = t > p.e ? 'done' : (t >= p.s ? 'now' : ''); return `<div class="phase ${st}"><span class="num">${String(i+1).padStart(2,'0')}</span><div><small>${C.esc(p.period)}</small><b>${C.esc(p.title)}</b><p>${C.esc(p.summary)}</p></div></div>`; }).join('');
  month(); list();
}).catch(() => { $('#evList').innerHTML = '<li class="empty">تعذّر تحميل الفعاليات حاليًا.</li>'; });
})();
