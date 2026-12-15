/* department page: this department's events + the club's next dated events */
(() => {
'use strict';
const C = window.CLUB, mine = (document.body.dataset.dept || '').split(' ').filter(Boolean);
C.events().then(({events}) => {
  const up = events.filter(e => !e.past);
  const dept = up.filter(e => e.depts.some(x => mine.includes(x))).sort(C.order);
  const club = up.filter(e => e.d && !e.depts.length).sort(C.order).slice(0, 3);
  document.getElementById('deptEvents').innerHTML = dept.length ? dept.map(e => C.evItem(e)).join('') : '<li class="empty">تُعلن فعاليات القسم قريبًا على قنوات النادي.</li>';
  document.getElementById('clubEvents').innerHTML = club.length ? club.map(e => C.evItem(e, {ics: true})).join('') : '<li class="empty">تُعلن فعاليات النادي القادمة قريبًا.</li>';
}).catch(() => { document.getElementById('deptEvents').innerHTML = '<li class="empty">تعذّر تحميل الفعاليات حاليًا.</li>'; });
})();
