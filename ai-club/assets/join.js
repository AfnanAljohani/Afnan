/* /join: department chips */
(() => {
'use strict';
const chips = [...document.querySelectorAll('.jchip')], out = document.getElementById('picked');
const update = () => {
  const on = chips.filter(c => c.getAttribute('aria-pressed') === 'true').map(c => c.textContent.trim());
  out.textContent = on.length ? 'اخترت: ' + on.join('، ') + '. حدّدها في النموذج.' : 'اختر قسم أو أكثر، وبتحدده بعدين في النموذج.';
};
chips.forEach(c => c.addEventListener('click', () => { c.setAttribute('aria-pressed', c.getAttribute('aria-pressed') === 'true' ? 'false' : 'true'); update(); }));
})();
