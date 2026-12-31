#!/usr/bin/env python3
"""Builds the three landing page directions in directions/ (previews for review, not linked from the site
and hidden from search engines). Text, prices and pictures come from the same sources as the live pages.

    python3 -B source/build_directions.py
"""
import hashlib, html, json, os, re, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
E = html.escape
sides = json.load(open('source/copy_sides.json'))
projects = {p['slug']: p for p in json.load(open('source/projects.json'))}
icons = json.load(open('source/icons.json'))
word = json.load(open('source/wordmark-letters.json'))

# Each big letter in its own box, cut from the wordmark (x, y, width, height in wordmark units).
BOX = {'s': (0, 14.2, 462, 701.2), 'o': (526.9, 204, 497.1, 511.3), 'l': (1058, 14.2, 240, 701.2), 'e': (1334, 203.9, 453, 511),
       'r': (1825, 218.8, 402, 496.4), 't': (2253, 79, 317, 636.2), 'i': (2595, 19.4, 235, 695.8), 'c': (2864.9, 204, 444.2, 511.2)}
PATH = dict(zip('solertic', word['letters']))

def letter(l, cls=''):
    b = BOX[l]
    dot = f'<path class="dotted" d="{word["dotPath"]}"/>' if l == 'i' else ''
    return f'<svg class="big big--{l} {cls}" viewBox="{b[0]} {b[1]} {b[2]} {b[3]}" aria-hidden="true"><path fill="currentColor" d="{PATH[l]}"/>{dot}</svg>'

def icon(name):
    v = icons.get(name) or icons.get(name + 'Icon')
    return v if v.startswith('<svg') else f'<svg class="hi" viewBox="0 0 24 24" fill="none" aria-hidden="true">{v}</svg>'

LINES = ['Brand and Design', 'Websites and Managed Care', 'Data Systems and Dashboards', 'AI Integration and Automation']
KEYS = ['brand', 'web', 'data', 'ai']
SHORT = ['Identity, templates and documents your team can use every day.',
         'Websites, stores and care plans, with accessibility testing when you need it.',
         'Dashboards and automated reports built on your own data.',
         'AI that works inside your tools, answers from your own information and is tested before you rely on it.']
STEPS = [('Pick a Fixed Scope', 'Every service has a clear scope and a fixed price: what is included, what is not, and the timeline.'),
         ('Get a Written Quote', 'We confirm scope, price and dates in writing, with one named lead responsible for quality.'),
         ('We Build and Check', 'One team builds it, and a second specialist checks every deliverable before you see it.'),
         ('Run It from Day One', 'The work is handed over ready for your team to run: the files, a short guide and a training session. Accounts and admin rights stay with you.')]
WHY = [('One Team, Start to Finish', 'Your brand, website, data and AI are handled by one core team, joined by vetted specialists when a project needs them. One named lead is responsible for quality and deadlines.'),
       ('Clear Scope, Fixed Price', 'We publish what is included, what is not, how long it takes and what it costs. Before work starts, you get a written quote that confirms all of it.'),
       ('Proven, Not Promised', 'Accessibility work comes with a dated WCAG test report, AI assistants with a test log, and low-bandwidth sites with measured page weights.'),
       ('Ready on Day One, Yours for Good', 'Work is built in accounts you own, so your team can run it from day one and carry on without us.')]
WHO = [('business', 'Businesses and Government', 'Small and mid-sized businesses and non-profits, municipalities and public agencies in Canada and the United States.', 'Explore business services'),
       ('development', 'International Development', 'UN agencies, international and local NGOs, foundations and donor-funded projects.', 'Explore development services')]
START = [('business', 'Accessibility Check and Fix'), ('business', 'Starter Website + Care'), ('business', 'AI Team Kickstart'),
         ('development', 'Report Design Sprint'), ('development', 'Dashboard in 15 Days'), ('development', 'Responsible AI Starter')]

def packages():
    out = []
    for side in ('business', 'development'):
        for key, line in zip(KEYS, sides[side]['lines']):
            for p in line['packages']:
                cad = re.search(r'CAD ([\d,]+)', p['price']); usd = re.search(r'USD ([\d,]+)', p['price'])
                time = p['timeline'].rstrip('.')
                n = int(re.search(r'\d+', time)[0])
                days = n * 5 if 'week' in time else n
                out.append({'side': side, 'need': key, 'name': p['name'], 'lead': re.split(r' (?:CAD|USD) [\d,]+', p['one_line'])[0],
                            'in': p['included'], 'out': p['excluded'], 'time': time, 'days': days,
                            'cad': int(cad[1].replace(',', '')) if cad else None, 'usd': int(usd[1].replace(',', '')),
                            'plus': 'plus platform fees' if 'plus platform' in p['price'] else ''})
    return out
PACK = packages()
def pack(side, name): return next(p for p in PACK if p['side'] == side and p['name'] == name)
def money(p): return f'CAD {p["cad"]:,}' if p['cad'] else f'USD {p["usd"]:,}'
def quote_link(side, name): return f'../contact?for={side}&amp;service={urllib.parse.quote("Package: " + name)}#brief'

def pic(path, alt, sizes, cls='', lazy=True, extra=''):
    slug, n = path.split('/')
    from PIL import Image
    w, h = Image.open(f'img/reel/{slug}/l/{n}.webp' if os.path.exists(f'img/reel/{slug}/l/{n}.webp') else f'img/reel/{slug}/{n}.webp').size
    s = [f'../img/reel/{slug}/m/{n}.webp 480w', f'../img/reel/{slug}/{n}.webp 960w']
    if os.path.exists(f'img/reel/{slug}/l/{n}.webp'): s.append(f'../img/reel/{slug}/l/{n}.webp 1600w')
    return (f'<img src="../img/reel/{slug}/{n}.webp" srcset="{", ".join(s)}" sizes="{sizes}" width="{w}" height="{h}" alt="{E(alt)}"'
            f'{" class=" + chr(34) + cls + chr(34) if cls else ""}{" loading=" + chr(34) + "lazy" + chr(34) if lazy else ""} decoding="async" draggable="false"{extra}>')

WORK = [('ohw-dashboard', 'OHW', 'MEAL dashboard', '04'), ('kebabco-brand', 'Kebab & Co', 'Brand and website', '15'), ('zaytoun-brand', 'Zaytoun International Market', 'Brand and online store', '23'),
        ('snapsolutions-platform', 'SnapSolutions', 'Consulting platform', '08'), ('purplebird-brand', 'PurpleBird', 'Brand and website', '09'), ('cei-brand', 'CEI Impact', 'Identity and website', '01'),
        ('adroit-templates', 'Adroit Associates', 'Document system', '04'), ('ipas-booklet', 'Ipas Ethiopia', 'Research booklet', '02')]

ver = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()[:8]
def page(name, title, css, js, body, data=None, ground='#ffffff'):
    out = f'''<!DOCTYPE html>
<html lang="en" class="d-{name}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="{ground}">
<link rel="icon" href="../favicon.ico" sizes="32x32"><link rel="icon" href="../img/logomark.svg" type="image/svg+xml">
<link rel="preload" href="../fonts/AlloSharp.v2.woff2" as="font" type="font/woff2" crossorigin>
<script>
  // Motion follows the visitor's system; ?motion turns it on and ?motion=off turns it off.
  (function (h, q) {{
    var m = q.has('motion') ? q.get('motion') !== 'off' : !matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (m) h.classList.add('mo');
  }})(document.documentElement, new URLSearchParams(location.search));
</script>
<link rel="stylesheet" href="../css/tokens.css?v={ver('css/tokens.css')}">
<link rel="stylesheet" href="../css/base.css?v={ver('css/base.css')}">
<link rel="stylesheet" href="shared.css?v={ver('directions/shared.css')}">
{f'<link rel="stylesheet" href="{css}?v={ver("directions/" + css)}">' if css else ''}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{body}
{f'<script type="application/json" id="data">{json.dumps(data, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script>' if data else ''}
{f'<script src="{js}?v={ver("directions/" + js)}" defer></script>' if js else ''}
</body>
</html>
'''
    open(f'directions/{name}.html', 'w').write(out)

HEADER = f'''<header class="top">
  <a class="logo" href="../" aria-label="Solertic, home"><svg viewBox="0 0 3310 702" aria-hidden="true"><use href="../img/brand.svg#wordmark"/></svg></a>
  <nav class="top__nav" aria-label="Main"><a href="../about">About</a><a href="../work">Work</a><a href="../business/">Businesses and Government</a><a href="../development/">International Development</a></nav>
  <a class="btn top__cta" href="../contact#brief">Get a Quote</a>
  <details class="menu"><summary>Menu</summary><nav aria-label="Menu"><a href="../about">About</a><a href="../work">Work</a><a href="../business/">Businesses and Government</a><a href="../development/">International Development</a><a href="../contact">Contact</a></nav></details>
</header>'''
FOOTER = f'''<footer class="foot">
  <div class="foot__row">
    <p>100 King Street West, Suite 5700, Toronto, ON M5X 1C7, Canada.</p>
    <nav aria-label="Footer"><a href="../about">About</a><a href="../work">Work</a><a href="../business/">Businesses and Government</a><a href="../development/">International Development</a><a href="../contact">Contact</a><a href="../privacy">Privacy</a><a href="../ai-use">How We Use AI</a></nav>
    <a href="mailto:hello@solertic.com">hello@solertic.com</a>
    <p>© 2026 Solertic Inc.</p>
  </div>
  <svg class="foot__mark" viewBox="0 0 3310 702" role="img" aria-label="Solertic"><use href="../img/brand.svg#wordmark"/></svg>
</footer>'''

# ------------------------------------------------------------------ 1. Big Letters
def letters():
    nav = ''.join(f'<a href="#{l}" data-l="{l}" aria-label="{E(n)}"><svg viewBox="{BOX[l][0]} 14 {BOX[l][2]} 702" aria-hidden="true"><path fill="currentColor" d="{PATH[l]}"/>{chr(60) + "path class=" + chr(34) + "dotted" + chr(34) + " d=" + chr(34) + word["dotPath"] + chr(34) + "/>" if l == "i" else ""}</svg></a>'
                  for l, n in zip('solertic', ['Start', 'Work', 'What We Do', 'Who We Work With', 'Popular Starting Points', 'How We Work', 'Get a Quote', 'Contact']))
    shots = ''.join(pic(f'{s}/{n}', '', '(max-width: 900px) 100vw, 90vw', cls='is-on' if i == 0 else '', lazy=i > 0) for i, (s, _, _, n) in enumerate(WORK))
    works = ''.join(f'<li><a href="../work/{s}" data-i="{i}"><b>{E(n)}</b><span>{E(k)}</span></a></li>' for i, (s, n, k, _) in enumerate(WORK))
    SVC = ['kebabco-brand/15', 'zaytoun-brand/23', 'ohw-dashboard/04', 'snapsolutions-platform/08']
    svc = ''.join(f'<li><a href="../business/#{re.sub("[^a-z]+", "-", n.lower())}"><h3>{n}</h3><p>{t}</p>{pic(p, "", "300px")}</a></li>' for n, t, p in zip(LINES, SHORT, SVC))
    who = ''.join(f'<a class="who" href="../{s}/"><h3>{n}</h3><p>{t}</p><span class="who__go">{g} <i aria-hidden="true">→</i></span></a>' for s, n, t, g in WHO)
    st = ''.join(f'<li><a href="{quote_link(s, n)}"><h3>{E(n)}</h3><p class="amt">{money(pack(s, n))}</p><p>{pack(s, n)["time"]}</p></a></li>' for s, n in START)
    steps = ''.join(f'<li><h3>{n}</h3><p>{t}</p></li>' for n, t in STEPS)
    body = f'''{HEADER}
<main id="main">
<div class="rail"><div class="rail__stage"><div class="rail__track">
  <section class="pn pn--s" id="s" aria-labelledby="s-t">
    {letter('s')}
    <div class="pn__txt"><h1 id="s-t">Your Brand, Website, Data and AI. Built by One Team.</h1>
    <p>Clear scope, fixed price and proven work from specialists, ready for your team on day one.</p>
    <p class="acts"><a class="btn" href="../contact#brief">Get a quote</a><a class="lnk" href="#r">See prices</a></p></div>
  </section>
  <section class="pn pn--o" id="o" aria-labelledby="o-t">
    <div class="shots" aria-hidden="true">{shots}</div>
    {letter('o')}
    <div class="pn__txt"><h2 id="o-t">Work</h2><ol class="works" role="list">{works}</ol></div>
  </section>
  <section class="pn pn--l" id="l" aria-labelledby="l-t">
    {letter('l')}
    <div class="pn__txt"><h2 id="l-t">What We Do</h2><ul class="svc" role="list">{svc}</ul></div>
  </section>
  <section class="pn pn--e" id="e" aria-labelledby="e-t">
    {letter('e')}
    <div class="pn__txt"><h2 id="e-t">Who We Work With</h2><div class="whos">{who}</div></div>
  </section>
  <section class="pn pn--r" id="r" aria-labelledby="r-t">
    {letter('r')}
    <div class="pn__txt"><h2 id="r-t">Popular Starting Points</h2><ul class="starts" role="list">{st}</ul><p class="note">Starting prices, before tax. A written quote confirms the final price.</p></div>
  </section>
  <section class="pn pn--t" id="t" aria-labelledby="t-t">
    <div class="tbox">{letter('t')}<i class="bar" aria-hidden="true"></i></div>
    <div class="pn__txt"><h2 id="t-t">How We Work</h2><ol class="steps" role="list">{steps}</ol></div>
  </section>
  <section class="pn pn--i" id="i" aria-labelledby="i-t">
    {letter('i')}{letter('c')}<i class="pop" aria-hidden="true"></i>
    <div class="pn__txt"><p class="ask">Tell us what you need.</p><h2 id="i-t"><a href="../contact#brief">Get a Quote <i aria-hidden="true">→</i></a></h2>
    <p>We reply with a fixed scope and competitive price in less than 24 hours.</p></div>
  </section>
</div></div></div>
</main>
<nav class="spell" aria-label="Sections">{nav}</nav>
{FOOTER.replace('class="foot"', 'class="foot" id="c"')}'''
    page('letters', 'Direction: Big Letters | Solertic', 'letters.css', 'letters.js', body, ground='#a9d9ff')

# ------------------------------------------------------------------ 2. Live Quote
PROOF = {'business': {'brand': ['kebabco-brand/15', 'zaytoun-brand/25', 'purplebird-brand/02'], 'web': ['zaytoun-brand/23', 'purplebird-brand/09', 'kebabco-brand/23'],
                      'data': ['ohw-dashboard/04', 'ohw-dashboard/08', 'ohw-dashboard/02'], 'ai': ['snapsolutions-platform/08', 'snapsolutions-platform/01', 'ohw-dashboard/04']},
         'development': {'brand': ['ipas-booklet/02', 'ohw-brand/01', 'adroit-templates/04'], 'web': ['cei-brand/06', 'snapsolutions-platform/08', 'cei-brand/08'],
                         'data': ['ohw-dashboard/02', 'ohw-dashboard/04', 'ohw-dashboard/05'], 'ai': ['snapsolutions-platform/01', 'ohw-dashboard/04', 'snapsolutions-platform/08']}}
def quote():
    who = {'business': 'a business or public agency', 'development': 'a development organization'}
    need = {'brand': 'a brand', 'web': 'a website', 'data': 'a dashboard', 'ai': 'help with AI'}
    opt = lambda d, on: ''.join(f'<option value="{k}"{" selected" if k == on else ""}>{v}</option>' for k, v in d.items())
    rows = ''
    for side, label in (('business', 'Businesses and Government'), ('development', 'International Development')):
        rows += f'<div class="idx__grp"><h3>{label}</h3><ul role="list">' + ''.join(
            f'<li><button type="button" data-p="{i}"><b>{E(p["name"])}</b><span>{p["time"]}</span><span class="amt">{money(p)}</span></button></li>' for i, p in enumerate(PACK) if p['side'] == side) + '</ul></div>'
    steps = ''.join(f'<li><h3>{n}</h3><p>{t}</p></li>' for n, t in STEPS)
    why = ''.join(f'<li><h3>{n}</h3><p>{t}</p></li>' for n, t in WHY)
    names = {s: n for s, n, _, _ in WORK} | {'ohw-brand': 'OHW'}
    p0 = pack('business', 'Starter Website + Care')
    data = {'packs': PACK, 'proof': PROOF, 'names': names}
    body = f'''{HEADER}
<main id="main">
<div class="desk">
  <div class="desk__left">
    <section class="ask" aria-labelledby="ask-t">
      <h1 id="ask-t">Your Brand, Website, Data and AI. Built by One Team.</h1>
      <form class="say" onsubmit="return false">
        <p>We are <span class="pick"><b data-for="who">a business or public agency</b><select id="who" aria-label="Who you are">{opt(who, 'business')}</select></span> and we need <span class="pick"><b data-for="need">a website</b><select id="need" aria-label="What you need">{opt(need, 'web')}</select></span>.</p>
      </form>
      <div class="two" role="group" aria-label="Packages that fit" id="two"></div>
    </section>
    <section class="proof" aria-labelledby="proof-t"><h2 id="proof-t">Work Like This</h2><div class="proof__g" id="proof"></div></section>
    <section class="run" aria-labelledby="run-t"><h2 id="run-t">What Happens Next</h2><ol role="list">{steps}</ol></section>
  </div>
  <aside class="sheet" aria-label="Your quote" aria-live="polite">
    <div class="sheet__in">
      <p class="sheet__top"><svg viewBox="0 0 3310 702" aria-hidden="true"><use href="../img/brand.svg#wordmark"/></svg><span class="cur" role="group" aria-label="Currency"><button type="button" data-cur="cad" aria-pressed="true">CAD</button><button type="button" data-cur="usd" aria-pressed="false">USD</button></span></p>
      <div id="sheet"><h2 class="sheet__name">{E(p0['name'])}</h2><p class="sheet__lead">{E(p0['lead'])}</p></div>
      <div class="sheet__sum"><p class="sheet__price" id="price">{money(p0)}</p><p class="sheet__time" id="time">{p0['time']}</p></div>
      <div class="cal" id="cal" aria-hidden="true"></div>
      <p class="sheet__note" id="note">Starting price, before tax. A written quote confirms the final price.</p>
      <a class="btn sheet__go" id="go" href="{quote_link('business', p0['name'])}">Get this in writing</a>
    </div>
  </aside>
</div>
<section class="idx" aria-labelledby="idx-t"><h2 id="idx-t">Every Package, Every Price</h2><p class="idx__p">Pick any line and the quote above rewrites itself.</p><div class="idx__c">{rows}</div></section>
<section class="why" aria-labelledby="why-t"><h2 id="why-t">Why Solertic</h2><ul role="list">{why}</ul></section>
<section class="end"><p>Tell us what you need.</p><h2><a href="../contact#brief">Get a Quote <i aria-hidden="true">→</i></a></h2><p class="end__s">We reply with a fixed scope and competitive price in less than 24 hours.</p></section>
</main>
<div class="mini"><p><b></b><span></span></p><a class="btn" href="../contact#brief">Get this in writing</a></div>
{FOOTER}'''
    page('quote', 'Direction: Live Quote | Solertic', 'quote.css', 'quote.js', body, data, '#a9d9ff')

# ------------------------------------------------------------------ 3. Open Wall
WALL = {  # pictures on the wall, and the services each one shows
    'ohw-dashboard': [('04', 'data ai web'), ('02', 'data ai'), ('08', 'data'), ('05', 'data')],
    'kebabco-brand': [('21', 'web'), ('15', 'brand'), ('13', 'brand'), ('03', 'brand'), ('01', 'brand')],
    'zaytoun-brand': [('23', 'web'), ('25', 'brand'), ('08', 'brand'), ('24', 'web'), ('12', 'brand'), ('19', 'brand')],
    'snapsolutions-platform': [('08', 'web ai'), ('01', 'web ai'), ('03', 'brand'), ('06', 'brand')],
    'purplebird-brand': [('09', 'web'), ('08', 'web'), ('10', 'web'), ('02', 'brand')],
    'cei-brand': [('06', 'web'), ('08', 'brand web'), ('01', 'brand'), ('07', 'brand')],
    'adroit-templates': [('03', 'brand'), ('04', 'brand')],
    'ohw-brand': [('01', 'brand'), ('03', 'brand')],
    'ipas-booklet': [('02', 'brand data'), ('01', 'brand'), ('06', 'brand data')]}
def wall():
    from PIL import Image
    tiles = []
    order = list(WALL)
    for k in range(6):
        for s in order:
            if k < len(WALL[s]):
                n, tags = WALL[s][k]
                w, h = Image.open(f'img/reel/{s}/{n}.webp').size
                tiles.append({'s': s, 'n': n, 't': tags.split(), 'r': round(h / w, 4)})
    info = {s: {'title': projects[s]['title'], 'what': projects[s]['descriptor'], 'idea': projects[s]['idea_line'],
                'kind': ', '.join(projects[s]['discipline'])} for s in WALL}
    svc = ''.join(f'<li><a href="../business/#{re.sub("[^a-z]+", "-", n.lower())}"><h3>{n}</h3><p>{t}</p>{pic(p, "", "(max-width: 900px) 100vw, 420px")}</a></li>'
                  for n, t, p in zip(LINES, SHORT, ['zaytoun-brand/12', 'purplebird-brand/09', 'ohw-dashboard/02', 'snapsolutions-platform/01']))
    who = ''.join(f'<a class="half half--{s}" href="../{s}/">{letter(l)}<h3>{n}</h3><p>{t}</p><span>{g} <i aria-hidden="true">→</i></span></a>' for (s, n, t, g), l in zip(WHO, 'sr'))
    st = ''.join(f'<li><a href="{quote_link(s, n)}"><h3>{E(n)}</h3><span>{pack(s, n)["time"]}</span><b>{money(pack(s, n))}</b></a></li>' for s, n in START)
    why = ''.join(f'<li><h3>{n}</h3><p>{t}</p></li>' for n, t in WHY)
    first = ''.join(f'<li><a href="../work/{s}">{pic(f"{s}/{n}", projects[s]["title"], "50vw")}</a></li>' for s, _, _, n in WORK)
    body = f'''{HEADER}
<main id="main">
<section class="open" aria-labelledby="open-t">
  <div class="open__stage">
    <div class="wall" id="wall"><ul class="wall__still" role="list">{first}</ul></div>
    <div class="open__txt"><h1 id="open-t">Your Brand, Website, Data and AI. Built by One Team.</h1>
      <p>Clear scope, fixed price and proven work from specialists, ready for your team on day one.</p>
      <p class="acts"><a class="btn btn--w" href="../contact#brief">Get a quote</a><a class="lnk" href="#start">See prices</a></p></div>
    <div class="flt" role="group" aria-label="Show work by service"><button type="button" data-f="" aria-pressed="true">All work</button><button type="button" data-f="brand" aria-pressed="false">Brand</button><button type="button" data-f="web" aria-pressed="false">Websites</button><button type="button" data-f="data" aria-pressed="false">Data</button><button type="button" data-f="ai" aria-pressed="false">AI</button></div>
    <p class="hint" aria-hidden="true">Drag to explore</p>
  </div>
</section>
<div class="over">
<section class="lines" aria-labelledby="lines-t"><h2 id="lines-t">What We Do</h2><ul role="list">{svc}</ul></section>
<section class="halves" aria-label="Who We Work With">{who}</section>
<section class="start" id="start" aria-labelledby="start-t"><h2 id="start-t">Popular Starting Points</h2><ul role="list">{st}</ul><p class="note">Starting prices, before tax. A written quote confirms the final price.</p></section>
<section class="why" aria-labelledby="why-t"><h2 id="why-t">Why Solertic</h2><ul role="list">{why}</ul></section>
<section class="end">{letter('i')}<div><p>Tell us what you need.</p><h2><a href="../contact#brief">Get a Quote <i aria-hidden="true">→</i></a></h2><p class="end__s">We reply with a fixed scope and competitive price in less than 24 hours.</p></div></section>
{FOOTER}
</div>
</main>
<dialog class="show" id="show" aria-labelledby="show-t"><div class="show__pic"><img alt=""></div><div class="show__txt"><h2 id="show-t"></h2><p class="show__what"></p><p class="show__idea"></p><a class="btn" href="#">Read the case study</a></div><button type="button" class="show__x" aria-label="Close">{icon('Cancel01Icon')}</button></dialog>'''
    page('wall', 'Direction: Open Wall | Solertic', 'wall.css', 'wall.js', body, {'tiles': tiles, 'info': info}, '#0b1f45')

def index():
    items = [('letters', 'Big Letters', 'The name is the page. Scroll and it travels sideways through seven giant letters, each holding one part of the story.'),
             ('quote', 'Live Quote', 'The page writes your quote. Say who you are and what you need, and the price, dates and contents fill in as you watch.'),
             ('wall', 'Open Wall', 'The work comes first. Drag a wall of projects in any direction, filter it by service and open any piece.')]
    li = ''.join(f'<li><a href="{s}"><img src="shots/{s}.webp" width="1440" height="900" alt="The {n} direction"><h2>{n}</h2><p>{t}</p></a></li>' for s, n, t in items)
    page('index', 'Three Landing Page Directions | Solertic', None, None, f'''<header class="top"><a class="logo" href="../" aria-label="Solertic, home"><svg viewBox="0 0 3310 702" aria-hidden="true"><use href="../img/brand.svg#wordmark"/></svg></a></header>
<main id="main" class="pickone"><h1>Three Landing Page Directions</h1><ul role="list">{li}</ul></main>''')

letters(); quote(); wall(); index()
print('built directions/: letters, quote, wall, index')
