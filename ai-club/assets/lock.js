/* Visions projects: the cards are public, opening a project needs the PIN.
   The links live encrypted in /data/visions-lock.json (tools/ewa-ai-club/portal_encrypt.py). */
(() => {
'use strict';
const KEY = 'aiclub-visions', ub64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
let LINKS = null, pending = null;
async function unlock(pin){
  const r = await fetch('/data/visions-lock.json', {cache: 'no-cache'});
  if (!r.ok) throw new Error('net');
  const box = await r.json();
  const base = await crypto.subtle.importKey('raw', new TextEncoder().encode(pin), 'PBKDF2', false, ['deriveKey']);
  const key = await crypto.subtle.deriveKey({name: 'PBKDF2', hash: 'SHA-256', salt: ub64(box.salt), iterations: box.iter}, base, {name: 'AES-GCM', length: 256}, false, ['decrypt']);
  try { return JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({name: 'AES-GCM', iv: ub64(box.iv)}, key, ub64(box.ct)))); }
  catch (e) { throw new Error('pin'); }
}
const safe = u => typeof u === 'string' && /^https:\/\//.test(u);
function openIn(win, id){
  const u = LINKS && LINKS[id];
  if (!safe(u)) { if (win) win.close(); return false; }
  if (win) { win.opener = null; win.location.href = u; } else window.open(u, '_blank', 'noopener');
  return true;
}
const LOCK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>';
const box = document.createElement('div');
box.className = 'lk'; box.hidden = true;
box.innerHTML = `<form class="lk-card panel" role="dialog" aria-modal="true" aria-labelledby="lkT" novalidate>
  <span class="lk-ic">${LOCK}</span><h3 id="lkT">المشروع خاص</h3>
  <p>تقدر تتعرّف على فكرة المشروع من هنا. فتح المشروع نفسه يحتاج الرمز.</p>
  <label class="sr" for="lkPin">الرمز</label><input id="lkPin" type="password" inputmode="numeric" autocomplete="off" maxlength="16" dir="ltr" placeholder="••••">
  <p class="lk-err" role="alert" aria-live="assertive"></p>
  <div class="lk-act"><button class="btn btn-teal" type="submit">افتح المشروع</button><button class="btn btn-ghost" type="button" data-x>إلغاء</button></div></form>`;
document.body.appendChild(box);
const form = box.querySelector('form'), pin = box.querySelector('#lkPin'), err = box.querySelector('.lk-err'), go = form.querySelector('[type=submit]');
let back = null;
const close = () => { box.hidden = true; pending = null; err.textContent = ''; pin.value = ''; if (back) back.focus(); };
box.addEventListener('click', e => { if (e.target === box || e.target.closest('[data-x]')) close(); });
box.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
form.addEventListener('submit', async e => {
  e.preventDefault();
  if (!pin.value) { err.textContent = 'اكتب الرمز.'; pin.focus(); return; }
  const win = window.open('about:blank', '_blank');
  go.disabled = true; go.textContent = 'جاري الفتح…'; err.textContent = '';
  try {
    LINKS = await unlock(pin.value);
    try { sessionStorage.setItem(KEY, pin.value); } catch (x) {}
    const id = pending; close();
    if (!openIn(win, id)) alert('رابط المشروع غير متوفر حاليًا.');
  } catch (x) {
    if (win) win.close();
    err.textContent = x.message === 'pin' ? 'الرمز غير صحيح.' : 'تعذّر التحقق. جرّب مرة ثانية.';
    pin.select();
  } finally { go.disabled = false; go.textContent = 'افتح المشروع'; }
});
document.addEventListener('click', async e => {
  const b = e.target.closest('[data-lock]'); if (!b) return;
  e.preventDefault();
  const id = b.dataset.lock;
  if (LINKS) { openIn(null, id); return; }
  let saved = null; try { saved = sessionStorage.getItem(KEY); } catch (x) {}
  if (saved) {
    const win = window.open('about:blank', '_blank');
    try { LINKS = await unlock(saved); openIn(win, id); return; } catch (x) { if (win) win.close(); try { sessionStorage.removeItem(KEY); } catch (y) {} }
  }
  pending = id; back = b; box.hidden = false; pin.focus();
});
})();
