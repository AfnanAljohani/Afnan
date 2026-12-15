/* Home: particles rise from water ripples and settle into the club robot. */
(() => {
'use strict';
const {MONTHS, DAYS, esc} = window.CLUB;

/* next event chip */
fetch('/data/events.json', {cache: 'no-cache'}).then(r => r.json()).then(d => {
  const t = new Date(); t.setHours(0,0,0,0);
  const ev = (d.events || []).filter(e => e.date).map(e => { const [y,m,dd] = e.date.split('-').map(Number); return {...e, d: new Date(y, m-1, dd)}; })
    .filter(e => e.d >= t).sort((a,b) => a.d - b.d)[0];
  const chip = document.getElementById('nextChip');
  if (ev) chip.querySelector('span').innerHTML = `الجاية: <b>${esc(ev.title)}</b> · ${DAYS[ev.d.getDay()]} ${ev.d.getDate()} ${MONTHS[ev.d.getMonth()]}`;
  else chip.hidden = true;
}).catch(() => {});

const cv = document.getElementById('field');
if (!cv || !cv.getContext) return;
const ctx = cv.getContext('2d');
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const small = matchMedia('(max-width: 700px)').matches;
const N = small ? 900 : 2600;
let W = 0, H = 0, dpr = 1, P = [], t0 = 0, running = true, mouse = {x: -1e4, y: -1e4};
let water = {x: 0, y: 0, rx: 0}, bot = {x: 0, y: 0, s: 1};

/* draw the robot in flat colors on a small canvas, then sample its pixels */
function targets(){
  const S = 240, c = document.createElement('canvas'); c.width = c.height = S;
  const g = c.getContext('2d'), k = S / 120;
  g.lineCap = g.lineJoin = 'round';
  const line = (pts, w = 4) => { g.beginPath(); pts.forEach(([x,y], i) => i ? g.lineTo(x*k, y*k) : g.moveTo(x*k, y*k)); g.lineWidth = w*k; g.stroke(); };
  const dot = (x, y, r) => { g.beginPath(); g.arc(x*k, y*k, r*k, 0, 7); g.fill(); };
  g.strokeStyle = g.fillStyle = '#ffffff';
  line([[60,30],[60,17]]);
  line([[36,30],[84,30],[94,40],[94,76],[84,88],[36,88],[26,76],[26,40],[36,30]]);
  line([[26,58],[18,58]]); line([[94,58],[102,58]]);
  line([[48,56],[60,46],[72,56],[68,72],[52,72],[48,56]], 2.6);
  [[36,30],[84,30],[94,40],[94,76],[84,88],[36,88],[26,76],[26,40]].forEach(([x,y]) => dot(x, y, 3.4));
  g.fillStyle = g.strokeStyle = '#00ffee';
  dot(14.5, 58, 4.4); dot(105.5, 58, 4.4);
  g.lineWidth = 2.8*k; [[48,56],[72,56]].forEach(([x,y]) => { g.beginPath(); g.arc(x*k, y*k, 7*k, 0, 7); g.stroke(); });
  g.fillStyle = '#ffffff'; dot(48, 56, 3.6); dot(72, 56, 3.6);
  g.fillStyle = '#ff6a00'; dot(60, 13, 5);
  const px = g.getImageData(0, 0, S, S).data, out = [];
  for (let y = 0; y < S; y += 2) for (let x = 0; x < S; x += 2) {
    const i = (y*S + x)*4; if (px[i+3] < 140) continue;
    const r = px[i], gg = px[i+1], b = px[i+2];
    const kind = r > 200 && gg < 150 ? 'o' : (r < 80 && gg > 200 ? 't' : 'w');
    out.push([x/S - .5, y/S - .5, kind]);
  }
  return out;
}
const PTS = targets();
const SPARK = ['#f26b3a','#e7b85c','#e2559b','#5aa0f0','#3fbf7f'];

function layout(){
  dpr = Math.min(2, devicePixelRatio || 1);
  W = cv.clientWidth; H = cv.clientHeight;
  cv.width = W*dpr; cv.height = H*dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  const wide = W > 900, VH = Math.min(H, innerHeight);
  bot.s = Math.min(wide ? H*.5 : VH*.27, wide ? W*.34 : W*.6);
  bot.x = W*.5; bot.y = wide ? H*.36 : VH*.27;
  water = {x: bot.x, y: wide ? H*.74 : VH*.47, rx: Math.min(W*.42, 520)};
}
function seed(){
  P = [];
  for (let i = 0; i < N; i++) {
    const p = PTS[(Math.random()*PTS.length)|0];
    let col = p[2] === 'o' ? '#ff8a5c' : p[2] === 't' ? '#3fd6cf' : (Math.random() < .5 ? '#e8f3ff' : '#7fe3dc');
    if (p[2] === 'w' && Math.random() < .035) col = SPARK[(Math.random()*SPARK.length)|0];
    const a = Math.random()*Math.PI*2, r = Math.random();
    const dk = p[2] === 'o' ? '#e2551f' : p[2] === 't' ? '#0f8f8b' : (col.startsWith('#e8') || col.startsWith('#7f') ? (Math.random() < .5 ? '#16324f' : '#1c8f8b') : col);
    P.push({dk, tx: p[0], ty: p[1], jx: (Math.random()-.5)*.012, jy: (Math.random()-.5)*.012,
      sx: Math.cos(a)*r, sy: Math.sin(a)*r*.22, delay: Math.random()*1.6 + (p[1] + .5)*.6,
      x: 0, y: 0, vx: 0, vy: 0, ph: Math.random()*6.28, c: col, s: Math.random() < .12 ? 2.2 : 1.4});
  }
}
const ease = x => x < 0 ? 0 : x > 1 ? 1 : 1 - Math.pow(1 - x, 3);

function frame(now){
  if (!running) return;
  const t = (now - t0) / 1000;
  ctx.clearRect(0, 0, W, H);
  /* ripples */
  ctx.globalCompositeOperation = 'source-over';
  for (let i = 0; i < 5; i++) {
    const k = ((t*.22 + i/5) % 1), rx = water.rx*(.15 + k*.95);
    ctx.beginPath(); ctx.ellipse(water.x, water.y, rx, rx*.2, 0, 0, 7);
    ctx.strokeStyle = `rgba(34,176,173,${(1-k)*.32})`; ctx.lineWidth = 1.3; ctx.stroke();
  }
  const g = ctx.createRadialGradient(water.x, water.y, 0, water.x, water.y, water.rx*.6);
  g.addColorStop(0, 'rgba(34,176,173,.22)'); g.addColorStop(1, 'rgba(34,176,173,0)');
  ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(water.x, water.y, water.rx*.6, water.rx*.12, 0, 0, 7); ctx.fill();
  /* particles */
  const light = document.documentElement.dataset.theme === 'light';
  ctx.globalCompositeOperation = light ? 'source-over' : 'lighter';
  for (const p of P) {
    const k = ease((t - p.delay) / 2.2);
    const homeX = bot.x + (p.tx + p.jx + Math.sin(t*1.3 + p.ph)*.0025)*bot.s;
    const homeY = bot.y + (p.ty + p.jy + Math.cos(t*1.1 + p.ph)*.0025)*bot.s;
    const startX = water.x + p.sx*water.rx*.5, startY = water.y + p.sy*water.rx*.5;
    const swirl = Math.sin(k*Math.PI)*28*Math.sin(p.ph);
    let x = startX + (homeX - startX)*k + swirl, y = startY + (homeY - startY)*k;
    const dx = x - mouse.x, dy = y - mouse.y, d2 = dx*dx + dy*dy;
    if (d2 < 9000) { const f = (1 - d2/9000)*14/(Math.sqrt(d2)+1); p.vx += dx*f; p.vy += dy*f; }
    p.vx *= .88; p.vy *= .88; p.x += p.vx; p.y += p.vy; p.x *= .94; p.y *= .94;
    x += p.x; y += p.y;
    ctx.globalAlpha = k > 0 ? .25 + .75*k : .18;
    ctx.fillStyle = light ? (p.dk || p.c) : p.c; ctx.fillRect(x, y, p.s, p.s);
  }
  ctx.globalAlpha = 1;
  requestAnimationFrame(frame);
}
function still(){ t0 = performance.now() - 6000; running = true; frame(performance.now()); running = false; }

layout(); seed();
addEventListener('resize', () => { layout(); if (reduced) still(); }, {passive: true});
cv.parentElement.addEventListener('pointermove', e => { const r = cv.getBoundingClientRect(); mouse.x = e.clientX - r.left; mouse.y = e.clientY - r.top; }, {passive: true});
cv.parentElement.addEventListener('pointerleave', () => { mouse.x = mouse.y = -1e4; });
if (reduced) { still(); return; }
t0 = performance.now();
new IntersectionObserver(([en]) => { const was = running; running = en.isIntersecting && !document.hidden; if (running && !was) requestAnimationFrame(frame); }).observe(cv);
document.addEventListener('visibilitychange', () => { const was = running; running = !document.hidden; if (running && !was) requestAnimationFrame(frame); });
requestAnimationFrame(frame);
})();
/* old one-page anchors (#ideas, #events…) now live on their own pages */
(() => {
  const map = {'#ideas': '/projects', '#projects': '/projects', '#about': '/about', '#departments': '/stations', '#events': '/calendar', '#heroes': '/heroes', '#library': '/library', '#top': null};
  if (map[location.hash]) location.replace(map[location.hash]);
})();
