#!/usr/bin/env python3
"""Builds work.html and work/<slug>.html from source/projects.json.

projects.json holds each case study's text, taken from the case-study docs in
Drive (Website Docs / Website Projects and Case Studies). Images live in
img/work/<slug>/. Edit the JSON (or the docs, then re-extract) and run:

    python3 source/build_work.py
"""
import urllib.parse
import json, os, re, html, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONS = json.load(open(os.path.join(ROOT, 'source', 'icons.json')))   # Hugeicons, see source/hugeicons.py
ARR_R, ARR_U, ARR_UR, CHEV = (ICONS[n] for n in ('ArrowRight02Icon', 'ArrowUp02Icon', 'ArrowUpRight01Icon', 'ArrowDown01Icon'))
# The pause and play signs of a film (Hugeicons, as on the homepage's rows).
PAUSE, PLAY = re.search(r'<button class="mx-works__pause".*?>(<svg.*?</svg>)(<svg.*?</svg>)</button>', open(os.path.join(ROOT, 'index.html')).read(), re.S).groups()
P = json.load(open(os.path.join(ROOT, 'source', 'projects.json')))
E = lambda s: html.escape(s, quote=True)

# Work page order, in rows: one big, then two side by side, again and again.
# Review Q5: the brief's Work page order: Tier A first, Tier B three across at the end.
ORDER = ['ohw-dashboard', 'kebabco-brand',
         'zaytoun-brand', 'snapsolutions-platform',
         'purplebird-brand', 'cei-brand',
         'adroit-templates', 'ohw-brand', 'ipas-booklet']
KIND = {'ohw-dashboard': 'feature', 'kebabco-brand': 'feature', 'zaytoun-brand': 'pair', 'snapsolutions-platform': 'pair',
        'purplebird-brand': 'feature', 'cei-brand': 'feature', 'adroit-templates': 'third', 'ohw-brand': 'third', 'ipas-booklet': 'third'}
BY = {p['slug']: p for p in P}

# Alt text per image, from what each picture shows.
ALT = {
  'ipas-booklet': {'ch02_06': 'Chapter 3 of the booklet, open flat: the chapter opener beside a page with a before and after table and two quotes', 'cover2': 'A stack of printed Ipas Ethiopia booklets', 'ch02_05': 'The Ipas Ethiopia booklet open on a study page, seen up close', 'ch03_02': 'A quote from the booklet, seen up close',
    'cover': 'The Ipas Ethiopia booklet open on a spread', 'ch01_01': 'The booklet front cover', 'ch02_01': 'A study spread, one page per chapter', 'ch02_02': 'A second study spread', 'ch02_03': 'The booklet open on a study spread', 'ch02_04': 'A study spread, close up', 'ch03_01': 'A chapter divider pairing women\'s voices with the findings'},
  'cei-brand': {'ch04_03': 'The CEI website scrolling on a laptop', 'cover2': 'Printed CEI company profiles in a stack', 'ch01_01': 'The CEI symbol in raised color, seen up close', 'ch01_02': 'The figures of the CEI symbol coming together',
    'cover': 'The CEI Impact identity', 'ch02_01': 'The CEI brand guidelines book', 'ch03_01': 'A CEI office poster', 'ch03_02': 'The CEI company profile', 'ch03_03': 'CEI business cards', 'ch03_04': 'CEI staff ID badges', 'ch04_01': 'The CEI website on desktop', 'ch04_02': 'The CEI website on a phone beside social posts'},
  'adroit-templates': {'cover2': 'Adroit booklets in a stack', 'ch03_04': 'Adroit business cards, seen up close', 'ch04_02': 'Adroit social media posts laid out side by side',
    'cover': 'Adroit Associates stationery', 'ch01_01': 'Adroit document templates', 'ch01_02': 'An Adroit certificate template', 'ch02_01': 'An Adroit proposal with visuals', 'ch02_02': 'Proposal pages with workflow diagrams', 'ch03_01': 'An Adroit roll-up banner', 'ch03_02': 'An Adroit table tent for a conference', 'ch03_03': 'An Adroit flyer held in hand', 'ch04_01': 'Adroit social media posts'},
  'kebabco-brand': {'cover2': 'Kebab & Co takeaway boxes, stacked', 'ch01_02': 'The skewer E of the Kebab & Co logo, seen up close', 'ch01_03': 'The plate O of the Kebab & Co logo, seen up close', 'ch02_05': 'Kebab & Co menu prints, seen up close', 'ch03_13': 'A Kebab & Co takeaway box, seen up close', 'ch04_10': 'The Kebab & Co website scrolling on a laptop', 'ch04_11': 'The Kebab & Co website on rows of phones',
    'cover': 'Kebab & Co posters on a street wall', 'ch01_01': 'The Kebab & Co sign', 'ch02_01': 'The Kebab & Co tri-fold menu', 'ch02_02': 'Kebab & Co menu boards', 'ch02_03': 'Two Kebab & Co flyers', 'ch02_04': 'A Kebab & Co activity placemat for children', 'ch03_01': 'A Kebab & Co roll-up banner', 'ch03_02': 'A Kebab & Co mug', 'ch03_03': 'Kebab & Co staff ID badges', 'ch03_04': 'Kebab & Co cups', 'ch03_05': 'A Kebab & Co cap', 'ch03_06': 'A Kebab & Co hexagon takeaway box', 'ch03_07': 'Kebab & Co business cards', 'ch03_12': 'The Kebab & Co catering van wrap', 'ch03_09': 'A Kebab & Co poster in a subway station', 'ch03_10': 'A Kebab & Co poster on a train platform', 'ch03_11': 'Kebab & Co hexagon takeaway boxes in red, orange, teal and white',
    'ch04_02': 'The Kebab & Co home page', 'ch04_03': 'Popular dishes on the Kebab & Co website', 'ch04_04': 'The menu page of the Kebab & Co website', 'ch04_05': 'The Kebab & Co website on two phones', 'ch04_06': 'The Kebab & Co website on a laptop, unrolled',
    'ch04_07': 'Kaka Kebab, the AI assistant on the Kebab & Co website, on a laptop', 'ch04_08': 'Kaka Kebab suggesting dishes on a phone', 'ch04_09': 'The Kaka Kebab chat with dishes and an order button'},
  'zaytoun-brand': {'ch04_04': 'The Zaytoun online store scrolling on a laptop', 'cover2': 'The seven Zaytoun dried fruit pouches in a row', 'ch01_08': 'The Zaytoun olive icon in raised color', 'ch03_10': 'Moving along the row of Zaytoun pouches', 'ch03_11': 'A Zaytoun pistachio pouch, seen up close',
    'cover': 'Zaytoun store signage', 'ch01_01': 'Zaytoun business cards', 'ch01_02': 'Zaytoun letterhead and cards', 'ch01_03': 'Zaytoun staff badges', 'ch01_04': 'A Zaytoun staff name badge', 'ch01_05': 'A Zaytoun name badge with the wordmark', 'ch01_06': 'A Zaytoun mug', 'ch01_07': 'A Zaytoun pen', 'ch02_01': 'The Zaytoun storefront', 'ch02_02': 'A Zaytoun bus shelter poster', 'ch02_03': 'A Zaytoun staff cap', 'ch02_04': 'A Zaytoun staff polo', 'ch02_05': 'The Zaytoun sign on the building', 'ch03_01': 'A Zaytoun almonds pouch', 'ch03_02': 'A Zaytoun chickpeas pouch', 'ch03_03': 'A Zaytoun black mulberries pouch', 'ch03_04': 'A Zaytoun dried apricot pouch', 'ch03_05': 'A Zaytoun dried figs pouch', 'ch03_06': 'A Zaytoun green raisins pouch', 'ch03_07': 'A Zaytoun pistachio pouch', 'ch03_08': 'Zaytoun thank-you stickers', 'ch03_09': 'A Zaytoun tote bag', 'ch04_01': 'A Zaytoun social media post', 'ch04_02': 'The Zaytoun online store on a laptop', 'ch04_03': 'The Zaytoun online store on a phone'},
  'ohw-dashboard': {'ch03_06': 'The multi-select analysis screen: filters, a bar chart of responses by district and the table under it', 'cover2': 'The multi-select analysis screen of the dashboard, its parts lifted into layers', 'ch01_01': 'A form in the dashboard, seen up close', 'ch03_04': 'The bars of a multi-select analysis filling in, on a laptop', 'ch03_05': 'The chart of a multi-select analysis, seen up close',
    'cover': 'The dashboard branding settings on a laptop', 'ch02_01': 'User management on a laptop', 'ch03_01': 'The Monitoring and Evaluation home screen', 'ch03_02': 'Adding a user, on a laptop', 'ch03_03': 'Multi-select analysis with a chart and table', 'ch04_01': 'The dashboard sign-in screen on a tablet', 'ch04_03': 'Creating a user with a role', 'ch04_04': 'User management on a laptop, side view'},
  'purplebird-brand': {'cover2': 'The PurpleBird website on rows of phones', 'ch01_02': 'The bird above the i in the PurpleBird logo, seen up close', 'ch02_04': 'A stack of PurpleBird business cards', 'ch03_05': 'The PurpleBird website on a laptop', 'ch03_06': 'The PurpleBird website scrolling on a laptop',
    'cover': 'The PurpleBird website on a tablet', 'ch01_01': 'The PurpleBird logo on a purple tile', 'ch02_01': 'PurpleBird stationery', 'ch02_02': 'PurpleBird letterhead and cards', 'ch02_03': 'PurpleBird business cards', 'ch03_03': 'The PurpleBird website on phones', 'ch03_04': 'The PurpleBird services on a laptop'},
  'ohw-brand': {'cover2': 'OHW brand guidelines in a stack, with business cards', 'ch01_02': 'The OHW logo on a stack of business cards, seen up close', 'ch04_06': 'OHW social media posts laid out side by side',
    'cover': 'The OHW brand guideline booklet', 'ch01_01': 'The guideline spread on mission and values', 'ch02_01': 'The guideline spread on gradient colors', 'ch03_01': 'The guideline page on photography', 'ch04_01': 'An OHW business card', 'ch04_02': 'OHW letterhead', 'ch04_03': 'An OHW pen', 'ch04_04': 'An OHW roll-up banner', 'ch04_05': 'OHW social media posts'},
  'snapsolutions-platform': {'ch02_01': 'The SnapSolutions website scrolling on a laptop', 'cover2': 'The SnapSolutions home page on a laptop', 'ch01_01': 'The SnapSolutions icon in raised color', 'ch04_07': 'SnapSolutions MEL brochures in a stack',
    'cover': 'The SnapSolutions platform on a laptop', 'ch03_01': 'The three buying routes on phones', 'ch04_01': 'A SnapSolutions brochure', 'ch04_02': 'SnapSolutions brochures, open', 'ch04_03': 'A SnapSolutions brochure, detail', 'ch04_04': 'A SnapSolutions brochure spread', 'ch04_05': 'The SnapSolutions MEL brochure cover', 'ch04_06': 'A SnapSolutions services post'},
}
# The picture at the top of a case study, and of its place on the Work page.
COVER = 'cover2'
# The pictures each chapter leads with, in order: the first is the large one. The chapter's others follow. A picture with
# a film beside it (<picture>.mp4, made with source/studio) is shown as that film.
LEADS_WITH = {
    'ohw-dashboard': {1: ['ch01_01'], 3: ['ch03_06', 'cover2', 'ch03_05'], 4: ['cover']},
    'kebabco-brand': {1: ['ch01_02', 'ch01_03'], 2: ['ch02_05'], 3: ['cover2', 'cover', 'ch03_13'], 4: ['ch04_11'], 5: ['ch04_07', 'ch04_08', 'ch04_09']},
    'zaytoun-brand': {1: ['ch01_08'], 2: ['cover'], 3: ['cover2', 'ch03_11'], 4: ['ch04_02']},
    'snapsolutions-platform': {1: ['ch01_01'], 2: ['cover2', 'cover'], 4: ['ch04_07']},
    'purplebird-brand': {1: ['ch01_02'], 2: ['ch02_04'], 3: ['cover2', 'ch03_05', 'cover']},
    'cei-brand': {1: ['ch01_01'], 3: ['cover2', 'cover']},
    'adroit-templates': {3: ['ch03_04', 'cover'], 4: ['ch04_02']},
    'ohw-brand': {1: ['ch01_02'], 4: ['ch04_06', 'cover']},
    'ipas-booklet': {1: ['ch01_01', 'cover'], 2: ['ch02_06', 'ch02_05'], 3: ['ch03_02']},
}
# A picture that another one on the page replaces: ch02_06 is the same spread, seen close enough to read.
LEAVE_OUT = {'ipas-booklet': ['ch02_02']}
# A project with films opens with them, in place of COVER (which then leads a chapter above): one full width, two side by side.
OPENS_WITH = {
    'ohw-dashboard': ['ch03_04'], 'kebabco-brand': ['ch04_10'], 'zaytoun-brand': ['ch03_10', 'ch04_04'],
    'snapsolutions-platform': ['ch02_01'], 'purplebird-brand': ['ch03_06'], 'cei-brand': ['ch01_02', 'ch04_03'],
}
# Review W1: case-study titles as "Client: Work Type | Solertic".
CASE_TITLE = {
    'ipas-booklet': 'Ipas Ethiopia: Research Booklet', 'cei-brand': 'CEI Impact: Brand and Website',
    'adroit-templates': 'Adroit Associates: Brand and Document Templates', 'kebabco-brand': 'Kebab & Co: Brand, Website and AI Assistant',
    'zaytoun-brand': 'Zaytoun International Market: Brand and Website', 'ohw-dashboard': 'OHW: MEAL Dashboard',
    'purplebird-brand': 'PurpleBird: Brand and Website', 'ohw-brand': 'OHW: Brand Identity',
    'snapsolutions-platform': 'SnapSolutions: Brand and Website',
}


def case_desc(p):
    """Review W1: 140 to 160 characters, made only from the case study's own words."""
    first = re.split(r'(?<=[.!?])\s', p['brief'].strip())[0]
    d = f"{p['descriptor']} {first}"
    if len(d) > 160:
        d = d[:157].rsplit(' ', 1)[0].rstrip(',;:') + '…'
    return d


# Review W6: the services a case study used, on the page for its audience, with a quote prefilled.
SERVICE_LINE = {'Brand': 'Brand and Design', 'Documents': 'Brand and Design', 'Website': 'Websites and Managed Care',
                'Dashboard': 'Data Systems and Dashboards', 'AI': 'AI Integration and Automation'}


def services_used(base, p):
    side = 'business' if p['sector'] == 'Small business' else 'development'
    lines = list(dict.fromkeys(SERVICE_LINE[d] for d in p['discipline'] if d in SERVICE_LINE))
    if not lines:
        return ''
    slug = lambda t: re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')
    items = ''.join(f'<li><a href="{base}{side}/#{slug(t)}">{E(t)}</a></li>' for t in lines)
    q = urllib.parse.quote(lines[0])
    # Review W6: in the Credits section, right under the credits, so the two read as one group.
    return f'''
    <div class="ed-wrap cs-row cs-row--services">
      <h2 class="cs-h2" id="services-title">Services used</h2>
      <div class="cs-services">
        <ul class="cs-services__list">{items}</ul>
        <a class="pg-btn" href="{base}quote.html?for={side}&amp;service={q}">Get a price for this</a>
      </div>
    </div>'''


# Review W8: the Solertic lead for each kind of work in a project, from the team on the About page.
LEADS = [('Brand', 'Brand lead', 'Basit Dehqanmal'), ('Documents', 'Brand lead', 'Basit Dehqanmal'),
         ('Website', 'Website lead', 'Sami Nazari'), ('Dashboard', 'Data lead', 'Mirwais Farahi')]


def lead_credits(p):
    rows = []
    for disc, label, name in LEADS:
        if disc in p['discipline'] and (label, name) not in rows:
            rows.append((label, name))
    return rows


# Credits rows that are internal notes rather than credits.
DROP_CREDIT = re.compile(r'(?i)stock|derived from client|in charge of|developed by solertic|screenshots of')

def dims(path):
    from PIL import Image
    with Image.open(path) as im:
        return im.size

def short_year(y):
    ys = re.findall(r'(20\d\d)', y)
    if 'present' in y: return f'{ys[0]} to now'
    return ys[0] if len(set(ys)) == 1 else f'{ys[0]} to {ys[-1]}'

def kinds(p):
    *most, last = p['discipline']
    return f"{', '.join(most)} and {last}" if most else last

def sector(p):
    s = dict(p['facts']).get('Sector', '')
    return re.sub(r'\s*\(.*\)', '', s)

CUR = ' aria-current="page"'
# The main menu, shared by every page (index.html, about.html and contact.html carry
# the same links by hand). The two audience links carry data-side, so the side a
# visitor chose is marked (js/site.js); "Request a quote" is the one button.
NAV = [('about.html', 'About', ''), ('work.html', 'Work', ''), ('business/', 'Businesses and Government', 'business'),
       ('development/', 'International Development', 'development')]
def nav_html(base, current):
    links = ''.join(f'<a href="{base}{h}"{CUR if t == current else ""}{f' data-side="{sd}"' if sd else ''}>{t}</a>' for h, t, sd in NAV)
    return links + f'<a class="ed-nav__cta" href="{base}contact.html#brief">Request a Quote</a>'

def header(base, current):
    return f'''<header class="ed-header">
  <a class="ed-mark" href="{base}./" aria-label="Solertic, home">
    <svg viewBox="0 0 3310 702" aria-hidden="true"><use href="{base}img/brand.svg#wordmark"/></svg>
  </a>
  <nav class="ed-nav" aria-label="Main">
    {nav_html(base, current)}
  </nav>
</header>'''

def footer(base):
    return f'''<footer class="ed-footer ft" data-tone="black">
  <div class="ft__row">
    <p class="ft__line">Solertic. Your brand, website, data and AI, built by one team. Serving Canada, the United States and international development organizations.</p>
    <p class="ft__addr">100 King Street West, Suite 5700, Toronto, ON M5X 1C7, Canada.</p>
    <p class="ft__copy">© Solertic</p>
    <nav class="ft__nav" aria-label="Footer">
      <a href="{base}about.html">About</a><a href="{base}work.html">Work</a><a href="{base}business/">Businesses and Government</a><a href="{base}development/">International Development</a><a href="{base}./#services">Services</a><a href="{base}insights.html">Insights</a><a href="{base}contact.html">Contact</a>
    </nav>
    <p class="ft__more"><a href="mailto:hello@solertic.com">hello@solertic.com</a></p>
    <a class="ft__end" href="#main">Back to top <span aria-hidden="true">{ARR_U}</span></a>
  </div>
  <div class="ed-footer__mark ft__mark" data-tone="black" data-dot="logo">
    <svg viewBox="0 0 3310 702" role="img" aria-label="Solertic"><use href="{base}img/brand.svg#wordmark"/></svg>
  </div>
</footer>'''

def head(base, title, desc, image, extra_js=''):
    return f'''<!doctype html>
<html lang="en" class="no-js pg">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="{base}{image}">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="{base}img/logomark.svg" type="image/svg+xml">
<link rel="preload" href="{base}fonts/AlloSharp.v2.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{base}css/tokens.css">
<link rel="stylesheet" href="{base}css/base.css">
<link rel="stylesheet" href="{base}css/editorial.css">
<link rel="stylesheet" href="{base}css/mix.css">
<link rel="stylesheet" href="{base}css/pages.css">
<link rel="stylesheet" href="{base}css/work.css">
<script src="{base}js/site.js" defer></script>
<script src="{base}js/page.js" defer></script>{extra_js}
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
'''

def img(base, slug, key, cls='', sizes='100vw', eager=False):
    path = f'img/work/{slug}/{slug}_{key}.jpg'
    w, h = dims(os.path.join(ROOT, path))
    alt = ALT.get(slug, {}).get(key, '')
    load = 'eager' if eager else 'lazy'
    webp = path[:-4] + '.webp'
    small = path[:-4] + '-1000.webp'
    srcset = f' srcset="{base}{small} 1000w, {base}{webp} {w}w" sizes="{sizes}"' if key != 'card2' and w > 1000 and os.path.exists(os.path.join(ROOT, small)) else ''
    prio = ' fetchpriority="high"' if eager else ''
    return f'<img src="{base}{webp}"{srcset} alt="{E(alt)}" width="{w}" height="{h}" loading="{load}"{prio} decoding="async"{(' class="' + cls + '"') if cls else ""}>', w, h

# ---------------------------------------------------------------------------------- case pages
def show(base, slug, key, sizes='100vw', eager=False):
    """A picture, or the film beside it: silent, in a loop, playing only while in view, with a pause button (js/page.js)."""
    tag, w, h = img(base, slug, key, sizes=sizes, eager=eager)
    film = f'img/work/{slug}/{slug}_{key}.mp4'
    if not os.path.exists(os.path.join(ROOT, film)): return tag, w, h
    return (f'{tag}<video data-film="{base}{film}" width="{w}" height="{h}" muted loop playsinline preload="none" aria-hidden="true" tabindex="-1"></video>'
            f'<button class="cs-film__btn" type="button" aria-label="Pause the film" hidden>{PAUSE}{PLAY}</button>'), w, h


def chapter_media(base, slug, keys):
    """First picture full width; the rest in pairs or threes. A lone last picture fills its row (css/work.css)."""
    if not keys: return ''
    out = []
    first, rest = keys[0], keys[1:]
    tag, w, h = show(base, slug, first)
    portrait = h > w
    out.append(f'<figure class="cs-fig {"cs-fig--portrait" if portrait else "cs-fig--wide"}" data-reveal>{tag}</figure>')
    if rest:
        # Three across when the count splits into threes or leaves one over, else two across;
        # a lone last picture then fills its row (css/work.css).
        n = len(rest)
        cols = 1 if n == 1 else 3 if n % 3 in (0, 1) else 2
        figs = ''.join(f'<figure class="cs-fig" data-reveal>{show(base, slug, k, sizes="(max-width: 760px) 100vw, 50vw")[0]}</figure>' for k in rest)
        out.append(f'<div class="cs-grid cs-grid--{cols}">{figs}</div>')
    return '\n        '.join(out)

def facts_html(p):
    rows = []
    for lab, val in p['facts']:
        if lab == 'Live link':
            if re.match(r'^[a-z0-9.-]+\.[a-z]{2,}$', val):
                val_html = f'<a href="https://{E(val)}" target="_blank" rel="noopener">{E(val)} <span aria-hidden="true">{ARR_UR}</span></a>'
            else:
                lab, val_html = 'Access', E(re.sub(r'\s*\(.*\)', '', val))
        else:
            val_html = E(val)
        wide = ' class="cs-facts__wide"' if lab == 'Scope' else ''
        rows.append(f'<div{wide} data-draw><dt>{E(lab)}</dt><dd>{val_html}</dd></div>')
    return '\n          '.join(rows)

def case_page(p, nxt):
    base = '../'
    slug = p['slug']
    keys = [os.path.splitext(f)[0].split('_', 1)[1] for f in sorted(os.listdir(os.path.join(ROOT, 'img/work', slug))) if f.endswith('.jpg')]
    opens = OPENS_WITH.get(slug, [COVER])
    kind, sizes = ('cs-fig--hero', '100vw') if len(opens) == 1 else ('', '(max-width: 760px) 100vw, 50vw')
    hero = ''.join(f'<figure class="cs-fig {kind}" data-reveal>{show(base, slug, k, sizes=sizes, eager=True)[0]}</figure>' for k in opens)
    if len(opens) > 1: hero = f'<div class="cs-pair">{hero}</div>'
    chapters = []
    for c in p['chapters']:
        lead = LEADS_WITH.get(slug, {}).get(c['n'], [])
        used = sum(LEADS_WITH.get(slug, {}).values(), []) + LEAVE_OUT.get(slug, [])  # a picture that leads a chapter is shown only there
        ck = lead + [k for k in keys if k.startswith(f"ch0{c['n']}_") and k not in used and k not in opens]
        media = chapter_media(base, slug, ck)
        chapters.append(f'''
      <article class="cs-chapter" aria-labelledby="ch{c['n']}-title">
        <div class="cs-row">
          <h3 id="ch{c['n']}-title"><small><i class="sq" data-dot aria-hidden="true"></i>0{c['n']}</small>{E(c['title'])}</h3>
          <p>{E(c['text'])}</p>
        </div>
        {media}
      </article>''')
    credits = lead_credits(p) + [(l, v) for l, v in p['credits'] if not DROP_CREDIT.search(v)]
    credits_html = ''.join(f'<div><dt>{E(l)}</dt><dd>{E(v)}</dd></div>' for l, v in credits)
    labels = ' · '.join([sector(p), kinds(p), short_year(dict(p['facts'])['Year'])])
    nk = f'img/work/{nxt["slug"]}/{nxt["slug"]}_card2.jpg'
    nw, nh = dims(os.path.join(ROOT, nk))
    title = f"{p['title']}: {p['descriptor'].rstrip('.')}"
    return head(base, f"{CASE_TITLE.get(slug, p['title'])} | Solertic", case_desc(p), f'img/work/{slug}/{slug}_card2.jpg') + header(base, 'Work') + f'''

<main id="main">
  <section class="pg-hero cs-hero" data-tone="light" aria-labelledby="page-title">
    <div class="ed-wrap">
      <h1 class="pg-title cs-title" id="page-title">{E(p['title'])}<span class="mx-stop" data-dot data-dot-at="0.42"></span></h1>
      <div class="cs-hero__foot">
        <p class="cs-lead">{E(p['descriptor'])}</p>
        <p class="cs-labels">{E(labels)}</p>
      </div>
    </div>
  </section>

  <section class="cs-cover" data-tone="light" aria-label="Cover">
    <div class="ed-wrap">{hero}</div>
  </section>

  <section class="ed-section cs-facts-sec" data-tone="light" aria-labelledby="facts-title">
    <div class="ed-wrap">
      <h2 class="visually-hidden" id="facts-title">Project facts</h2>
      <dl class="cs-facts">
          {facts_html(p)}
      </dl>
    </div>
  </section>

  <section class="ed-section pg-tight" data-tone="light" aria-labelledby="brief-title">
    <div class="ed-wrap cs-row">
      <h2 class="cs-h2" id="brief-title">The brief</h2>
      <p class="cs-body">{E(p['brief'])}</p>
    </div>
  </section>

  <section class="ed-section cs-idea" data-tone="light" aria-labelledby="idea-title">
    <div class="ed-wrap">
      <h2 class="visually-hidden" id="idea-title">The idea</h2>
      <p class="ed-statement cs-statement" data-scrub>{E(p['idea_line'])}</p>
      <div class="cs-row cs-row--after">
        <span aria-hidden="true"></span>
        <p class="cs-body">{E(p['idea_text'])}</p>
      </div>
    </div>
  </section>

  <section class="ed-section cs-chapters" data-tone="light" aria-labelledby="work-title">
    <div class="ed-wrap">
      <h2 class="pg-h2" id="work-title">The work<span class="mx-stop" data-dot></span></h2>{''.join(chapters)}
    </div>
  </section>

  <section class="ed-section pg-tight" data-tone="light" aria-labelledby="how-title">
    <div class="ed-wrap cs-row">
      <h2 class="cs-h2" id="how-title">How we built it</h2>
      <p class="cs-body">{E(p['how'])}</p>
    </div>
  </section>

  <section class="ed-section cs-outcome" data-tone="dark" aria-labelledby="outcome-title">
    <div class="ed-wrap">
      <h2 class="cs-h2" id="outcome-title">Outcome<span class="mx-stop" data-dot></span></h2>
      <p class="cs-outcome__text" data-scrub>{E(p['outcome'])}</p>
    </div>
  </section>

  <section class="ed-section" data-tone="light" aria-labelledby="credits-title">
    <div class="ed-wrap cs-row">
      <h2 class="cs-h2" id="credits-title">Credits</h2>
      <dl class="cs-credits">{credits_html}</dl>
    </div>{services_used(base, p)}
  </section>

  <section class="cs-next" data-tone="light" aria-labelledby="next-title">
    <div class="ed-wrap">
      <a class="cs-next__link" href="{nxt['slug']}.html">
        <span class="cs-next__label" id="next-title">Next project</span>
        <span class="cs-next__name">{E(nxt['title'])} <span aria-hidden="true">→</span></span>
        <span class="cs-next__img" aria-hidden="true"><img src="{base}{nk[:-4]}.webp" alt="" width="{nw}" height="{nh}" loading="lazy"></span>
      </a>
    </div>
  </section>

  <section class="pg-band" data-dot="section" data-tone="blue" aria-labelledby="band-title">
    <div class="ed-wrap">
      <h2 id="band-title">Tell us about your project<span class="mx-stop"></span></h2>
      <p>What you need, roughly when, and who it is for. A partner reads every brief and answers with questions or a time for an intake call.</p>
      <a class="pg-btn" href="{base}contact.html">Start a project <span aria-hidden="true">{ARR_R}</span></a>
    </div>
  </section>
</main>

{footer(base)}
</body>
</html>
'''

# ---------------------------------------------------------------------------------- work index
# The opening is two halves: on the left a sentence, "We [verb] [what] for [whom]", on the right a picture. The two menus choose the pictures, and the
# verb goes with what is chosen. Every picture is real work: what it shows, and the Sector fact of its case study, decide where it appears.
MAKES = [  # (key, verb, name)
    ('all', 'design and build', 'Everything'), ('brand', 'design', 'Brand Identities'), ('packaging', 'design', 'Packaging'), ('website', 'develop', 'Websites'),
    ('dashboard', 'build', 'Dashboards'), ('ai', 'integrate', 'AI Assistants'), ('documents', 'design', 'Reports and Documents'),
]
SECTORS = ['Food and hospitality', 'Retail and grocery', 'Health', 'Professional services', 'Humanitarian and development', 'Development consulting']
SLIDES = [  # (slug, picture, what it shows, part to keep in view on computers (a tall half), on phones (a wide strip)); the first START show for everything and everyone
    ('zaytoun-brand', 'cover2', 'packaging', '49% 50%', '50% 55%'),
    ('kebabco-brand', 'ch04_11', 'website', '45% 50%', '50% 50%'),
    ('ohw-dashboard', 'cover2', 'dashboard', '45% 50%', '50% 45%'),
    ('purplebird-brand', 'cover2', 'website', '50% 50%', '50% 50%'),
    ('ipas-booklet', 'cover2', 'documents', '68% 50%', '50% 60%'),
    ('cei-brand', 'ch04_03', 'website', '62% 50%', '50% 50%'),
    ('adroit-templates', 'ch03_04', 'brand', '45% 50%', '50% 50%'),
    ('kebabco-brand', 'cover2', 'packaging', '12% 50%', '50% 50%'),
    ('ohw-brand', 'ch01_02', 'brand', '45% 50%', '50% 40%'),
    ('snapsolutions-platform', 'cover2', 'website', '30% 50%', '50% 50%'),
    ('purplebird-brand', 'ch01_02', 'brand', '40% 50%', '50% 50%'),
    ('zaytoun-brand', 'ch04_04', 'website', '34% 50%', '50% 50%'),
    ('kebabco-brand', 'ch04_07', 'ai', '52% 50%', '50% 50%'),
    ('kebabco-brand', 'ch04_08', 'ai', '55% 50%', '50% 35%'),
    ('kebabco-brand', 'ch01_03', 'brand', '72% 50%', '50% 50%'),
    ('kebabco-brand', 'ch03_13', 'packaging', '50% 50%', '50% 50%'),
    ('zaytoun-brand', 'ch01_08', 'brand', '52% 50%', '50% 45%'),
    ('zaytoun-brand', 'ch03_11', 'packaging', '42% 50%', '50% 40%'),
    ('purplebird-brand', 'ch02_04', 'brand', '34% 50%', '50% 50%'),
    ('purplebird-brand', 'ch03_05', 'website', '50% 50%', '50% 50%'),
    ('cei-brand', 'ch01_01', 'brand', '55% 50%', '50% 50%'),
    ('cei-brand', 'cover2', 'documents', '72% 50%', '50% 55%'),
    ('ohw-dashboard', 'ch03_05', 'dashboard', '30% 50%', '50% 50%'),
    ('ohw-dashboard', 'ch03_04', 'dashboard', '45% 50%', '50% 45%'),
    ('ohw-brand', 'cover2', 'documents', '72% 50%', '50% 50%'),
    ('snapsolutions-platform', 'ch01_01', 'brand', '55% 50%', '50% 50%'),
    ('snapsolutions-platform', 'ch04_07', 'documents', '68% 50%', '50% 50%'),
    ('adroit-templates', 'cover2', 'documents', '75% 50%', '50% 50%'),
    ('ipas-booklet', 'ch02_05', 'documents', '35% 50%', '50% 55%'),
]
START = 12
SAYS = {'ai': 'Kaka Kebab, the AI assistant on the Kebab & Co website, helps guests choose.'}  # a line that fits better than the project's own
TYPES = [
    ('Website', [('purplebird-brand', 'cover2', '50% 50%'), ('zaytoun-brand', 'ch04_02', '50% 40%'), ('cei-brand', 'ch04_01', '50% 30%')]),
    ('Dashboard', [('ohw-dashboard', 'ch03_05', '50% 50%'), ('ohw-dashboard', 'ch04_01', '50% 45%'), ('ohw-dashboard', 'ch02_01', '40% 40%')]),
    ('Brand', [('kebabco-brand', 'ch01_03', '70% 55%'), ('cei-brand', 'ch01_01', '50% 50%'), ('ohw-brand', 'ch01_02', '50% 50%')]),
    ('Documents', [('ipas-booklet', 'cover2', '50% 60%'), ('adroit-templates', 'cover2', '50% 60%'), ('snapsolutions-platform', 'ch04_07', '50% 60%')]),
]
slugify = lambda t: re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')

def opening():
    """The sentence on the left and a picture on the right, then the project types (What We Make)."""
    assert {sector(p) for p in P} == set(SECTORS), 'a sector is missing from the opening of the Work page'
    assert {k for k, *_ in MAKES[1:]} == {x[2] for x in SLIDES}
    shot = lambda slug, key, pos: f'<img src="img/work/{slug}/{slug}_{key}-1000.webp" alt="" style="object-position: {pos}" decoding="async" loading="lazy">'
    go = '<span class="wk-go" aria-hidden="true">→</span>'
    title = lambda n: E(n.title().replace(' And ', ' and '))
    slides = ''
    for i, (slug, key, kind, pos, phone) in enumerate(SLIDES):
        f = f'img/work/{slug}/{slug}_{key}'; w, h = dims(f + '.webp')
        src = f'src="{f}-1000.webp" srcset="{f}-1000.webp 1000w, {f}.webp {w}w"' if i == 0 else f'data-src="{f}-1000.webp" data-srcset="{f}-1000.webp 1000w, {f}.webp {w}w"'
        line = E(SAYS.get(kind) or BY[slug]['descriptor'])
        slides += f"""
      <li class="wk-slide{' is-on' if i == 0 else ''}" data-kind="{kind}" data-sector="{slugify(sector(BY[slug]))}" data-name="{E(BY[slug]['title'])}" data-line="{line}"{' data-start' if i < START else ''}><a href="work/{slug}.html" tabindex="-1" aria-hidden="true" draggable="false"><img {src} sizes="(max-width: 760px) 100vw, max(50vw, 140svh)" width="{w}" height="{h}" alt="" style="--pos: {pos}; --phone: {phone}" decoding="async"{' fetchpriority="high"' if i == 0 else ''} draggable="false"></a></li>"""
        if i == 0: first = f'<a class="wk-cap" href="work/{slug}.html"><b>{E(BY[slug]["title"])}</b><span>{line}</span></a>'
    def menu(name, label, options):
        opts = ''.join(f'<li role="option" id="say-{name}-{k}" data-key="{k}"{f' data-verb="{v}"' if v else ''} aria-selected="{'true' if k == 'all' else 'false'}">{t}</li>' for k, v, t in options)
        return (f'<span class="wk-pick"><button type="button" class="wk-pick__btn" aria-haspopup="listbox" aria-expanded="false" aria-controls="say-{name}"><span class="sr-only">{label}: </span><span class="wk-word"><span></span><span class="wk-last"><span>{options[0][2]}</span>{CHEV}</span></span></button>'
                f'<ul class="wk-menu" role="listbox" id="say-{name}" aria-label="{label}" tabindex="-1" data-name="{name}" hidden>{opts}</ul></span>')
    rows = ''.join(f"""
      <li><a class="wk-kind" href="#select-work" data-kind="{t.lower()}"><span class="wk-kind__name"><span class="wk-name">{t}</span>{go}</span>{''.join(f'<span class="wk-kind__pic">{shot(*x)}</span>' for x in pics)}</a></li>""" for t, pics in TYPES)
    return f'''<section class="wk-open" data-tone="pale" aria-labelledby="page-title">
    <h1 class="sr-only" id="page-title">Our Work</h1>
    <div class="wk-left">
      <div class="wk-say"><p>We <span class="wk-verb">{MAKES[0][1]}</span></p>{menu('what', 'Type of work', MAKES)}<div class="wk-for"><span>for</span>{menu('who', 'Industry', [('all', '', 'Everyone')] + [(slugify(n), '', title(n)) for n in SECTORS])}</div></div>
      <div class="wk-foot">{first}
        <div class="wk-go2"><p class="wk-count" hidden><span>1</span>/<span>{START}</span></p><button type="button" aria-label="Previous picture"><span aria-hidden="true">←</span></button><button type="button" aria-label="Next picture"><span aria-hidden="true">→</span></button></div>
      </div>
    </div>
    <ul class="wk-slides" role="list">{slides}
    </ul>
    <p class="sr-only" aria-live="polite" data-said></p>
  </section>

  <section class="wk-make" data-tone="light" aria-labelledby="make-title">
    <h2 class="wk-h" id="make-title">What we make<span class="mx-stop" data-dot data-dot-at="page"></span></h2>
    <ul class="wk-kinds" role="list">{rows}
    </ul>
  </section>'''

def card(p, kind, base=''):
    slug = p['slug']
    key = COVER  # review Q5: the full picture fills every tile (the card copies sat inset in white)
    tag, _, _ = img(base, slug, key, sizes='(max-width: 760px) 100vw, 50vw')
    disc = ' '.join(d.lower().replace(' ', '-') for d in p['discipline'])
    labels = [sector(p), kinds(p), short_year(dict(p['facts'])['Year'])]
    return f'''
        <li class="wk-card wk-card--{kind}" data-disc="{disc}">
          <a href="work/{slug}.html">
            <figure class="wk-card__img" data-reveal>{tag}</figure>
            <h3 class="wk-card__title">{E(p['title'])}<span class="wk-card__arrow" aria-hidden="true">→</span></h3>
            <p class="wk-card__desc">{E(p['descriptor'])}</p>
            <p class="wk-card__labels"><i class="sq" data-dot aria-hidden="true"></i>{''.join(f'<span>{E(l)}</span>' for l in labels)}</p>
          </a>
        </li>'''

def work_page():
    cards = []
    for i, slug in enumerate(ORDER):
        # Every third card, from the first, is big across the page; the two after it share a row.
        kind = KIND[slug]
        cards.append(card(BY[slug], kind))
    filters = ['Brand', 'Website', 'Dashboard', 'Documents']
    chips = ''.join(f'<button type="button" class="wk-filter" data-filter="{f.lower().replace(" ", "-")}" aria-pressed="false">{f}</button>' for f in filters)
    return head('', 'Work: Solertic case studies', 'Brand identities, websites, apps and document systems Solertic has designed and built.', 'img/work/cei-brand/cei-brand_card2.jpg', '\n<script src="js/work.js" defer></script>').replace('class="no-js pg"', 'class="no-js pg pg-work"').replace('<script src="js/page.js" defer>', '<script src="js/paging.js" defer></script>\n<script src="js/page.js" defer>') + header('', 'Work') + f'''

<main id="main">
  {opening()}

  <section class="wk-select" id="select-work" data-free data-tone="light" aria-labelledby="select-title">
    <div class="ed-wrap">
      <h2 class="wk-h" id="select-title">Select work<span class="mx-stop" data-dot data-dot-at="page"></span></h2>
      <div class="cs-hero__foot">
        <p class="cs-lead">Brand identities, websites, apps and document systems, designed and built by the same team.</p>
        <div class="wk-filters" role="group" aria-label="Filter the projects">
          <button type="button" class="wk-filter" data-filter="all" aria-pressed="true">All</button>{chips}
        </div>
      </div>
    </div>
  </section>

  <section class="wk-list-sec" data-tone="light" aria-label="Projects">
    <div class="ed-wrap">
      <ul class="wk-list" role="list">{''.join(cards)}
      </ul>
      <p class="wk-count" aria-live="polite"></p>
    </div>
  </section>

  <section class="pg-band" data-dot="section" data-tone="blue" aria-labelledby="band-title">
    <div class="ed-wrap">
      <h2 id="band-title">Tell us about your project<span class="mx-stop"></span></h2>
      <p>What you need, roughly when, and who it is for. A partner reads every brief and answers with questions or a time for an intake call.</p>
      <a class="pg-btn" href="contact.html">Start a project <span aria-hidden="true">{ARR_R}</span></a>
    </div>
  </section>
</main>

{footer('')}
</body>
</html>
'''

if __name__ == '__main__':
  os.makedirs(os.path.join(ROOT, 'work'), exist_ok=True)
  open(os.path.join(ROOT, 'work.html'), 'w').write(work_page())
  for i, slug in enumerate(ORDER):
    nxt = BY[ORDER[(i + 1) % len(ORDER)]]
    open(os.path.join(ROOT, 'work', f'{slug}.html'), 'w').write(case_page(BY[slug], nxt))
  print('built work.html and', len(ORDER), 'case pages')
