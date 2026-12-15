/* /ask: the big robot chat */
(() => {
'use strict';
const chat = document.getElementById('chat'), form = document.getElementById('composer'), q = document.getElementById('q');
const send = text => { chat.classList.add('on'); window.CLUB.ask(text, chat); };
form.addEventListener('submit', e => { e.preventDefault(); const v = q.value.trim(); if (v) { q.value = ''; send(v); } });
q.addEventListener('keydown', e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); form.requestSubmit(); } });
document.querySelectorAll('.qa').forEach(b => b.addEventListener('click', () => send(b.dataset.q)));
const preset = new URLSearchParams(location.search).get('q');
if (preset) send(preset.slice(0, 200));
})();
