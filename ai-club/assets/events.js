/* /events (grid + filter) and /events/<slug> (status, countdown, Hijri) */
(() => {
'use strict';
const C = window.CLUB, $$ = s => [...document.querySelectorAll(s)];
const t = C.today();
const status = el => {
  const s = el.dataset.date; if (!s) return 'tbd';
  if (el.dataset.done) return 'past';   // it took place (attendee feedback is in)
  const d = C.D(s), e = el.dataset.end ? C.D(el.dataset.end) : d;
  return e < t ? 'past' : (d <= t ? 'today' : 'up');
};
const LBL = {up: 'قادمة', today: 'اليوم', past: 'سابقة', tbd: 'يُعلن الموعد'};
/* grid */
const cards = $$('.evc');
cards.forEach(c => { const st = status(c); c.dataset.st = st; const b = c.querySelector('[data-status]'); if (b) { b.textContent = LBL[st]; b.className = 'evs ' + st; } });
let f = 'all';
function filter(){
  let n = 0;
  cards.forEach(c => { const st = c.dataset.st; const show = f === 'all' || (f === 'up' ? st !== 'past' : st === 'past'); c.hidden = !show; if (show) n++; });
  const em = document.getElementById('evEmpty'); if (em) em.hidden = n > 0;
}
$$('[data-f]').forEach(b => b.addEventListener('click', () => { f = b.dataset.f; $$('[data-f]').forEach(x => x.setAttribute('aria-pressed', x === b)); filter(); }));
if (cards.length) filter();
/* detail */
const sec = document.querySelector('.evd');
if (sec) {
  const st = status(sec); sec.dataset.st = st;
  const b = sec.querySelector('[data-status]'); if (b) { b.textContent = LBL[st]; b.className = 'evs ' + st; }
  $$('[data-hj]').forEach(x => { if (x.dataset.hj) x.textContent = C.hijri(C.D(x.dataset.hj)); });
  const cd = sec.querySelector('[data-countdown]');
  if (st === 'up' && cd) {
    const days = Math.round((C.D(sec.dataset.date) - t) / 864e5);
    cd.textContent = days === 1 ? 'يوم واحد' : days === 2 ? 'يومين' : days <= 10 ? `${days} أيام` : `${days} يوم`;
  }
}
})();
