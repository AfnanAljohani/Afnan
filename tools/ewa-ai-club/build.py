"""Builds the EWA AI Club public pages into ../../ai-club.

Run:  python3 tools/ewa-ai-club/build.py
Every page shares one head, the glass nav and the footer, so edit them here, not in the HTML.
This folder sits outside ai-club, so Vercel never publishes it.
"""
import html, json, pathlib

HERE = pathlib.Path(__file__).resolve().parent
SITE = HERE.parent.parent / 'ai-club'
e = lambda s: html.escape(s, quote=True)

ROBOT = ('<svg class="robot" viewBox="0 0 120 120" aria-hidden="true"><g class="r-sig"><circle cx="60" cy="13" r="9"/><circle cx="60" cy="13" r="14"/></g>'
         '<path class="r-line" d="M60 30V17"/><circle class="r-ant" cx="60" cy="13" r="4.5"/>'
         '<path class="r-line r-head" d="M36 30H84L94 40V76L84 88H36L26 76V40Z"/><path class="r-line" d="M26 58H18M94 58H102"/>'
         '<circle class="r-ear" cx="14.5" cy="58" r="4"/><circle class="r-ear" cx="105.5" cy="58" r="4"/>'
         '<path class="r-line r-circ" d="M48 56L60 46L72 56L68 72H52Z"/>'
         '<g class="r-nodes"><circle cx="36" cy="30" r="3"/><circle cx="84" cy="30" r="3"/><circle cx="94" cy="40" r="3"/><circle cx="94" cy="76" r="3"/>'
         '<circle cx="84" cy="88" r="3"/><circle cx="36" cy="88" r="3"/><circle cx="26" cy="76" r="3"/><circle cx="26" cy="40" r="3"/>'
         '<circle cx="60" cy="46" r="2.6"/><circle cx="52" cy="72" r="2.6"/><circle cx="68" cy="72" r="2.6"/></g>'
         '<g class="r-eyes"><circle class="r-ring" cx="48" cy="56" r="7"/><circle class="r-ring" cx="72" cy="56" r="7"/>'
         '<circle class="r-pupil" cx="48" cy="56" r="3.6"/><circle class="r-pupil" cx="72" cy="56" r="3.6"/></g></svg>')
FAV = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 120 120'%3E%3Crect width='120' height='120' rx='28' fill='%2307111d'/%3E"
       "%3Cg fill='none' stroke='%23e8eef5' stroke-width='6' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M60 32V20'/%3E%3Cpath d='M38 32H82L92 42V74L82 86H38L28 74V42Z'/%3E%3C/g%3E"
       "%3Ccircle cx='60' cy='15' r='7' fill='%23f26b3a'/%3E%3Ccircle cx='48' cy='58' r='8' fill='none' stroke='%2322b0ad' stroke-width='5'/%3E%3Ccircle cx='72' cy='58' r='8' fill='none' stroke='%2322b0ad' stroke-width='5'/%3E%3C/svg%3E")
CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self'; "
       "connect-src 'self'; media-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'")
ICON = lambda d, w=2: f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
ARROW = ICON('<path d="M19 12H5M11 18l-6-6 6-6"/>')

NAV_LINKS = [('/', 'الرئيسية'), ('/about', 'عن النادي'), ('/stations', 'الأقسام'), ('/events', 'الفعاليات'), ('/calendar', 'التقويم'), ('/projects', 'المشاريع')]
MORE = [('/ask', 'اسأل النادي'), ('/library', 'المكتبة'), ('/heroes', 'أبطال النادي'), ('/#voices', 'آراء الأعضاء')]
DEPTS = [  # slug, number, English, Arabic, color
  ('ai-lab', '01', 'AI Lab', 'التدريب والتطوير', '#f26b3a'),
  ('ai-forge-visions', '02', 'Projects & Visions', 'المشاريع والرؤى', '#e7b85c'),
  ('creative-studio', '03', 'Creative Studio', 'التصميم والفعاليات', '#e2559b'),
  ('ai-speaker', '04', 'AI Speaker', 'الخطابة والإلقاء', '#5aa0f0'),
  ('ai-connect', '05', 'AI Connect', 'العلاقات العامة', '#3fbf7f'),
]

def nav():
    links = ''.join(f'<li><a href="{h}">{t}</a></li>' for h, t in NAV_LINKS)
    more = ''.join(f'<a href="{h}">{t}</a>' for h, t in MORE)
    mlinks = ''.join(f'<a href="{h}">{t}</a>' for h, t in NAV_LINKS + MORE)
    return f'''<header class="nav">
  <div class="nav-in">
    <a href="/" class="brand" aria-label="نادي الذكاء الاصطناعي، الرئيسية">{ROBOT}<span><b>نادي الذكاء الاصطناعي</b><small>AI CLUB · 2026-27</small></span></a>
    <ul class="links">{links}<li class="more"><button type="button" aria-expanded="false">المزيد ▾</button><div class="more-menu">{more}</div></li></ul>
    <div class="acts">
      <button class="icon-btn" type="button" id="themeBtn" aria-label="تبديل الوضع الفاتح والداكن">{ICON('<path id="themeIco" d=""/>').replace('<path id="themeIco" d=""/>', '<g id="themeIco"></g>')}</button>
      <a class="btn btn-white btn-sm" href="/portal">دخول قادة النادي</a>
      <a class="btn btn-teal btn-sm" href="/join">انضم</a>
      <button class="icon-btn menu-btn" type="button" aria-label="القائمة">{ICON('<path d="M4 7h16M4 12h16M4 17h16"/>')}</button>
    </div>
  </div>
</header>
<nav class="mnav" aria-label="القائمة"><button class="icon-btn x" type="button" aria-label="إغلاق القائمة">{ICON('<path d="M6 6l12 12M18 6 6 18"/>')}</button>{mlinks}<a href="/portal">دخول قادة النادي</a></nav>'''

def footer(quote=True):
    q = ('<section class="quote"><div class="wrap"><blockquote class="reveal">«لنكن الدفعة التي لا تتعلم الذكاء الاصطناعي فقط… بل تبني مجتمعًا يصنع أثره»</blockquote></div></section>'
         if quote else '')
    depts = ''.join(f'<li><a href="/stations/{s}" class="ltr">{en}</a></li>' for s, n, en, ar, c in DEPTS)
    return f'''{q}
<footer class="foot">
  <div class="wrap">
    <div class="foot-grid">
      <div><a href="/" class="brand">{ROBOT}<span><b>نادي الذكاء الاصطناعي</b><small>AI CLUB</small></span></a>
        <p style="color:var(--mute);font-size:15px;margin-top:12px;max-width:320px">نادٍ تطبيقي في أكاديمية الطاقة والمياه، يديره المتدربون تحت مظلة قسم الابتكار والإبداع.</p></div>
      <div><h4>الأقسام</h4><ul>{depts}</ul></div>
      <div><h4>النادي</h4><ul><li><a href="/about">عن النادي</a></li><li><a href="/events">الفعاليات</a></li><li><a href="/calendar">التقويم</a></li><li><a href="/projects">مشاريع Visions</a></li><li><a href="/library">المكتبة</a></li></ul></div>
      <div><h4>تواصل</h4><ul><li><a href="/ask">اسأل الروبوت</a></li><li><a href="/join">انضم للنادي</a></li><li><a href="/portal">دخول قادة النادي</a></li></ul></div>
    </div>
    <div class="foot-line">
      <span class="sig">لا نتعلم الذكاء الاصطناعي، نصنع أثره · <b>EWA AI CLUB 2026-27</b></span>
      <span>بإشراف د. مو مدواني · تحت مظلة قسم الابتكار والإبداع</span>
      <span class="ltr">Design &amp; development: <b>Afnan Aljohani</b></span>
    </div>
  </div>
</footer>'''

def page(path, title, desc, body, *, css=(), js=(), modules=(), body_attrs='', with_nav=True, with_footer=True, quote=True, noindex=False):
    url = 'https://ewa-ai.vercel.app' + ('' if path == '/' else path)
    links = ''.join(f'<link rel="stylesheet" href="/assets/{c}">' for c in ('club.css', 'pages.css') + tuple(css))
    scripts = ''.join(f'<script defer src="/assets/{j}"></script>' for j in ('club.js',) + tuple(js))
    scripts += ''.join(f'<script type="module" src="/assets/{m}"></script>' for m in modules)
    theme_init = ("<script>(function(){var d=document.documentElement;d.classList.add('js');"
                  "if(!matchMedia('(prefers-reduced-motion: reduce)').matches)d.classList.add('entering');"
                  "try{var t=localStorage.getItem('aiclub-theme');if(t==='light')d.dataset.theme='light'}catch(e){}})()</script>")
    return f'''<!DOCTYPE html>
<html lang="ar" dir="rtl" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#07111d">{"<meta name=\"robots\" content=\"noindex, nofollow\">" if noindex else ""}
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta property="og:type" content="website"><meta property="og:locale" content="ar_SA">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="https://ewa-ai.vercel.app/img/og-card.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{url}">
<link rel="icon" href="{FAV}">
<link rel="preload" href="/fonts/tajawal-800-arabic.woff2" as="font" type="font/woff2" crossorigin>
{theme_init}
{links}
{scripts}
</head>
<body{(' ' + body_attrs) if body_attrs else ''}>
<a class="skip" href="#main">تخطَّ إلى المحتوى</a>
{nav() if with_nav else ''}
<main id="main">
{body}
</main>
{footer(quote) if with_footer else ''}
</body>
</html>
'''

def write(rel, text):
    p = SITE / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding='utf-8')
    print('wrote', rel)

# ---------------------------------------------------------------- home
vb, qd = (HERE / 'qr-join.txt').read_text().split('\n', 1)
_vf, _qf = (HERE / 'qr-form.txt').read_text().split('\n', 1)
QR_FORM = f'<svg class="qr-code" viewBox="{_vf}" role="img" aria-label="رمز QR لنموذج الانضمام"><path d="{_qf.strip()}" fill="currentColor"/></svg>'
QR = f'<svg class="qr-code" viewBox="{vb}" role="img" aria-label="رمز QR لصفحة الانضمام"><path d="{qd.strip()}" fill="currentColor"/></svg>'

GATES = [
  ('/about', 'عن النادي', 'الفكرة والأهداف والقيم، وكيف يشتغل النادي.', '#22b0ad', 'about'),
  ('/stations', 'الأقسام', 'خمس محطات، كل وحدة لها فريقها ولونها.', '#e7b85c', 'stations'),
  ('/events', 'الفعاليات', 'الدورات والورش واللقاءات، بتفاصيلها ومواعيدها.', '#5aa0f0', 'calendar'),
  ('/projects', 'مشاريع Visions', 'مشاريع حقيقية شغّالة من قسم Visions.', '#e2559b', 'projects'),
  ('/ask', 'اسأل النادي', 'روبوت النادي يجاوبك على طول.', '#3fbf7f', 'ask'),
  ('/library', 'المكتبة', 'منصات تعلّم وبرومبتات جاهزة لكل قسم.', '#f26b3a', 'library'),
]
GLYPH = {
  'about': '<circle cx="40" cy="40" r="22"/><path d="M40 30v2M40 38v14"/>',
  'stations': '<path d="M8 40h64"/><circle cx="14" cy="40" r="6"/><circle cx="29" cy="40" r="6"/><circle cx="44" cy="40" r="6"/><circle cx="59" cy="40" r="6"/><circle cx="72" cy="40" r="4"/>',
  'calendar': '<rect x="16" y="20" width="48" height="44" rx="8"/><path d="M16 34h48M30 14v12M50 14v12"/><circle cx="32" cy="46" r="3"/><circle cx="48" cy="52" r="3"/>',
  'projects': '<path d="M40 14a18 18 0 0 0-10 33v7h20v-7a18 18 0 0 0-10-33z"/><path d="M32 62h16M35 68h10"/>',
  'ask': '<path d="M14 22h52v30H36l-12 10V52H14z"/><circle cx="30" cy="37" r="3"/><circle cx="40" cy="37" r="3"/><circle cx="50" cy="37" r="3"/>',
  'library': '<path d="M18 16h14v48H18zM34 16h14v48H34zM52 18l12 3-10 44-12-3z"/>',
}
gates = ''.join(
  f'<a class="gate panel reveal" href="{h}" style="--k:{c}"><span class="path ltr">{h}</span>'
  f'<svg class="glyph" viewBox="0 0 80 80" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{GLYPH[g]}</svg>'
  f'<h3>{t}</h3><p>{d}</p><span class="go">افتح الصفحة ←</span></a>' for h, t, d, c, g in GATES)
rail = ''.join(f'<a href="/stations/{s}" style="--k:{c}" title="{e(en)} · {e(ar)}"><i>{n}</i><span class="ltr">{e(en)}</span></a>' for s, n, en, ar, c in DEPTS)

# ---------------------------------------------------------------- members' voices (attendee feedback, no names)
_EV0 = json.loads((SITE / 'data' / 'events.json').read_text(encoding='utf-8'))
IC_CHAT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/><path d="M8.5 12h.01M12 12h.01M15.5 12h.01"/></svg>'
_AR_M = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
def fb_bubble(q, src=''):
    return f'<figure class="fbq reveal"><blockquote>{e(q)}</blockquote><figcaption><span class="fb-who">مشارك/ة في الورشة</span>{src}</figcaption></figure>'
def voices_html(limit=6):
    items = []
    for ev in sorted(_EV0['events'], key=lambda x: x.get('date') or '9999', reverse=True):
        fb = ev.get('feedback')
        if not fb: continue
        y, m, dd = (int(x) for x in ev['date'].split('-'))
        src = f'<a class="fb-src" href="/events/{e(ev["slug"])}#feedback">{e(ev["title"])} · {dd} {_AR_M[m - 1]}</a>'
        items += [fb_bubble(q, src) for q in fb.get('quotes', [])]
    if not items: return ''
    first = next(ev for ev in sorted(_EV0['events'], key=lambda x: x.get('date') or '', reverse=True) if ev.get('feedback'))
    return f"""<section class="voices" id="voices" aria-labelledby="vTitle"><div class="wrap">
  <div class="sec-head reveal"><span class="kicker">Members' voices</span><h2 id="vTitle">آراء أعضاء النادي</h2><p>وش قالوا الحضور عن فعاليات النادي، بدون أسماء.</p></div>
  <div class="fbg">{''.join(items[:limit])}</div>
  <a class="olink fb-more" href="/events/{e(first['slug'])}#feedback">كل آراء ورشة «{e(first['title'])}» ←</a>
</div></section>"""

home = f'''<section class="hero" aria-labelledby="heroTitle">
  <canvas id="field" aria-hidden="true"></canvas>
  <div class="hero-in wrap">
    <a class="qr panel-glass" href="/join" aria-label="امسح وانضم: صفحة الانضمام">{QR}<span><b>امسح وانضم</b><small class="ltr">ewa-ai.vercel.app/join</small></span></a>
    <div class="hero-copy">
      <span class="pill"><i></i>// ENERGY &amp; WATER ACADEMY · AI CLUB</span>
      <h1 id="heroTitle">لا نتعلّم الذكاء الاصطناعي،<br><span class="grad-text">نصنع أثره</span></h1>
      <p class="slash">نتعلّم / نطبّق / نبتكر / نصنع الأثر</p>
    </div>
    <div class="hero-side">
      <p>نادٍ تطبيقي ينقل التعلّم من القاعة إلى المشروع والأثر. مفتوح لكل متدربي أكاديمية الطاقة والمياه، ويديره المتدربون.</p>
      <div class="cta"><a class="btn btn-teal" href="/join">انضم للنادي</a><a class="btn btn-white" href="/stations">استكشف الأقسام</a></div>
      <a class="next-chip" href="/calendar" id="nextChip"><i></i><span>الفعالية الجاية…</span></a>
    </div>
  </div>
  <nav class="hero-rail" aria-label="أقسام النادي">{rail}</nav>
</section>

<section class="gates-sec" aria-labelledby="gTitle">
  <div class="wrap">
    <div class="sec-head reveal"><span class="kicker">Explore</span><h2 id="gTitle">استكشف النادي</h2></div>
    <div class="gates">{gates}</div>
  </div>
</section>

<section class="code-sec" aria-labelledby="cTitle">
  <div class="wrap code-grid">
    <div class="reveal">
      <span class="kicker">About the club</span>
      <h2 id="cTitle">نادٍ يكتب أثره بالكود</h2>
      <p>نطبّق الذكاء الاصطناعي في كل القطاعات، مو بس الطاقة والمياه. خمس أقسام، فصل كامل من ديسمبر لين مارس، ومعرض ختامي نعرض فيه اللي بنيناه.</p>
      <a class="btn btn-ghost" href="/about">{ARROW}اعرف عن النادي</a>
    </div>
    <figure class="code panel reveal" aria-label="بطاقة كود تعريفية بالنادي">
      <figcaption><span class="ltr">&lt;/&gt; club.py</span><span class="ltr">Python 3</span></figcaption>
<pre class="ltr"><code><i>1</i><k>class</k> <c>AIClub</c>(Community):
<i>2</i>    name       = <s>"AI Club"</s>
<i>3</i>    academy    = <s>"Energy &amp; Water Academy"</s>
<i>4</i>    president  = <s>"Afnan Aljohani"</s>
<i>5</i>    vice       = <s>"Sara Al-Shamrani"</s>
<i>6</i>    supervisor = <s>"Dr. Mo Medwani"</s>
<i>7</i>    innovation = <s>"Eng. Ammar Aljohani"</s>  <m># Innovation Officer</m>
<i>8</i>    stations   = [<s>"AI Lab"</s>, <s>"Projects &amp; Visions"</s>,
<i>9</i>                  <s>"Creative Studio"</s>, <s>"AI Speaker"</s>, <s>"AI Connect"</s>]
<i>10</i>    season     = (<s>"2026-12"</s>, <s>"2027-03"</s>)
<i>11</i>
<i>12</i>    <k>def</k> <f>mission</f>(self):
<i>13</i>        <k>return</k> <s>"Learn. Build. Innovate. Impact."</s></code></pre>
      <div class="code-foot"><span><i></i>status: running</span><span class="ltr">UTF-8 · LF</span></div>
    </figure>
  </div>
</section>
{voices_html()}
<section class="join-end" id="join-form"><div class="wrap">
  <div class="je panel reveal">
    <div class="je-tx"><span class="kicker">Join us</span><h2>انضم لنادي الذكاء الاصطناعي</h2>
      <p>النادي مفتوح لكل المتدربين. سجّل في نموذج الانضمام، واختر القسم أو الفعاليات اللي تهمك، وبنتواصل معك.</p>
      <div class="cta"><a class="btn btn-teal" href="https://forms.gle/QdGRA4kTFqQmSG4C9" target="_blank" rel="noopener">سجّل في نموذج الانضمام ↗</a><a class="btn btn-ghost" href="/join">وش الأقسام اللي أقدر أنضم لها؟</a></div></div>
    <a class="je-qr" href="https://forms.gle/QdGRA4kTFqQmSG4C9" target="_blank" rel="noopener" aria-label="نموذج الانضمام">{QR_FORM}<small>امسح الرمز وسجّل</small></a>
  </div>
</div></section>'''.replace('{QR_FORM}', QR_FORM)
write('index.html', page('/', 'نادي الذكاء الاصطناعي · أكاديمية الطاقة والمياه', 'لا نتعلّم الذكاء الاصطناعي، نصنع أثره. نادٍ تطبيقي لمتدربي أكاديمية الطاقة والمياه.',
                         home, js=('home.js',), body_attrs='data-page="home"'))

# ---------------------------------------------------------------- ask
QUICK = [
  ('وش أقسام النادي؟', 'خمس محطات وفرقها', '#e7b85c', '<path d="M3 12h18"/><circle cx="6" cy="12" r="2.5"/><circle cx="12" cy="12" r="2.5"/><circle cx="18" cy="12" r="2.5"/>'),
  ('متى الفعالية الجاية؟', 'من تقويم النادي', '#5aa0f0', '<rect x="4" y="5" width="16" height="15" rx="3"/><path d="M4 10h16M9 3v4M15 3v4"/>'),
  ('كيف أنضم؟', 'التسجيل مفتوح للكل', '#22b0ad', '<path d="M12 5v14M5 12h14"/>'),
  ('عندي فكرة', 'Visions يرافقك لين النموذج', '#e2559b', '<path d="M12 3a6 6 0 0 0-3.5 10.9V16h7v-2.1A6 6 0 0 0 12 3z"/><path d="M9.5 20h5"/>'),
]
quick = ''.join(f'<button class="qa" type="button" style="--k:{c}" data-q="{e(q)}"><span class="ic">{ICON(p)}</span><span><b>{e(q)}</b><small>{e(s)}</small></span><span class="go">←</span></button>' for q, s, c, p in QUICK)
ask = f'''<section class="ask" aria-labelledby="askTitle">
  <div class="ask-glow" aria-hidden="true"></div>
  <div class="ask-col">
    <div class="orb" aria-hidden="true"><span class="core"></span><span class="glass"></span>{ROBOT}<span class="shine"></span></div>
    <p class="hello">أهلًا فيك في نادي الذكاء الاصطناعي</p>
    <h1 id="askTitle">وش ودّك تعرف عن النادي؟</h1>
    <p class="sub">اسأل عن الأقسام والفعاليات وكيف تنضم. الروبوت يجاوبك من محتوى الموقع.</p>
    <div class="chat" id="chat" aria-live="polite"></div>
    <form class="composer" id="composer">
      <label class="sr" for="q">سؤالك</label>
      <textarea id="q" rows="2" maxlength="300" placeholder="اسأل أي شي عن النادي…"></textarea>
      <div class="bar">
        <span class="tag"><i></i>يرد من محتوى الموقع</span><span class="beta">BETA</span>
        <button class="send" type="submit" aria-label="إرسال"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 2 11 13M22 2l-7 20-4-9-9-4 20-7z"/></svg></button>
      </div>
    </form>
    <div class="qas">{quick}</div>
  </div>
</section>'''
write('ask.html', page('/ask', 'اسأل النادي | نادي الذكاء الاصطناعي', 'روبوت النادي يجاوبك عن الأقسام والفعاليات وكيف تنضم.',
                       ask, js=('ask.js',), body_attrs='data-page="ask" data-no-bot', quote=False))

# ---------------------------------------------------------------- join (the one light page)
CHIPS = [(en, ar, c) for s, n, en, ar, c in DEPTS] + [('Events', 'حضور الفعاليات', '#22b0ad'), ('Volunteer', 'التطوع في الفعاليات', '#8a9bb0')]
chips = ''.join(f'<button class="jchip" type="button" aria-pressed="false" style="--k:{c}"><i></i><span class="ltr">{e(en)}</span> · {e(ar)}</button>' for en, ar, c in CHIPS)
join = f'''<section class="join">
  <div class="wrap join-grid">
    <div class="join-copy">
      <span class="kicker">Join the club</span>
      <h1>يسعدنا<br>تنضم لنا!</h1>
      <p class="lead">النادي مفتوح لكل متدربي أكاديمية الطاقة والمياه. اختر وش يهمّك، وكمّل التسجيل في النموذج.</p>
      <h2>وش يهمّك؟</h2>
      <p class="hint">اختر كل اللي يناسبك</p>
      <div class="jchips">{chips}</div>
      <p class="picked" id="picked" aria-live="polite">اختر قسم أو أكثر، وبتحدده بعدين في النموذج.</p>
      <div class="cta"><a class="btn btn-dark" data-join href="/">كمّل التسجيل</a><a class="btn btn-line" href="/ask">عندك سؤال؟ اسأل الروبوت</a></div>
    </div>
    <div class="join-art" aria-hidden="true">
      <div class="still">{ROBOT}</div>
      <canvas id="bot3d"></canvas>
    </div>
  </div>
</section>'''
write('join.html', page('/join', 'انضم للنادي | نادي الذكاء الاصطناعي', 'سجّل في نادي الذكاء الاصطناعي واختر القسم اللي يناسبك.',
                        join, js=('join.js',), modules=('join3d.js',), body_attrs='data-page="join" data-theme="light"', with_footer=True, quote=False))

# ================================================================ inner pages
def head(kicker, title, lead, art=''):
    return (f'<section class="page-head{" with-art" if art else ""}"><div class="wrap ph-grid"><div class="reveal">'
            f'<div class="trace" aria-hidden="true"><i></i><span></span></div><span class="kicker">{kicker}</span>'
            f'<h1>{title}</h1><p>{lead}</p></div>{art}</div></section>')

def circuit_word(word='AI CLUB'):
    """The words drawn as circuit traces with node dots (never used for EWA)."""
    G = {
      'A': ([[(0,60),(20,0),(40,60)], [(8,36),(32,36)]], [(0,60),(40,60),(8,36),(32,36)], (20,0)),
      'I': ([[(20,0),(20,60)], [(6,0),(34,0)], [(6,60),(34,60)]], [(6,0),(34,0),(6,60),(34,60)], None),
      'C': ([[(40,0),(12,0),(0,12),(0,48),(12,60),(40,60)]], [(40,0),(40,60),(0,12),(0,48)], None),
      'L': ([[(0,0),(0,60),(36,60)]], [(0,0),(36,60)], None),
      'U': ([[(0,0),(0,48),(12,60),(28,60),(40,48),(40,0)]], [(0,0),(40,0)], None),
      'B': ([[(0,60),(0,0),(28,0),(38,10),(38,20),(28,30),(0,30)], [(28,30),(40,40),(40,50),(30,60),(0,60)]], [(0,0),(0,60),(0,30)], None),
    }
    x, parts = 0, []
    for ch in word:
        if ch == ' ': x += 34; continue
        lines, nodes, sig = G[ch]
        for ln in lines:
            parts.append('<path class="cw-l" d="M' + ' L'.join(f'{px+x} {py}' for px, py in ln) + '"/>')
        for px, py in nodes:
            parts.append(f'<circle class="cw-n" cx="{px+x}" cy="{py}" r="4.2"/>')
        if sig:
            sx, sy = sig[0]+x, sig[1]
            parts.append(f'<circle class="cw-s" cx="{sx}" cy="{sy}" r="11"/><circle class="cw-o" cx="{sx}" cy="{sy}" r="5.5"/>')
        x += 60
    w = x - 20
    return f'<svg class="cword" viewBox="-12 -16 {w+24} 92" role="img" aria-label="{word}">{"".join(parts)}</svg>'

# ---------------------------------------------------------------- about
GOALS = [('تمكين المتدربين', 'رفع المهارات في تعلّم الآلة والبيانات والذكاء التوليدي.'),
         ('تطوير المهارات المهنية', 'بناء ملف GitHub وملف LinkedIn، والعرض أمام لجان التحكيم.'),
         ('تحويل الأفكار إلى عمل', 'نماذج أولية حقيقية بفرق صغيرة متعددة المهارات.'),
         ('ربط المتدربين بالقطاع', 'لقاءات خبراء وشراكات وتعاون مع القطاع.')]
VALUES = [('المسؤولية', 'Ownership', 'نتحمّل المسؤولية ونحوّل الالتزامات إلى أفعال.'), ('الاحترام', 'Respect', 'نسمع كل وجهات النظر ونعامل الجميع بإنصاف.'),
          ('التعاون', 'Collaboration', 'نشتغل مع بعض، نشارك المعرفة، وندعم بعضنا.'), ('النزاهة', 'Integrity', 'نتواصل بصدق ونتصرّف بشفافية.'),
          ('عقلية النمو', 'Growth Mindset', 'فضول دائم، نرحّب بالملاحظات ونتعلّم من الأخطاء.'), ('التميّز', 'Excellence', 'نسعى للجودة والاتساق والتحسين المستمر.')]
JOURNEY = [('الفكرة والمشروع', 'Visions · Projects', 'تولد الفكرة وتتقيّم، ونبنيها نموذج أولي', '#e7b85c'), ('المهارة', 'AI Lab', 'نتعلّم الأدوات اللي نحتاجها', '#f26b3a'),
           ('العرض', 'AI Speaker', 'نعرض الفكرة بثقة', '#5aa0f0'),
           ('الإطلاق', 'Creative Studio', 'فعالية وتصميم يليق بها', '#e2559b'), ('الوصول', 'AI Connect', 'نوصلها للأكاديمية والقطاع', '#3fbf7f')]
goals = ''.join(f'<div class="panel goal reveal" style="--k:{c}"><span class="num">{i+1:02d}</span><h3>{t}</h3><p>{d}</p></div>'
                for i, ((t, d), c) in enumerate(zip(GOALS, ['#22b0ad', '#f26b3a', '#e7b85c', '#3fbf7f'])))
values = ''.join(f'<div class="value reveal"><h3>{a} <span class="ltr">{en}</span></h3><p>{d}</p></div>' for a, en, d in VALUES)
journey = ''.join(f'<li style="--k:{c}"><span class="jn">{i+1:02d}</span><b>{st}</b><span class="ltr jt">{en}</span><small>{d}</small></li>' for i, (st, en, d, c) in enumerate(JOURNEY))
about = head('About the club', 'عن النادي', 'نطبّق الذكاء الاصطناعي في كل القطاعات، مو بس الطاقة والمياه، ونفتح الباب لكل متدربي الأكاديمية.',
             f'<div class="ph-art reveal">{circuit_word()}</div>') + f'''
<section class="block"><div class="wrap">
  <div class="about-top">
    <div class="panel pad reveal"><span class="kicker">The idea</span><h2>الفكرة من النادي</h2>
      <p>نادٍ تطبيقي ينقل التعلّم <b>من القاعة إلى المشروع والأثر</b>. مفتوح لكل متدربي الأكاديمية، مو بس متدربي برنامج الذكاء الاصطناعي، ويديره المتدربون تحت مظلة قسم الابتكار والإبداع.</p>
      <p class="slash-ar">نتعلّم <i>/</i> نطبّق <i>/</i> نبتكر <i>/</i> نصنع الأثر</p></div>
    <div class="panel pad logo-story reveal">{ROBOT}<div><span class="kicker">The robot</span><h2>فكرة الشعار</h2>
      <p>روبوت يرسل <b>«إشارة»</b> من هوائيه: النادي يرسل المعرفة عبر فعالياته، وتوصل لكل متدرب في الأكاديمية.</p>
      <p class="credit">تصميم الشعار: أفنان الجهني · الفكرة: سارة الشمراني وأفنان الجهني</p></div></div>
  </div>
  <div class="sec-head reveal" style="margin-top:70px"><span class="kicker">Goals</span><h2>أهداف النادي</h2></div>
  <div class="grid g4">{goals}</div>
  <div class="sec-head reveal" style="margin-top:70px"><span class="kicker">Values</span><h2>قيمنا</h2></div>
  <div class="values">{values}</div>
  <p class="credit reveal">الأهداف والقيم من إعداد مستشار النادي فهد اليامي.</p>
  <div class="sec-head reveal" style="margin-top:70px"><span class="kicker">The journey</span><h2>رحلة الفكرة داخل النادي</h2><p>كل قسم يسلّم اللي بعده، على خط واحد.</p></div>
  <ol class="journey reveal">{journey}</ol>
  <div class="grid g2" style="margin-top:56px">
    <div class="panel pad reveal"><span class="kicker">Sharing knowledge</span><h2>زكاة العلم</h2><p class="muted">العلم يزكو بالمشاركة، وهذا اللي نقدّمه:</p>
      <ul class="zakat"><li><b class="ltr">AI Byte</b><span>كل عضو يشرح لزملائه مفهومًا تعلّمه.</span></li><li><b>ورش مفتوحة</b><span>لكل متدربي الأكاديمية، مو بس لأعضاء النادي.</span></li>
      <li><b>مكتبة موارد</b><span>دورات ومصادر مجانية مرتبة حسب المستوى.</span></li><li><b>مرافقة</b><span>نرافق صاحب كل فكرة لين يصير عنده نموذج.</span></li>
      <li><b>تسليم الراية</b><span>نسلّم الخبرة للدفعة الجاية عشان النادي يستمر.</span></li></ul></div>
    <div class="panel pad reveal"><span class="kicker">Targets</span><h2>الأثر المتوقع</h2><p class="muted">مستهدفات بنهاية مارس 2027، وليست أرقامًا متحققة.</p>
      <div class="impact"><div><b>+50</b><span>عضو نشط</span></div><div><b>6</b><span>ورش تطبيقية</span></div><div><b>3</b><span>نماذج أولية</span></div>
      <div><b>3</b><span>لقاءات خبراء</span></div><div><b>2+1</b><span>تحديان وهاكاثون</span></div><div><b>+80%</b><span>رضا المشاركين</span></div></div></div>
  </div>
  <div class="sec-head reveal" style="margin-top:70px"><span class="kicker">Value</span><h2>القيمة المضافة</h2></div>
  <div class="grid g3"><div class="panel pad reveal"><h3>للمتدرب</h3><p>مهارات تطبيقية، ومشاريع حقيقية في ملفه، وثقة في العرض.</p></div>
    <div class="panel pad reveal"><h3>للأكاديمية</h3><p>ثقافة ابتكار، وفعاليات تمثّلها، ومشاريع تُعرض باسمها.</p></div>
    <div class="panel pad reveal"><h3>للقطاع</h3><p>مواهب جاهزة، ومشاريع تخدم الطاقة والمياه.</p></div></div>
</div></section>'''
write('about.html', page('/about', 'عن النادي | نادي الذكاء الاصطناعي', 'الفكرة والأهداف والقيم ورحلة الفكرة داخل نادي الذكاء الاصطناعي.', about, body_attrs='data-page="about"'))

# ---------------------------------------------------------------- projects (from data/projects.json)
import json
PREVIEW = {
 'screen': '''<svg class="pv" viewBox="0 0 480 300" aria-hidden="true">
  <rect x="6" y="6" width="468" height="288" rx="18" class="pv-frame"/>
  <circle cx="30" cy="28" r="4" class="pv-live"/><text x="42" y="32" class="pv-mono pv-dim" font-size="10">LIVE</text>
  <text x="452" y="33" text-anchor="end" class="pv-mono pv-ink" font-size="15">09:25</text>
  <rect x="236" y="48" width="222" height="182" rx="14" class="pv-card pv-hl"/>
  <circle cx="298" cy="139" r="44" class="pv-track"/><circle cx="298" cy="139" r="44" class="pv-arc" pathLength="100" stroke-dasharray="62 100" transform="rotate(-90 298 139)"/>
  <text x="298" y="145" text-anchor="middle" class="pv-mono pv-ink" font-size="19">24:56</text>
  <text x="446" y="112" text-anchor="end" class="pv-ink" font-size="19" font-weight="800">المحاضرة</text>
  <text x="446" y="138" text-anchor="end" class="pv-ink" font-size="19" font-weight="800">الثانية</text>
  <text x="446" y="160" text-anchor="end" class="pv-mono pv-dim" font-size="10">09:00 – 09:50</text>
  <rect x="356" y="178" width="90" height="20" rx="10" class="pv-pill"/><text x="401" y="192" text-anchor="middle" class="pv-ink" font-size="10">بعدها: البريك</text>
  <rect x="22" y="48" width="202" height="54" rx="12" class="pv-card"/>
  <text x="212" y="72" text-anchor="end" class="pv-ink" font-size="13" font-weight="800">البريك الثاني</text><text x="212" y="90" text-anchor="end" class="pv-mono pv-or" font-size="10">09:50</text>
  <rect x="34" y="64" width="22" height="22" rx="6" class="pv-or-bg"/>
  <rect x="22" y="112" width="202" height="54" rx="12" class="pv-card"/>
  <rect x="104" y="128" width="108" height="8" rx="4" class="pv-ln"/><rect x="134" y="144" width="78" height="6" rx="3" class="pv-ln2"/>
  <rect x="22" y="176" width="202" height="54" rx="12" class="pv-card"/>
  <rect x="92" y="192" width="120" height="8" rx="4" class="pv-ln"/><rect x="142" y="208" width="70" height="6" rx="3" class="pv-ln2"/>
  <g class="pv-tl"><rect x="22" y="246" width="50" height="22" rx="6"/><rect x="77" y="246" width="50" height="22" rx="6"/><rect x="132" y="246" width="30" height="22" rx="6" class="pv-or-bg"/>
  <rect x="167" y="246" width="50" height="22" rx="6" class="pv-now"/><rect x="222" y="246" width="50" height="22" rx="6"/><rect x="277" y="246" width="30" height="22" rx="6"/>
  <rect x="312" y="246" width="50" height="22" rx="6"/><rect x="367" y="246" width="91" height="22" rx="6"/></g>
  <path d="M196 240v34" class="pv-mark"/></svg>''',
 'attendance': '''<svg class="pv" viewBox="0 0 480 300" aria-hidden="true">
  <rect x="6" y="6" width="468" height="288" rx="18" class="pv-frame"/>
  <circle cx="150" cy="148" r="112" class="pv-geo1"/><circle cx="150" cy="148" r="74" class="pv-geo2"/>
  <circle cx="150" cy="148" r="36" class="pv-geo3"/>
  <path d="M150 120c-13 0-23 10-23 23 0 17 23 37 23 37s23-20 23-37c0-13-10-23-23-23z" class="pv-pin"/><circle cx="150" cy="143" r="8" class="pv-pin-dot"/>
  <g class="pv-dots"><circle cx="92" cy="114" r="5"/><circle cx="204" cy="100" r="5"/><circle cx="210" cy="186" r="5"/><circle cx="96" cy="192" r="5"/><circle cx="128" cy="218" r="5"/><circle cx="186" cy="222" r="5"/></g>
  <text x="150" y="282" text-anchor="middle" class="pv-dim" font-size="11">داخل موقع التدريب فقط</text>
  <rect x="300" y="22" width="156" height="256" rx="24" class="pv-phone"/>
  <rect x="352" y="32" width="52" height="6" rx="3" class="pv-ln2"/>
  <text x="442" y="66" text-anchor="end" class="pv-ink" font-size="14" font-weight="800">سجّل حضورك الآن</text>
  <text x="442" y="82" text-anchor="end" class="pv-mono pv-dim" font-size="9">RIYADH LIVE · 08:11</text>
  <rect x="314" y="94" width="128" height="30" rx="15" class="pv-btn"/><text x="378" y="113" text-anchor="middle" class="pv-btn-t" font-size="11" font-weight="800">سجّل حضورك</text>
  <g font-size="10"><rect x="314" y="136" width="128" height="26" rx="8" class="pv-card"/><circle cx="328" cy="149" r="6" class="pv-ok"/><text x="430" y="153" text-anchor="end" class="pv-ink">المحاضرة الأولى</text>
  <rect x="314" y="168" width="128" height="26" rx="8" class="pv-card"/><circle cx="328" cy="181" r="6" class="pv-ok"/><text x="430" y="185" text-anchor="end" class="pv-ink">المحاضرة الثانية</text>
  <rect x="314" y="200" width="128" height="26" rx="8" class="pv-card pv-hl"/><circle cx="328" cy="213" r="6" class="pv-now-c"/><text x="430" y="217" text-anchor="end" class="pv-ink">المحاضرة الثالثة</text>
  <rect x="314" y="232" width="128" height="26" rx="8" class="pv-card"/><circle cx="328" cy="245" r="6" class="pv-wait"/><text x="430" y="249" text-anchor="end" class="pv-dim">المحاضرة الرابعة</text></g>
  <path d="M325 149l2 2 4-4M325 181l2 2 4-4" class="pv-tick"/></svg>''',
 'evacuation': '''<svg class="pv" viewBox="0 0 480 300" aria-hidden="true">
  <rect x="6" y="6" width="468" height="288" rx="18" class="pv-frame"/>
  <rect x="22" y="20" width="436" height="34" rx="10" class="pv-card"/>
  <path d="M440 27l10 4v7c0 6-4 10-10 12-6-2-10-6-10-12v-7z" class="pv-pin"/><path d="M436 38l3 3 5-6" class="pv-tick"/>
  <text x="424" y="42" text-anchor="end" class="pv-ink" font-size="14" font-weight="800">مأمن</text>
  <text x="384" y="42" text-anchor="end" class="pv-mono pv-dim" font-size="9">MA'MAN</text>
  <rect x="30" y="28" width="52" height="18" rx="9" class="pv-demo"/><text x="56" y="41" text-anchor="middle" class="pv-mono pv-demo-t" font-size="9">DEMO</text>
  <rect x="22" y="66" width="190" height="212" rx="14" class="pv-card pv-hl"/>
  <circle cx="117" cy="156" r="56" class="pv-track"/><circle cx="117" cy="156" r="56" class="pv-arc" pathLength="100" stroke-dasharray="82 100" transform="rotate(-90 117 156)"/>
  <text x="117" y="160" text-anchor="middle" class="pv-mono pv-ink" font-size="24">369</text>
  <text x="117" y="180" text-anchor="middle" class="pv-mono pv-dim" font-size="10">/ 447</text>
  <text x="117" y="250" text-anchor="middle" class="pv-ink" font-size="13" font-weight="800">الحصر المباشر</text>
  <circle cx="66" cy="250" r="4" class="pv-live"/>
  <g><rect x="224" y="66" width="113" height="100" rx="12" class="pv-card"/><text x="325" y="112" text-anchor="end" class="pv-mono pv-ink" font-size="22">18</text><text x="325" y="138" text-anchor="end" class="pv-dim" font-size="11">مبنى في الخطة</text>
  <rect x="345" y="66" width="113" height="100" rx="12" class="pv-card"/><text x="446" y="112" text-anchor="end" class="pv-mono pv-ink" font-size="22">01:42</text><text x="446" y="138" text-anchor="end" class="pv-dim" font-size="11">متوسط الإخلاء</text>
  <rect x="224" y="178" width="113" height="100" rx="12" class="pv-card"/><text x="325" y="224" text-anchor="end" class="pv-mono pv-ink" font-size="22">2</text><text x="325" y="250" text-anchor="end" class="pv-dim" font-size="11">نقاط تجمّع</text>
  <rect x="345" y="178" width="113" height="100" rx="12" class="pv-card"/><text x="446" y="224" text-anchor="end" class="pv-mono pv-or" font-size="22">100%</text><text x="446" y="250" text-anchor="end" class="pv-dim" font-size="11">اكتمال الحصر</text></g>
  <path d="M236 82v14M236 82h10l-3 4 3 4h-10" class="pv-flag"/></svg>''',
 'vision': '''<svg class="pv" viewBox="0 0 480 300" aria-hidden="true">
  <rect x="6" y="6" width="468" height="288" rx="18" class="pv-frame"/>
  <rect x="22" y="22" width="268" height="256" rx="14" class="pv-scene"/>
  <path d="M22 232h268" class="pv-floor"/>
  <rect x="32" y="32" width="104" height="18" rx="9" class="pv-pill"/><text x="84" y="45" text-anchor="middle" class="pv-mono pv-ink" font-size="9">YOLO11 · BROWSER</text>
  <circle cx="80" cy="122" r="12" class="pv-body"/><path d="M66 120a14 14 0 0 1 28 0z" class="pv-helmet"/>
  <rect x="63" y="136" width="34" height="64" rx="12" class="pv-body"/><rect x="66" y="142" width="28" height="36" rx="6" class="pv-vest"/><path d="M66 160h28" class="pv-stripe"/>
  <rect x="67" y="198" width="10" height="32" rx="4" class="pv-body"/><rect x="83" y="198" width="10" height="32" rx="4" class="pv-body"/>
  <rect x="54" y="100" width="52" height="132" rx="6" class="pv-box pv-box-ok"/><rect x="54" y="86" width="66" height="15" rx="4" class="pv-ok"/><text x="87" y="97" text-anchor="middle" class="pv-mono pv-tag-t" font-size="9">PPE ✓ 0.91</text>
  <circle cx="160" cy="130" r="12" class="pv-body"/><rect x="143" y="144" width="34" height="58" rx="12" class="pv-body"/>
  <rect x="150" y="200" width="9" height="30" rx="4" class="pv-body"/><rect x="162" y="200" width="9" height="30" rx="4" class="pv-body"/>
  <rect x="143" y="113" width="34" height="34" rx="6" class="pv-box pv-box-bad"/><rect x="143" y="98" width="82" height="15" rx="4" class="pv-bad"/><text x="184" y="109" text-anchor="middle" class="pv-tag-w" font-size="9">بدون خوذة · 0.78</text>
  <rect x="206" y="178" width="46" height="32" rx="4" class="pv-lift"/><rect x="212" y="152" width="26" height="26" rx="3" class="pv-cab"/>
  <rect x="252" y="132" width="6" height="80" class="pv-mast"/><path d="M258 208h24" class="pv-fork"/>
  <circle cx="218" cy="216" r="8" class="pv-wheel"/><circle cx="244" cy="216" r="8" class="pv-wheel"/>
  <rect x="200" y="126" width="86" height="100" rx="6" class="pv-box pv-box-k"/><rect x="200" y="111" width="76" height="15" rx="4" class="pv-k"/><text x="238" y="122" text-anchor="middle" class="pv-mono pv-tag-t" font-size="9">Forklift 0.88</text>
  <rect x="302" y="22" width="156" height="256" rx="14" class="pv-card"/>
  <text x="446" y="46" text-anchor="end" class="pv-ink" font-size="12" font-weight="800">تحليل المخاطر · JHA</text>
  <g font-size="9.5"><rect x="312" y="58" width="136" height="64" rx="8" class="pv-card"/><rect x="444" y="58" width="4" height="64" rx="2" class="pv-bad"/>
  <text x="436" y="78" text-anchor="end" class="pv-ink" font-weight="800" font-size="11">بدون خوذة</text><text x="436" y="95" text-anchor="end" class="pv-dim">الخطر: إصابة بالرأس</text><text x="436" y="111" text-anchor="end" class="pv-or">التحكّم: إلزام الخوذة</text>
  <rect x="312" y="130" width="136" height="64" rx="8" class="pv-card"/><rect x="444" y="130" width="4" height="64" rx="2" class="pv-k"/>
  <text x="436" y="150" text-anchor="end" class="pv-ink" font-weight="800" font-size="11">رافعة شوكية</text><text x="436" y="167" text-anchor="end" class="pv-dim">الخطر: اصطدام</text><text x="436" y="183" text-anchor="end" class="pv-kt">التحكّم: مسار للمشاة</text>
  <rect x="312" y="202" width="136" height="64" rx="8" class="pv-card"/><rect x="444" y="202" width="4" height="64" rx="2" class="pv-ok"/>
  <text x="436" y="222" text-anchor="end" class="pv-ink" font-weight="800" font-size="11">معدات الوقاية</text><text x="436" y="239" text-anchor="end" class="pv-dim">مطابق</text><text x="436" y="255" text-anchor="end" class="pv-okt">بانتظار تأكيد المفتّش</text></g></svg>''',
}
PROJ = json.loads((SITE / 'data' / 'projects.json').read_text(encoding='utf-8'))['projects']
LOCK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>'
TICK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
EXT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>'

def proj_card(i, p):
    pv = PREVIEW.get(p.get('preview'), f'<div class="pv pv-robot">{ROBOT}</div>')
    feats = ''.join(f'<li>{TICK}<span>{e(f)}</span></li>' for f in p['features'])
    flip = ' flip' if i % 2 else ''
    num = f'{i + 1:02d}'
    return (f'<article class="proj reveal{flip}" id="{e(p["id"])}" style="--k:{e(p["color"])}">'
            f'<button type="button" class="proj-pv" data-lock="{e(p["id"])}" aria-label="افتح {e(p["title"])} (برمز)">{pv}</button>'
            f'<div class="proj-tx"><div class="proj-top"><span class="num">{num}</span><span class="stage"><i></i>{e(p["stage"])}</span></div>'
            f'<h2>{e(p["title"])}</h2><span class="proj-en ltr">{e(p["en"])}</span>'
            f'<p class="proj-sum">{e(p["summary"])}</p><ul class="feats">{feats}</ul>'
            f'<div class="proj-foot"><button type="button" class="btn btn-k" data-lock="{e(p["id"])}">{LOCK} افتح المشروع</button>'
            f'<span class="by">تصميم وتطوير: <b>{e(p["by"])}</b></span></div></div></article>')

# ---------------------------------------------------------------- departments: content
SVG_I = {
  'lab':'<path d="M22 10 12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 2 9 2 12 0v-5"/>',
  'proj':'<path d="M9 18h6M10 22h4"/><path d="M12 2a7 7 0 0 0-4 12.7V16h8v-1.3A7 7 0 0 0 12 2z"/>',
  'vis':'<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
  'studio':'<path d="M12 19l7-7 3 3-7 7-3-3z"/><path d="M18 13l-1.5-7.5L2 2l3.5 14.5L13 18l5-5z"/><circle cx="11" cy="11" r="2"/>',
  'speak':'<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0M12 17v5M8 22h8"/>',
  'connect':'<circle cx="12" cy="12" r="3"/><circle cx="4" cy="6" r="2"/><circle cx="20" cy="6" r="2"/><circle cx="4" cy="18" r="2"/><circle cx="20" cy="18" r="2"/><path d="M6 7l4 3M18 7l-4 3M6 17l4-3M18 17l-4-3"/>',
  'voice':'<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
}
ST = {
 'ai-lab': dict(ic='lab', dept='lab', tag='هنا نتعلّم ونطبّق', lead='ورش تطبيقية بدل المحاضرات: نتعلّم الأداة ونطبّقها على مشكلة حقيقية في نفس الجلسة، بمستويات تناسب الجميع.',
   offers=[('ورش تطبيقية','كل ورشة فيها تطبيق عملي على مشكلة حقيقية، مو بس شرح.',None),('AI Byte كل أسبوع','عضو من النادي يشرح لزملائه مفهومًا تعلّمه، بشكل قصير ومباشر.',None),('دورات لكل المستويات','دورات بسيطة ومتقدّمة تناسب الجميع، ومستودع موارد مرتّب ترجع له.',('/library','المكتبة'))],
   subs=[dict(id='team', en=None, k='#f26b3a', ic='lab', lead='دعاء برناوي', ini='د', role='قائدة القسم', does=['ترسم خطة الورش والمختبرات للفصل','تختار مقدّمي AI Byte كل أسبوع','تتابع جودة كل ورشة'],
     team=[('ترتيب مستودع الموارد والدورات','مساعدة'),('تنسيق الفرق ومتابعة تقدّمها','مساعدة'),('تجهيز الأجهزة ومساعدة الحضور في الورش','مساعدة')], collab=[])]),
 'ai-forge-visions': dict(ic='proj', dept='forge visions', tag='هنا الأفكار تصير مشاريع', lead='قسمين يشتغلون مع بعض: Visions يستقبل أفكار المتدربين ويقيّمها، وقسم Projects يحوّلها لمشاريع ونماذج أولية بفرق متعددة المهارات.',
   offers=[('شارك فكرتك','عندك فكرة؟ قسم Visions يستقبلها ويقيّمها ويرافقك لين النموذج الأولي.',('/projects','مشاريع Visions')),('فرق مشاريع','فرق صغيرة متعددة المهارات، كل فريق له مراحل واضحة ومتابعة مستمرة.',None),('من النموذج للمعرض','نجهّز المشاريع للعرض في المعرض الختامي والمسابقات.',None)],
   subs=[dict(id='forge', en='Projects', ar='المشاريع', k='#e7b85c', ic='proj', lead='سلطان بالحارث', ini='س', role='رئيس المشاريع', does=['يكوّن فرق المشاريع الجماعية','يوزّع المراحل ويتابع كل فريق','يجهّز المشاريع للمعرض والمسابقات'],
     team=[('متابعة الفرق والمشاريع','مساعد'),('تنظيم المشاريع','مساعدة')], collab=[('مساعدة الفرق في الحلول التقنية','متعاون · قسم ونادي الابتكار'),('مراجعة تصميم المشاريع ودعم البيانات','متعاون · قسم ونادي الابتكار')]),
         dict(id='visions', en='Visions', ar='الرؤى', k='#22b0ad', ic='vis', lead='أبرار عسيري', ini='أ', role='قائدة قسم الرؤى', does=['تستقبل أفكار المتدربين الفردية وتقيّمها','ترافق صاحب الفكرة لين النموذج الأولي'],
     team=[('استقبال الأفكار ومتابعتها','مساعدة')], collab=[])]),
 'creative-studio': dict(ic='studio', dept='studio', tag='هنا تتولّد الفعاليات', lead='تنظيم فعاليات النادي وتصاميمه ومحتواه المرئي: نصنع فعاليات وهوية بصرية تنشاف وتنحفظ.',
   offers=[('فعاليات مخطّطة','نخطّط فعاليات النادي ونجدولها على مدار الفصل.',('/calendar','التقويم')),('خطة تشغيل لكل فعالية','كل فعالية لها خطة تشغيل واضحة من التجهيز لين الختام.',None),('هوية بصرية','نصمّم هوية النادي ونعتمدها في كل التصاميم والمحتوى.',None)],
   subs=[dict(id='team', en=None, k='#e2559b', ic='studio', lead='سارة الوذيناني', ini='س', role='قائدة القسم', does=['تخطّط الفعاليات وتجدولها','تكتب خطة تشغيل لكل فعالية','تعتمد الهوية البصرية للنادي'],
     team=[('التنظيم والتصميم','مساعدة')], collab=[])]),
 'ai-speaker': dict(ic='speak', dept='speaker', tag='هنا نبني الثقة', lead='يدرّب المتدربين على الإلقاء وعرض أفكارهم التقنية بثقة، قدّام أي جمهور أو لجنة.',
   offers=[('جلسة إلقاء كل أسبوع','تدريب عملي بأدوار موزّعة قبل كل جلسة.',('/files/ai-speakers-club-curriculum.pdf','منهج الجلسات (PDF)')),('نتابع تطوّرك','نسجّل تطوّر كل عضو من أول كلمة لآخر كلمة.',None),('جاهز للعروض الكبيرة','نجهّز المقدّمين للعروض واللجان والمعرض الختامي.',None)],
   subs=[dict(id='team', en=None, k='#5aa0f0', ic='speak', lead='مروان الجهني', ini='م', role='قائد القسم', does=['يدير جلسة إلقاء كل أسبوع','يوزّع الأدوار قبل كل جلسة','يجهّز المقدّمين للعروض الكبيرة'],
     team=[('تسجيل تطوّر الأعضاء من أول كلمة لآخر كلمة','مساعد'),('المساعدة في أعمال القسم','مساعد')], collab=[])]),
 'ai-connect': dict(ic='connect', dept='connect', tag='هنا نوصل النادي للكل', lead='صوت النادي داخل الأكاديمية وخارجها: التسويق والشراكات والخبراء والإعلانات.',
   offers=[('لقاءات الخبراء','نتواصل مع الخبراء والجهات، ونرتّب لقاءاتهم مع المتدربين.',None),('إعلانات النادي','ننسّق الإعلانات الرسمية ونوصلها لكل متدربي الأكاديمية.',None),('حضور على LinkedIn','نجهّز محتوى النادي وننشره على LinkedIn.',None)],
   subs=[dict(id='team', en=None, k='#3fbf7f', ic='connect', lead='ريما العتيبي', ini='ر', role='قائدة القسم', does=['تتواصل مع الخبراء والجهات','تنسّق الإعلانات الرسمية للنادي','ترتّب لقاءات الخبراء وتدعوهم'],
     team=[('تجهيز المحتوى ونشره على LinkedIn','مساعدة')], collab=[])]),
}
svgi = lambda k: f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{SVG_I[k]}</svg>'

# ---------------------------------------------------------------- /stations
leaders = [('رئيسة النادي', 'أفنان الجهني'), ('نائبة الرئيسة', 'سارة الشمراني'), ('مستشار النادي', 'فهد اليامي'), ('المشرف', 'د. مو مدواني')]
lead_row = ''.join(f'<div class="panel lead reveal"><small>{r}</small><b>{n}</b></div>' for r, n in leaders)
stops = ''.join(f'''<li class="stop reveal" style="--k:{c}"><a href="/stations/{s}" class="panel edge">
  <span class="num">{n}</span><span class="ic">{svgi(ST[s]["ic"])}</span>
  <div><h3><span class="ltr">{e(en)}</span></h3><span class="ar">{e(ar)}</span><p>{e(ST[s]["tag"])}</p></div><span class="go">صفحة القسم ←</span></a></li>''' for s, n, en, ar, c in DEPTS)
stations = head('Club stations', 'أقسام النادي', 'خمس محطات على خط واحد، كل محطة لها فريقها ولونها، والخط ينتهي بالمعرض الختامي في مارس.') + f'''
<section class="block" style="padding-top:10px"><div class="wrap">
  <div class="sec-head reveal"><span class="kicker">Leadership</span><h2>قيادة النادي</h2><p>النادي تحت إشراف د. مو مدواني، وتحت مظلة قسم الابتكار والإبداع.</p></div>
  <div class="lead-row">{lead_row}</div>
  <div class="sec-head reveal" style="margin-top:70px"><span class="kicker">Stations</span><h2>محطات النادي</h2></div>
  <ol class="stops">{stops}<li class="stop final reveal"><div class="panel"><span class="num star-n"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6L3.3 9.3l6.1-.7z"/></svg></span><div><h3>المعرض الختامي</h3><p>مارس 2027: نعرض المشاريع ونسلّم الراية للدفعة الجاية.</p></div></div></li></ol>
  <div class="panel pad tv reveal" style="--k:#9d8cf2"><span class="ic">{svgi("voice")}</span><div><span class="kicker ltr">Trainee Voice</span><h3>ممثل المتدربين</h3>
    <p>يوصل احتياجات المتدربين وملاحظاتهم لإدارة النادي، ويتابع الرد عليها. القائد: <b>عبدالرحمن الثقفي</b>.</p></div></div>
</div></section>'''
write('stations/index.html', page('/stations', 'أقسام النادي | نادي الذكاء الاصطناعي', 'قيادة النادي ومحطاته الخمس: AI Lab وقسم Projects & Visions وCreative Studio وAI Speaker وAI Connect.', stations, body_attrs='data-page="stations"', quote=False))

# ---------------------------------------------------------------- department pages
def sub_block(sub):
    hd = (f'<div class="sub-h"><span class="ic">{svgi(sub["ic"])}</span><h3><span class="ltr">{e(sub["en"])}</span> · {e(sub["ar"])}</h3></div>' if sub['en'] else '')
    does = ''.join(f'<li>{e(x)}</li>' for x in sub['does'])
    roles = ''.join(f'<li class="role"><i></i><span>{e(t)}</span><em>{e(r)}</em></li>' for t, r in sub['team'])
    roles += ''.join(f'<li class="role collab"><i></i><span>{e(t)}</span><em>{e(r)}</em></li>' for t, r in sub['collab'])
    return (f'<div class="sub reveal" id="{sub["id"]}" style="--k:{sub["k"]}">{hd}<div class="people">'
            f'<article class="panel edge leader"><span class="av" aria-hidden="true">{e(sub["ini"])}</span><div><h4>{e(sub["lead"])}</h4><span class="pillk">{e(sub["role"])}</span><ul>{does}</ul></div></article>'
            f'<div class="panel team"><h4>أدوار الفريق</h4><ul class="roles">{roles}</ul></div></div>{visions_projects() if sub["id"] == "visions" else ""}</div>')

def visions_projects():
    cards = ''
    for i, p in enumerate(x for x in PROJ if x.get('dept') == 'visions'):
        pv = PREVIEW.get(p.get('preview'), f'<div class="pv pv-robot">{ROBOT}</div>')
        cards += (f'<article class="vproj panel" style="--k:{e(p["color"])}"><button type="button" class="vp-pv" data-lock="{e(p["id"])}" aria-label="افتح {e(p["title"])} (برمز)">{pv}</button>'
                  f'<div class="vp-tx"><div class="proj-top"><span class="num">{i + 1:02d}</span><span class="stage"><i></i>{e(p["stage"])}</span></div>'
                  f'<h4>{e(p["title"])}</h4><span class="proj-en ltr">{e(p["en"])}</span><p>{e(p["summary"])}</p>'
                  f'<button type="button" class="olink lock-link" data-lock="{e(p["id"])}">{LOCK} افتح المشروع</button></div></article>')
    if not cards: return ''
    return (f'<div class="vprojs"><div class="vp-head"><h4>مشاريع <span class="ltr">Visions</span></h4>'
            f'<a class="olink" href="/projects">كل المشاريع بالتفصيل ←</a></div><div class="vp-grid">{cards}</div></div>')

for i, (s, n, en, ar, c) in enumerate(DEPTS):
    d = ST[s]
    prev_s, next_s = (DEPTS[i-1] if i else None), (DEPTS[i+1] if i < len(DEPTS)-1 else None)
    rail_html = ''.join(f'<a href="/stations/{x}" style="--k:{xc}"{" aria-current=\"page\"" if x == s else ""}><i>{xn}</i><span class="ltr">{e(xen)}</span></a>' for x, xn, xen, xar, xc in DEPTS)
    offers = ''.join(f'<div class="panel offer reveal"><span class="num">{j+1:02d}</span><h3>{e(t)}</h3><p>{e(p)}</p>'
                     + (f'<a class="olink" href="{e(l[0])}"{" target=\"_blank\" rel=\"noopener\"" if l[0].endswith(".pdf") else ""}>{e(l[1])} ←</a>' if l else '') + '</div>'
                     for j, (t, p, l) in enumerate(d['offers']))
    pn = ((f'<a class="panel pn-a" href="/stations/{prev_s[0]}" style="--k:{prev_s[4]}"><small>القسم السابق · {prev_s[1]}</small><b class="ltr">{e(prev_s[2])}</b></a>' if prev_s else '<span class="pn-empty"></span>')
          + (f'<a class="panel pn-a next" href="/stations/{next_s[0]}" style="--k:{next_s[4]}"><small>القسم التالي · {next_s[1]}</small><b class="ltr">{e(next_s[2])}</b></a>' if next_s
             else '<a class="panel pn-a next" href="/stations" style="--k:var(--teal)"><small>رجوع</small><b>كل الأقسام</b></a>'))
    body = f'''<section class="dept-hero" style="--k:{c}">
  <div class="wrap">
    <nav class="srail" aria-label="أقسام النادي">{rail_html}</nav>
    <div class="dh-grid">
      <div class="reveal">
        <nav class="crumbs" aria-label="مسار الصفحة"><a href="/">الرئيسية</a><span>›</span><a href="/stations">الأقسام</a><span>›</span><span aria-current="page" class="ltr">{e(en)}</span></nav>
        <span class="kicker ltr">Station {n} / 05</span>
        <h1 class="ltr">{e(en)}</h1><p class="ar">{e(ar)}</p>
        <p class="dtag"><i></i>{e(d["tag"])}</p>
        <p class="dlead">{e(d["lead"])}</p>
        <div class="cta"><a class="btn btn-k" href="/join">انضم للنادي</a><a class="btn btn-ghost" href="/stations">{ARROW}كل الأقسام</a></div>
      </div>
      <div class="d-art" aria-hidden="true"><span class="orbit"></span><span class="ring">{ROBOT}</span><span class="big ltr">{n}</span></div>
    </div>
  </div>
</section>
<section class="block" style="--k:{c}"><div class="wrap">
  <div class="sec-head reveal"><span class="kicker">What we do</span><h2>وش نسوي</h2></div>
  <div class="grid g3">{offers}</div>
  <div class="sec-head reveal" style="margin-top:70px"><span class="kicker">The team</span><h2>فريق القسم</h2><p>نعرض اسم القائد فقط، وأدوار الفريق بدون أسماء.</p></div>
  {''.join(sub_block(x) for x in d["subs"])}
  <div class="sec-head reveal" style="margin-top:70px"><span class="kicker">Events</span><h2>الفعاليات</h2><p>الفعاليات اللي يمر تاريخها تختفي من هنا تلقائيًا.</p></div>
  <div class="ev-cols"><div><h3 class="col-h">فعاليات القسم</h3><ul class="ev-list" id="deptEvents" aria-live="polite"><li class="empty">تُحمَّل الفعاليات…</li></ul></div>
    <div><h3 class="col-h">فعاليات النادي القادمة</h3><ul class="ev-list" id="clubEvents" aria-live="polite"></ul></div></div>
  <div class="band panel reveal"><div><h2>تبي تكون جزء من <span class="ltr">{e(en)}</span>؟</h2><p>سجّل في النادي، واختر القسم اللي يناسبك.</p></div><a class="btn btn-k" href="/join">انضم للنادي</a></div>
  <div class="pn">{pn}</div>
</div></section>'''
    write(f'stations/{s}.html', page(f'/stations/{s}', f'{en} · {ar} | نادي الذكاء الاصطناعي', f'{d["tag"]}. {d["lead"]}', body,
                                    js=('common-data.js','station.js','lock.js'), body_attrs=f'data-page="station" data-dept="{d["dept"]}"', quote=False))

# ---------------------------------------------------------------- calendar
CHEV_L = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M15 6l-6 6 6 6"/></svg>'
CHEV_R = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M9 6l6 6-6 6"/></svg>'
cal = head('Calendar', 'التقويم', 'تقويم النادي وتقويم برنامج الذكاء الاصطناعي في مكان واحد، بالميلادي والهجري.') + f'''
<section class="block" style="padding-top:10px"><div class="wrap">
  <div class="cal-switch reveal">
    <span class="cs-lbl">اختر التقويم:</span>
    <div class="dd" id="calDD">
      <button class="dd-btn" type="button" aria-haspopup="listbox" aria-expanded="false"><span class="dd-dot"></span><b id="ddLabel">التقويم العام</b><svg class="dd-car" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 9l6 6 6-6"/></svg></button>
      <ul class="dd-menu" role="listbox" aria-label="التقويمات">
        <li role="option" data-view="general" aria-selected="true"><span class="dd-dot"></span><div><b>التقويم العام</b><small>فعاليات النادي ومراحل الفصل</small></div></li>
        <li role="option" data-view="program" aria-selected="false"><span class="dd-dot"></span><div><b>تقويم برنامج الذكاء الاصطناعي</b><small>جلسات البرنامج من أبريل 2026 إلى أبريل 2027</small></div></li>
      </ul>
    </div>
  </div>

  <div id="calGeneral" data-view-pane="general">
  <div class="phases" id="phases"></div>
  <div class="cal-grid">
    <div class="panel cal reveal">
      <div class="cal-head"><button class="icon-btn" type="button" id="calPrev" aria-label="الشهر السابق">{CHEV_R}</button>
        <div><b id="calTitle"></b><small id="calHijri"></small></div>
        <button class="icon-btn" type="button" id="calNext" aria-label="الشهر التالي">{CHEV_L}</button></div>
      <div class="cal-days" aria-hidden="true"><span>أحد</span><span>اثنين</span><span>ثلاثاء</span><span>أربعاء</span><span>خميس</span><span>جمعة</span><span>سبت</span></div>
      <div class="cal-cells" id="calCells" role="grid" aria-label="أيام الشهر"></div>
    </div>
    <div>
      <div class="ev-tabs" role="group" aria-label="عرض الفعاليات"><button class="chip" type="button" data-ev="up" aria-pressed="true">القادمة</button><button class="chip" type="button" data-ev="past" aria-pressed="false">السابقة</button></div>
      <ul class="ev-list" id="evList" aria-live="polite"><li class="empty">تُحمَّل الفعاليات…</li></ul>
    </div>
  </div>
  </div>

  <div id="calProgram" data-view-pane="program" hidden>
    <div class="pg-head">
      <div><span class="pg-kick"><i class="live-dot"></i>كل جلسات البرنامج: اللي أخذناها واللي جاية</span>
        <h2>تقويم البرنامج <span class="grad-text" id="pgMonthTitle"></span></h2><p class="pg-hj" id="pgHijri"></p></div>
      <div class="pg-nav"><button class="icon-btn" type="button" id="pgPrev" aria-label="الشهر السابق">{CHEV_R}</button><button class="btn btn-ghost btn-sm" type="button" id="pgToday">اليوم</button><button class="icon-btn" type="button" id="pgNext" aria-label="الشهر التالي">{CHEV_L}</button></div>
    </div>
    <div class="pg-months" id="pgMonths" role="tablist" aria-label="أشهر البرنامج"></div>
    <div class="pg-legend"><span><i class="lg ex"></i>أسبوع الاختبارات</span><span><i class="lg pj"></i>المشاريع</span><span><i class="lg hol"></i>إجازة</span><span><i class="lg td"></i>اليوم</span><span><i class="lg dn"></i>تم أخذها</span></div>
    <div class="pg-grid">
      <div class="panel pg-cal">
        <div class="pg-days" aria-hidden="true"><span>الأحد</span><span>الاثنين</span><span>الثلاثاء</span><span>الأربعاء</span><span>الخميس</span><span class="we">الجمعة</span><span class="we">السبت</span></div>
        <div class="pg-cells" id="pgCells"></div>
        <ul class="pg-list" id="pgList"></ul>
      </div>
      <aside class="panel pg-side" id="pgSide" aria-live="polite"></aside>
    </div>
    <p class="credit">المصدر: بيانات <a class="olink" href="/projects#smart-screen">الشاشة التدريبية الذكية</a>. المواعيد قابلة للتغيير حسب الأكاديمية.</p>
  </div>
</div></section>'''
write('calendar.html', page('/calendar', 'التقويم | نادي الذكاء الاصطناعي', 'تقويم نادي الذكاء الاصطناعي وتقويم جلسات برنامج الذكاء الاصطناعي، بالميلادي والهجري.', cal, js=('common-data.js', 'calendar.js', 'progcal.js'), body_attrs='data-page="calendar"', quote=False))

projects = head('Visions · الرؤى', 'مشاريع <span class="ltr">Visions</span>', 'مشاريع حقيقية من قسم Visions، من الفكرة لين نموذج يشتغل. تقدر تتعرف على فكرة كل مشروع هنا، وفتح المشروع نفسه برمز خاص.') + f'''
<section class="block" style="padding-top:10px"><div class="wrap">
  <div class="projs">{''.join(proj_card(i, p) for i, p in enumerate(PROJ))}</div>
  <div class="next-proj panel reveal"><span class="np-plus" aria-hidden="true">+</span><div><h2>مشروعك ممكن يكون الجاي</h2>
    <p>عندك فكرة؟ قسم Visions يستقبلها ويقيّمها، وقسم Projects يساعدك تحوّلها لمشروع يشتغل وينعرض هنا.</p></div>
    <div class="cta"><a class="btn btn-teal" href="/stations/ai-forge-visions#visions">شارك فكرتك</a><a class="btn btn-ghost" href="/join">انضم للنادي</a></div></div>
</div></section>'''
write('projects.html', page('/projects', 'مشاريع Visions | نادي الذكاء الاصطناعي', 'مشاريع قسم Visions في نادي الذكاء الاصطناعي: الشاشة التدريبية الذكية، والتحضير الذكي، ومأمن للإخلاء، ورؤية السلامة.', projects, js=('lock.js',), body_attrs='data-page="projects"', quote=False))

# ---------------------------------------------------------------- events (from data/events.json)
EVD = json.loads((SITE / 'data' / 'events.json').read_text(encoding='utf-8'))
AR_DAYS = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد']
AR_MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
TYPE_K = {'دورة': '#22b0ad', 'تدشين': '#f26b3a', 'ملتقى': '#e7b85c', 'ورشة': '#f26b3a', 'مشاريع': '#e7b85c', 'معرض': '#e2559b', 'لقاء': '#5aa0f0'}
PH = {p['id']: p for p in EVD['phases']}
import datetime as _dt
def ar_date(s):
    if not s: return 'يُعلن الموعد'
    d = _dt.date.fromisoformat(s)
    return f'{AR_DAYS[d.weekday()]} {d.day} {AR_MONTHS[d.month - 1]} {d.year}'
EI = lambda d: f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
IC_CAL = EI('<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/>')
IC_PIN = EI('<path d="M12 21s7-6.2 7-11.5A7 7 0 0 0 5 9.5C5 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>')
IC_CLK = EI('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>')
IC_MIC = EI('<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>')
IC_TYPE = EI('<path d="M4 6h16M4 12h16M4 18h10"/>')

def ev_cover(ev, big=False):
    k = TYPE_K.get(ev.get('type'), '#22b0ad')
    if ev.get('img'):
        wh = f' width="{ev["imgW"]}" height="{ev["imgH"]}"' if ev.get('imgW') else ''
        tall = ev.get('imgH', 0) > ev.get('imgW', 1)   # portrait poster: show it whole on a blurred copy of itself
        return f'<div class="ev-cover has-img{" tall" if tall else ""}" style="--k:{k}{f";--img:url({e(ev["img"])})" if tall else ""}"><img src="{e(ev["img"])}" alt="صورة {e(ev["title"])}"{wh}{"" if big else " loading=\"lazy\""}></div>'
    return (f'<div class="ev-cover gen" style="--k:{k}" aria-hidden="true"><span class="gc-type">{e(ev.get("type", ""))}</span>'
            + (f'<span class="gc-title">{e(ev["en"])}</span>' if ev.get('en') and not big else '') + f'{ROBOT}</div>')

def ev_card(ev):
    k = TYPE_K.get(ev.get('type'), '#22b0ad')
    tags = ''.join(f'<span class="tg">{e(t)}</span>' for t in ev.get('tags', [])[:3])
    return (f'<a class="evc panel reveal" href="/events/{e(ev["slug"])}" style="--k:{k}" data-date="{e(ev["date"])}" data-end="{e(ev.get("end", ""))}"{' data-done="1"' if ev.get('feedback') else ''}>'
            f'{ev_cover(ev)}<span class="evs" data-status></span>'
            f'<div class="evc-b"><div class="evc-meta"><span>{IC_CAL}{e(ar_date(ev["date"]))}</span>{f"<span>{IC_PIN}{e(ev["mode"])}</span>" if ev.get("mode") else ""}</div>'
            f'<h3>{e(ev["title"])}</h3><p>{e(ev["desc"])}</p><div class="tgs">{tags}</div></div></a>')

evs_sorted = sorted(EVD['events'], key=lambda x: (x['date'] == '', x['date'] or PH.get(x.get('phase'), {}).get('start', '')))
events_page = head('Events', 'الفعاليات', 'دورات وورش ولقاءات النادي، بتفاصيلها: الموعد والمكان والمقدّم ووش بتستفيد.') + f'''
<section class="block" style="padding-top:10px"><div class="wrap">
  <div class="ev-filter" role="group" aria-label="تصفية الفعاليات"><button class="chip" type="button" data-f="all" aria-pressed="true">الكل</button><button class="chip" type="button" data-f="up" aria-pressed="false">القادمة</button><button class="chip" type="button" data-f="past" aria-pressed="false">السابقة</button></div>
  <div class="evg" id="evGrid">{''.join(ev_card(x) for x in evs_sorted)}</div>
  <p class="empty" id="evEmpty" hidden>ما فيه فعاليات هنا حاليًا.</p>
  <p class="credit" style="text-align:center;margin-top:26px">تبي تشوفها على شكل شهر؟ <a class="olink" href="/calendar">افتح التقويم ←</a></p>
</div></section>'''
write('events/index.html', page('/events', 'الفعاليات | نادي الذكاء الاصطناعي', 'دورات وورش ولقاءات نادي الذكاء الاصطناعي بتفاصيلها.', events_page,
      js=('common-data.js', 'events.js'), body_attrs='data-page="events"', quote=False))

def fb_section(ev):
    fb = ev.get('feedback')
    if not fb: return ''
    hl = ''.join(f'<span class="fb-hl">{e(h)}</span>' for h in fb.get('highlights', []))
    qs = ''.join(fb_bubble(q) for q in fb.get('quotes', []))
    ims = ''.join(f'<a class="fb-img" href="{e(i["src"])}" target="_blank" rel="noopener" aria-label="افتح {e(i["alt"])}"><img src="{e(i["src"])}" alt="{e(i["alt"])}" width="{i["w"]}" height="{i["h"]}" loading="lazy"></a>' for i in fb.get('imgs', []))
    return (f'<section class="panel evd-box evd-fb reveal" id="feedback" aria-labelledby="fbT"><h2 id="fbT">{IC_CHAT}آراء الحضور</h2>'
            f'<p>وش قالوا الحضور عن الورشة. نعرض الآراء بدون أسماء.</p><div class="fb-hls">{hl}</div><div class="fbg">{qs}</div>'
            + (f'<div class="fb-imgs">{ims}</div>' if ims else '') + '</section>')

for ev in EVD['events']:
    k = TYPE_K.get(ev.get('type'), '#22b0ad')
    ph = PH.get(ev.get('phase'), {})
    tiles = [(IC_CAL, 'التاريخ', ar_date(ev['date']), f'<small class="hj" data-hj="{e(ev["date"])}"></small>' if ev['date'] else ''),
             (IC_CLK, 'الوقت', ev.get('time') or 'يُعلن', ''),
             (IC_MIC, 'المقدّم', ev.get('speaker') or 'يُعلن', ''),
             (IC_PIN, 'المكان', ev.get('place') or 'يُعلن', ''),
             (IC_TYPE, 'النوع', ' · '.join(x for x in [ev.get('type'), ev.get('mode')] if x), '')]
    tiles_html = ''.join(f'<div class="tile"><span class="ti">{i}</span><small>{l}</small><b{" class=\"ltr\"" if v.isascii() else ""}>{e(v)}</b>{x}</div>' for i, l, v, x in tiles)
    tags = ''.join(f'<span class="tg">{e(t)}</span>' for t in ev.get('tags', []))
    paras = ''.join(f'<p>{e(t)}</p>' for t in ev.get('details', [])) or f'<p>{e(ev["desc"])}</p>'
    ics = f'{ev["title"]}|{ev["date"]}|{ev.get("end", "")}'
    body = f'''<section class="evd" style="--k:{k}" data-date="{e(ev["date"])}" data-end="{e(ev.get("end", ""))}"{' data-done="1"' if ev.get('feedback') else ''}><div class="wrap evd-w">
  <nav class="crumbs reveal" aria-label="مسار الصفحة"><a href="/">الرئيسية</a><span>›</span><a href="/events">الفعاليات</a><span>›</span><span aria-current="page">{e(ev["title"])}</span></nav>
  <div class="evd-pv reveal">{ev_cover(ev, big=True)}<span class="evs" data-status></span></div>
  <div class="evd-h reveal"><div class="tgs top"><span class="tg k">{e(ev.get("type", ""))}</span>{f'<span class="tg">{e(ph["title"])}</span>' if ph else ''}</div>
    <h1>{e(ev["title"])}</h1>{f'<p class="evd-en ltr">{e(ev["en"])}</p>' if ev.get("en") else ''}<p class="evd-lead">{e(ev["desc"])}</p><div class="tgs">{tags}</div></div>
  <div class="tiles reveal">{tiles_html}</div>
  <div class="panel evd-box reveal"><h2>{EI('<path d="M4 5a2 2 0 0 1 2-2h12v16H6a2 2 0 0 0-2 2z"/><path d="M8 7h6M8 11h6"/>')}تفاصيل الفعالية</h2>{paras}
    {f'<p class="note-k">{e(ev["note"])}</p>' if ev.get("note") else ''}</div>
  {fb_section(ev)}
  <div class="panel evd-state reveal" data-state>
    <div class="st-up"><b>باقي على الفعالية</b><span class="cd" data-countdown></span><button class="btn btn-k" type="button" data-ics="{e(ics)}">+ أضف لتقويمك</button></div>
    <div class="st-today"><b>الفعالية اليوم</b><span>لا تفوّتها!</span></div>
    <div class="st-past"><b>هذه الفعالية انتهت</b><span>تابع الفعاليات الجاية في <a class="olink" href="/events">الفعاليات</a>.</span></div>
    <div class="st-tbd"><b>الموعد يُعلن قريبًا</b><span>تابع قنوات النادي.</span></div>
  </div>
  <a class="btn btn-ghost back reveal" href="/events">{ARROW}كل الفعاليات</a>
</div></section>'''
    write(f'events/{ev["slug"]}.html', page(f'/events/{ev["slug"]}', f'{ev["title"]} | فعاليات نادي الذكاء الاصطناعي', ev['desc'], body,
          js=('common-data.js', 'events.js'), body_attrs='data-page="event"', quote=False))

# ---------------------------------------------------------------- library
lib = head('Library', 'المكتبة', 'منصات تعلّم موثوقة، وبرومبتات جاهزة تنسخها وتعدّلها على احتياجك.') + '''
<section class="block" style="padding-top:10px"><div class="wrap">
  <div class="ev-tabs" role="group" aria-label="أقسام المكتبة"><button class="chip" type="button" data-lib="res" aria-pressed="true">منصات التعلّم</button><button class="chip" type="button" data-lib="prompts" aria-pressed="false">مكتبة البرومبتات</button></div>
  <div class="grid g3" id="libRes"></div>
  <div id="libPrompts" hidden><div class="frow" role="group" aria-label="تصفية البرومبتات" id="fPrompt"></div><div class="grid g2" id="promptGrid"></div></div>
</div></section>'''
write('library.html', page('/library', 'المكتبة | نادي الذكاء الاصطناعي', 'منصات تعلّم موثوقة وبرومبتات جاهزة لأقسام النادي.', lib, js=('library.js',), body_attrs='data-page="library"', quote=False))

# ---------------------------------------------------------------- heroes
heroes = head('Club heroes', 'أبطال النادي', 'نحتفي كل أسبوعين بالأعضاء اللي صنعوا فرق. نعرض الاسم واللقب فقط، وبموافقة صاحبه.') + '''
<section class="block" style="padding-top:10px"><div class="wrap"><div id="heroBox"></div></div></section>'''
write('heroes.html', page('/heroes', 'أبطال النادي | نادي الذكاء الاصطناعي', 'أبطال نادي الذكاء الاصطناعي كل أسبوعين.', heroes, js=('common-data.js','heroes.js'), body_attrs='data-page="heroes"', quote=False))

# ---------------------------------------------------------------- portal (placeholder) + 404
PORTAL_DEPTS = [('lab', 'AI Lab', 'التدريب والتطوير', '#f26b3a'), ('pv', 'Projects · Visions', 'المشاريع والرؤى', '#e7b85c'), ('studio', 'Creative Studio', 'التصميم والفعاليات', '#e2559b'), ('speaker', 'AI Speaker', 'الخطابة والإلقاء', '#5aa0f0'), ('connect', 'AI Connect', 'العلاقات العامة', '#3fbf7f')]
pd_opts = ''.join(f'<label class="pl-opt" style="--k:{c}"><input type="radio" name="dept" value="{k}"{" checked" if i == 0 else ""}><span><b class="ltr">{e(n)}</b><small>{e(a)}</small></span></label>' for i, (k, n, a, c) in enumerate(PORTAL_DEPTS))
pd_lead = ''.join(f'<label class="pl-opt pl-role" style="--k:#9d8cf2"><input type="radio" name="dept" value="{k}"><span><b>{t}</b><small>{n}</small></span></label>' for k, t, n in
                  [('admin', 'رئيسة النادي', 'كل الصلاحيات'), ('vp', 'نائبة الرئيسة', 'عرض كل الأقسام'), ('advisor', 'مستشار النادي', 'عرض كل الأقسام'), ('ammar', 'م. عمار الجهني', 'يتابع كل الأقسام')])
P_ICON = lambda d: f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
portal = f'''<section class="pt" id="portal">
  <div class="pt-login wrap" id="ptLogin">
    <form class="pl-card panel" id="ptForm" autocomplete="off" novalidate>
      <div class="pl-bot">{ROBOT}</div>
      <span class="kicker">Leaders portal</span>
      <h1>دخول قادة النادي</h1>
      <p class="pl-lead">بوابة خاصة لقادة الأقسام ومساعديهم. اختر قسمك واكتب كلمة السر.</p>
      <fieldset class="pl-depts"><legend>القسم</legend>{pd_opts}</fieldset>
      <fieldset class="pl-depts pl-leads"><legend>قيادة النادي والمتابعة</legend>{pd_lead}</fieldset>
      <label class="pl-pw"><span>كلمة السر</span><span class="pl-in"><input id="ptPw" type="password" required autocomplete="current-password" dir="ltr" spellcheck="false">
        <button type="button" class="pl-eye" id="ptEye" aria-label="إظهار كلمة السر">{P_ICON('<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>')}</button></span></label>
      <p class="pl-err" id="ptErr" role="alert" aria-live="assertive"></p>
      <button class="btn btn-teal pl-go" type="submit" id="ptGo">دخول</button>
      <p class="pl-note">{P_ICON('<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>')}بيانات كل قسم مشفّرة بكلمة سره، وتبقى مفتوحة لين تسكّر التبويب أو تضغط «خروج».</p>
    </form>
  </div>

  <div class="pt-app" id="ptApp" hidden>
    <aside class="pt-side">
      <div class="ps-brand">{ROBOT}<div><b>بوابة القادة</b><small id="ptDeptName"></small></div></div>
      <nav class="ps-nav" aria-label="أقسام البوابة">
        <button type="button" data-tab="news">{P_ICON('<path d="M3 11v2a1 1 0 0 0 1 1h2l5 4V6L6 10H4a1 1 0 0 0-1 1z"/><path d="M16 8a5 5 0 0 1 0 8M19 5a9 9 0 0 1 0 14"/>')}<span>الإعلانات</span><em class="nb" id="ptNewsN" hidden></em></button>
        <button type="button" data-tab="profile" id="ptProfTab" hidden>{P_ICON('<path d="M12 3l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.4l-5.2 2.7 1-5.8L3.5 9.2l5.9-.9z"/>')}<span>ملف النادي</span></button>
        <button type="button" data-tab="board" aria-current="page">{P_ICON('<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>')}<span>لوحة المهام</span></button>
        <button type="button" data-tab="weekly">{P_ICON('<path d="M8 3v4M16 3v4"/><rect x="3" y="5" width="18" height="16" rx="3"/><path d="M7 12h4M7 16h8"/>')}<span>الخطة الأسبوعية</span></button>
        <button type="button" data-tab="months">{P_ICON('<path d="M4 6h16M4 12h16M4 18h10"/>')}<span>مهام الأشهر</span></button>
        <button type="button" data-tab="cal">{P_ICON('<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/>')}<span>تقويم المهام</span></button>
        <button type="button" data-tab="meet">{P_ICON('<circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.5"/><path d="M3 20a6 6 0 0 1 12 0M14 20a4.5 4.5 0 0 1 7-3.7"/>')}<span>اجتماعات النادي</span></button>
        <button type="button" data-tab="files">{P_ICON('<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>')}<span>ملفات النادي</span></button>
      </nav>
      <div class="ps-foot"><div class="ps-lead" id="ptLeader"></div>
        <button type="button" class="btn btn-ghost btn-sm" id="ptOut">{P_ICON('<path d="M15 4h3a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-3M10 17l-5-5 5-5M5 12h11"/>')}خروج</button></div>
    </aside>
    <main class="pt-main">
      <div class="pt-depts" id="ptDepts" role="tablist" aria-label="الأقسام" hidden></div>
      <header class="pt-top"><div><h2 id="ptTitle"></h2><p id="ptSub"></p></div>
        <label class="pt-search">{P_ICON('<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>')}<span class="sr">ابحث في المهام</span><input id="ptQ" type="search" placeholder="ابحث في المهام…"></label></header>
      <div id="ptView" aria-live="polite"></div>
    </main>
  </div>
</section>'''
write('portal/index.html', page('/portal', 'دخول قادة النادي | نادي الذكاء الاصطناعي', 'بوابة خاصة لقادة أقسام النادي.', portal,
      css=('portal.css',), js=('common-data.js', 'portal.js'), body_attrs='data-page="portal" data-no-bot', quote=False, with_footer=False, noindex=True))
nf = f'''<section class="center-page"><div class="cp-in"><div class="cp-bot">{ROBOT}</div><span class="kicker">404</span>
  <h1>الروبوت ما لقى الصفحة</h1><p>يمكن الرابط تغيّر أو انشال. جرّب الرئيسية، أو اسأل الروبوت.</p>
  <div class="cta" style="justify-content:center"><a class="btn btn-teal" href="/">الرئيسية</a><a class="btn btn-ghost" href="/ask">اسأل النادي</a></div></div></section>'''
write('404.html', page('/404', 'الصفحة مو موجودة | نادي الذكاء الاصطناعي', 'الصفحة المطلوبة مو موجودة.', nf, body_attrs='data-page="404"', quote=False, with_footer=False))
