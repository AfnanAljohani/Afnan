"""Builds the EWA AI Club public pages into ../../ai-club.

Run:  python3 tools/ewa-ai-club/build.py
Every page shares one head, the glass nav and the footer, so edit them here, not in the HTML.
This folder sits outside ai-club, so Vercel never publishes it.
"""
import html, pathlib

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
CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; "
       "connect-src 'self'; media-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'")
ICON = lambda d, w=2: f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
ARROW = ICON('<path d="M19 12H5M11 18l-6-6 6-6"/>')

NAV_LINKS = [('/', 'الرئيسية'), ('/about', 'عن النادي'), ('/stations', 'الأقسام'), ('/calendar', 'التقويم'), ('/ideas', 'معرض الأفكار'), ('/ask', 'اسأل النادي')]
MORE = [('/library', 'المكتبة'), ('/heroes', 'أبطال النادي')]
DEPTS = [  # slug, number, English, Arabic, color
  ('ai-lab', '01', 'AI Lab', 'التدريب والتطوير', '#f26b3a'),
  ('ai-forge-visions', '02', 'AI Forge & Visions', 'المشاريع والرؤى', '#e7b85c'),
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
      <div><h4>النادي</h4><ul><li><a href="/about">عن النادي</a></li><li><a href="/calendar">التقويم</a></li><li><a href="/ideas">معرض الأفكار</a></li><li><a href="/library">المكتبة</a></li></ul></div>
      <div><h4>تواصل</h4><ul><li><a href="/ask">اسأل الروبوت</a></li><li><a href="/join">انضم للنادي</a></li><li><a href="/portal">دخول قادة النادي</a></li></ul></div>
    </div>
    <div class="foot-line">
      <span class="sig">لا نتعلم الذكاء الاصطناعي، نصنع أثره · <b>EWA AI CLUB 2026-27</b></span>
      <span>بإشراف د. مو مدواني · تحت مظلة قسم الابتكار والإبداع</span>
      <span class="ltr">Design &amp; development: <b>Afnan Aljohani</b></span>
    </div>
  </div>
</footer>'''

def page(path, title, desc, body, *, css=(), js=(), modules=(), body_attrs='', with_nav=True, with_footer=True, quote=True):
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
<meta name="theme-color" content="#07111d">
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
QR = f'<svg class="qr-code" viewBox="{vb}" role="img" aria-label="رمز QR لصفحة الانضمام"><path d="{qd.strip()}" fill="currentColor"/></svg>'

GATES = [
  ('/about', 'عن النادي', 'الفكرة والأهداف والقيم، وكيف يشتغل النادي.', '#22b0ad', 'about'),
  ('/stations', 'الأقسام', 'خمس محطات، كل وحدة لها فريقها ولونها.', '#e7b85c', 'stations'),
  ('/calendar', 'التقويم', 'الدورة والتدشين والورش، بالهجري والميلادي.', '#5aa0f0', 'calendar'),
  ('/ideas', 'معرض الأفكار', 'أفكار المتدربين من الفكرة لين النموذج.', '#e2559b', 'ideas'),
  ('/ask', 'اسأل النادي', 'روبوت النادي يجاوبك على طول.', '#3fbf7f', 'ask'),
  ('/library', 'المكتبة', 'منصات تعلّم وبرومبتات جاهزة لكل قسم.', '#f26b3a', 'library'),
]
GLYPH = {
  'about': '<circle cx="40" cy="40" r="22"/><path d="M40 30v2M40 38v14"/>',
  'stations': '<path d="M8 40h64"/><circle cx="14" cy="40" r="6"/><circle cx="29" cy="40" r="6"/><circle cx="44" cy="40" r="6"/><circle cx="59" cy="40" r="6"/><circle cx="72" cy="40" r="4"/>',
  'calendar': '<rect x="16" y="20" width="48" height="44" rx="8"/><path d="M16 34h48M30 14v12M50 14v12"/><circle cx="32" cy="46" r="3"/><circle cx="48" cy="52" r="3"/>',
  'ideas': '<path d="M40 14a18 18 0 0 0-10 33v7h20v-7a18 18 0 0 0-10-33z"/><path d="M32 62h16M35 68h10"/>',
  'ask': '<path d="M14 22h52v30H36l-12 10V52H14z"/><circle cx="30" cy="37" r="3"/><circle cx="40" cy="37" r="3"/><circle cx="50" cy="37" r="3"/>',
  'library': '<path d="M18 16h14v48H18zM34 16h14v48H34zM52 18l12 3-10 44-12-3z"/>',
}
gates = ''.join(
  f'<a class="gate panel reveal" href="{h}" style="--k:{c}"><span class="path ltr">{h}</span>'
  f'<svg class="glyph" viewBox="0 0 80 80" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{GLYPH[g]}</svg>'
  f'<h3>{t}</h3><p>{d}</p><span class="go">افتح الصفحة ←</span></a>' for h, t, d, c, g in GATES)
rail = ''.join(f'<a href="/stations/{s}" style="--k:{c}" title="{e(en)} · {e(ar)}"><i>{n}</i><span class="ltr">{e(en)}</span></a>' for s, n, en, ar, c in DEPTS)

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
<i>7</i>    stations   = [<s>"AI Lab"</s>, <s>"AI Forge &amp; Visions"</s>,
<i>8</i>                  <s>"Creative Studio"</s>, <s>"AI Speaker"</s>, <s>"AI Connect"</s>]
<i>9</i>    season     = (<s>"2026-12"</s>, <s>"2027-03"</s>)
<i>10</i>
<i>11</i>    <k>def</k> <f>mission</f>(self):
<i>12</i>        <k>return</k> <s>"Learn. Build. Innovate. Impact."</s></code></pre>
      <div class="code-foot"><span><i></i>status: running</span><span class="ltr">UTF-8 · LF</span></div>
    </figure>
  </div>
</section>'''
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
