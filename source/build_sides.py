#!/usr/bin/env python3
"""Builds the two audience pages, business/index.html and development/index.html.

The words come from the final website copy (Solertic Website Copy, December 15, 2026):
source/copy_sides.json, made by source/extract_copy.py from the .docx. Templates are left
out until there is a place to buy them.

Layout, top to bottom: a held opening (the headline, then the supporting line) beside a mosaic of
the work; who we work with, one panel each;
then, under a sticky menu, the service lines and the monthly plans as sheets: each slides up over the
last, which steps back and blurs (js/extras.js), and the dot stays out of the way while they move.
Inside a sheet: its title, text and mosaic, its packages and services as cards that turn over to show
what is in them. Then questions, and the price list, whose rows pop out in place to show more; the
dot waits small beside it, then fills the closing band.
Icons are Hugeicons (source/icons.json).
The mosaics use the reel's light copies (img/reel, made by source/build_reel.py, run it first). Run:

    python3 source/build_sides.py
"""
import glob, json, os, re, html
from urllib.parse import quote
from build_work import ROOT, ALT, head, header, footer

E = lambda s: html.escape(s or '', quote=True)
COPY = json.load(open(os.path.join(ROOT, 'source', 'copy_sides.json')))
REEL = {s['slug']: s for s in json.load(open(os.path.join(ROOT, 'img', 'reel', 'reel.json')))}
ICONS = json.load(open(os.path.join(ROOT, 'source', 'icons.json')))   # Hugeicons, see source/hugeicons.py
ic = lambda n: ICONS[n]
ARR_R, ARR_D, ARR_U, ARR_UR = (ICONS[n] for n in ('ArrowRight02Icon', 'ArrowDown02Icon', 'ArrowUp02Icon', 'ArrowUpRight01Icon'))  # Hugeicons
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', s.lower().replace('+', ' plus ')).strip('-')
dot = lambda s: (s or '').rstrip('.')
price = lambda s: dot(s).replace(', before tax', '')

PRICE_NOTE = 'Starting prices, before tax. A written quote confirms the final price.'
NOTES = {
  'Websites and Managed Care': 'We test against WCAG 2.1 Level AA and give you a dated report. This is a test record, not legal advice.',
  'AI Integration and Automation': 'A person reviews AI output before it reaches you. We do not put confidential data into public AI tools without written agreement.',
}
SHORT = {'Brand and Design': 'Brand', 'Websites and Managed Care': 'Websites', 'Data Systems and Dashboards': 'Data', 'AI Integration and Automation': 'AI'}
# The picture set beside each service line (sets in source/build_reel.py).
# Review B4: each service line shows work for the page's own audience (the brief's table).
# None = the AI diagram instead of project photos, until there is an AI case (review B5).
LINE_PICKS = {
  'business': {
    'Brand and Design': [('kebabco-brand', 'cover'), ('zaytoun-brand', 'cover'), ('purplebird-brand', 'ch02_01'),
                         ('kebabco-brand', 'ch02_02'), ('zaytoun-brand', 'ch02_05')],
    'Websites and Managed Care': [('kebabco-brand', 'ch04_01'), ('purplebird-brand', 'ch03_02'), ('zaytoun-brand', 'ch04_02'),
                                  ('purplebird-brand', 'ch03_01'), ('zaytoun-brand', 'ch04_03')],
    'Data Systems and Dashboards': [('ohw-dashboard', 'ch03_01'), ('ohw-dashboard', 'ch03_03'), ('ohw-dashboard', 'cover'),
                                    ('ohw-dashboard', 'ch04_01'), ('ohw-dashboard', 'ch02_01')],
    'AI Integration and Automation': None,
  },
  'development': {
    'Brand and Design': [('cei-brand', 'cover'), ('ohw-brand', 'ch01_01'), ('ipas-booklet', 'ch02_03'),
                         ('adroit-templates', 'ch01_01'), ('cei-brand', 'ch02_01')],
    'Websites and Managed Care': [('cei-brand', 'ch04_01'), ('snapsolutions-platform', 'cover'), ('cei-brand', 'ch04_02'),
                                  ('snapsolutions-platform', 'ch03_01'), ('snapsolutions-platform', 'ch04_06')],
    'Data Systems and Dashboards': [('ohw-dashboard', 'ch03_01'), ('ohw-dashboard', 'ch03_03'), ('ohw-dashboard', 'cover'),
                                    ('ohw-dashboard', 'ch04_01'), ('ohw-dashboard', 'ch02_01')],
    'AI Integration and Automation': None,
  },
}
# Under the dashboard pictures on the business page: whose dashboard it is (review B4).
PICK_NOTE = {('business', 'Data Systems and Dashboards'): 'The MEAL dashboard we built for OHW, a non-profit.'}

# Review B5: how an AI setup works, drawn instead of borrowed project photos.
AI_DIAGRAM = """<figure class="sd-diagram" aria-label="Your documents and data go to an assistant set up with your rules; your team checks its answers before they are used.">
  <svg viewBox="0 0 780 250" role="img" aria-hidden="true">
    <g fill="none" stroke="currentColor" stroke-width="2">
      <rect x="20" y="20" width="180" height="140" rx="10"/><rect x="300" y="20" width="180" height="140" rx="10"/><rect x="580" y="20" width="180" height="140" rx="10"/>
      <path d="M210 90h78M280 82l8 8-8 8M490 90h78M560 82l8 8-8 8"/>
      <path d="M52 56h116M52 80h92M52 104h116M52 128h70"/>
      <path d="M340 128h100"/>
      <path d="M636 92l22 22 46-50"/>
    </g>
    <rect x="368" y="50" width="44" height="44" rx="6" fill="#0A5CE6"/>
    <g font-family="inherit" font-size="20" fill="currentColor" text-anchor="middle">
      <text x="110" y="198">Your documents</text><text x="110" y="224">and data</text>
      <text x="390" y="198">Assistant, set up</text><text x="390" y="224">with your rules</text>
      <text x="670" y="198">Your team checks</text><text x="670" y="224">the answer</text>
    </g>
  </svg>
</figure>"""

LINE_SET = {'Brand and Design': 'svc-brand', 'Websites and Managed Care': 'web', 'Data Systems and Dashboards': 'svc-data', 'AI Integration and Automation': 'svc-ai'}

# Line drawings, one per audience, on a 200 x 120 board. "#F " marks the one filled square.
ART = {
  'Small and mid-sized businesses': ['M34 30 H166 L160 50 H40 Z', 'M40 50 V104 H160 V50', 'M52 64 H78 V84 H52 Z', 'M122 64 H148 V84 H122 Z', 'M90 70 H110 V104 H90 Z', '#F M94 36 H106 V44 H94 Z'],
  'Non-profits and associations': ['M46 36 H62 V52 H46 Z', 'M92 28 H108 V44 H92 Z', 'M138 36 H154 V52 H138 Z', 'M54 52 V72', 'M100 44 V72', 'M146 52 V72', 'M40 72 H160', 'M70 80 H130 V104 H70 Z', '#F M94 86 H106 V98 H94 Z'],
  'Municipalities and public agencies': ['M36 44 L100 18 L164 44 Z', 'M52 52 V94', 'M76 52 V94', 'M100 52 V94', 'M124 52 V94', 'M148 52 V94', 'M40 94 H160 V102 H40 Z', 'M32 102 H168 V110 H32 Z', '#F M94 30 H106 V38 H94 Z'],
  'UN agencies and country offices': ['M60 60 A40 40 0 1 0 140 60 A40 40 0 1 0 60 60', 'M100 20 V100', 'M60 60 H140', 'M66 40 H134', 'M66 80 H134', 'M100 20 A18 40 0 1 0 100 100 A18 40 0 1 0 100 20', '#F M150 22 H162 V34 H150 Z'],
  'International NGOs': ['M30 24 H50 V44 H30 Z', 'M150 24 H170 V44 H150 Z', 'M30 78 H50 V98 H30 Z', 'M150 78 H170 V98 H150 Z', 'M50 34 L88 56', 'M150 34 L112 56', 'M50 88 L88 66', 'M150 88 L112 66', 'M88 50 H112 V72 H88 Z', '#F M94 56 H106 V66 H94 Z'],
  'Local and national NGOs': ['M50 56 L100 22 L150 56', 'M60 50 V104 H140 V50', 'M88 74 H112 V104 H88 Z', '#F M66 64 H80 V78 H66 Z', 'M120 64 H134 V78 H120 Z'],
  'Foundations and donor-funded projects': ['M50 16 H122 V104 H50 Z', 'M64 34 H108', 'M64 48 H108', 'M64 62 H94', 'M128 70 A18 18 0 1 0 164 70 A18 18 0 1 0 128 70', 'M136 84 L132 108 L146 100 L160 108 L156 84', '#F M140 64 H152 V76 H140 Z'],
}

# Line drawings for the monthly plans (same board and style).
PLAN_ART = {
  'Website Care: Essential': ['M30 24 H170 V96 H30 Z', 'M30 40 H170', '#F M38 29 H46 V35 H38 Z', 'M84 66 L96 78 L120 54'],
  'Website Care: Plus': ['M24 24 H134 V96 H24 Z', 'M24 40 H134', 'M54 80 L86 56 L94 64 L62 88 Z', 'M146 92 A24 24 0 0 1 194 92', 'M170 92 L182 74', '#F M32 29 H40 V35 H32 Z'],
  'Website Care: Public Sector': ['M30 24 H170 V96 H30 Z', 'M30 40 H170', 'M70 54 L100 46 L130 54', 'M78 58 V84', 'M92 58 V84', 'M108 58 V84', 'M122 58 V84', 'M70 86 H130', '#F M38 29 H46 V35 H38 Z'],
  'Dashboard Care': ['M36 100 H164', 'M56 100 V66', 'M80 100 V50', 'M104 100 V74', 'M128 100 V42', 'M150 24 A14 14 0 1 1 136 38', 'M150 18 L150 30 L138 24', '#F M124 44 H132 V52 H124 Z'],
  'Design Hours': ['M36 30 H100 V94 H36 Z', 'M68 42 V62 L82 70', 'M132 26 L164 60 L144 96 L124 60 Z', 'M144 60 V78', '#F M140 54 H148 V62 H140 Z'],
  'AI Assistant Care': ['M30 26 H150 V78 H94 L78 94 V78 H30 Z', 'M48 44 H132', 'M48 60 H112', 'M160 66 L166 80 L180 86 L166 92 L160 106 L154 92 L140 86 L154 80 Z', '#F M156 28 H168 V40 H156 Z'],
  'Managed Hosting and Care': ['M50 18 H150 V42 H50 Z', 'M50 50 H150 V74 H50 Z', 'M50 82 H150 V106 H50 Z', 'M110 30 H136', 'M110 62 H136', 'M110 94 H136', '#F M62 26 H70 V34 H62 Z'],
  'Managed Hosting and Care: Plus': ['M36 30 H116 V54 H36 Z', 'M36 62 H116 V86 H36 Z', '#F M48 38 H56 V46 H48 Z', 'M132 88 L164 56 L172 64 L140 96 Z', 'M128 100 L132 88 L140 96 Z'],
  'Knowledge Assistant Care': ['M28 30 H88 V96 H28 Z', 'M58 30 V96', 'M40 46 H52', 'M64 46 H78', 'M108 30 H176 V70 H140 L126 84 V70 H108 Z', 'M122 44 H164', 'M122 56 H150', '#F M164 76 H176 V88 H164 Z'],
  'Long-Term Agreement rate card': ['M40 26 H160 V98 H40 Z', 'M40 44 H160', 'M64 18 V34', 'M136 18 V34', '#F M58 56 H72 V68 H58 Z', 'M86 56 H100 V68 H86 Z', 'M114 56 H128 V68 H114 Z', 'M58 78 H72 V90 H58 Z', 'M86 78 H100 V90 H86 Z'],
}

SIDES = {
  'business': {
    'menu': 'Businesses and Government',
    'meta_title': 'Design, Web, Data and AI for Businesses and Government | Solertic',
    'desc': 'One team for brand, websites, dashboards and AI, for businesses and government in Canada and the United States. Fixed prices in CAD and USD.',
    'other': ('development', 'Working in international development?', 'See our development services'),
    # The opening's two moving columns. ('set', i) picks from a set, ('project', key) from a project.
    # Five strong pieces, the first shown big: sites, the dashboard, brand work at full scale.
    # Review B4: business work only (the OHW dashboard is the one data case so far).
    'hero': [('purplebird-brand', 'ch03_02'), ('kebabco-brand', 'ch04_01'), ('zaytoun-brand', 'ch04_02'),
             ('ohw-dashboard', 'ch03_01'), ('purplebird-brand', 'ch03_01'),
             ('zaytoun-brand', 'ch02_01'), ('kebabco-brand', 'cover'), ('ohw-dashboard', 'cover'), ('zaytoun-brand', 'cover')],
  },
  'development': {
    'menu': 'International Development',
    'meta_title': 'Design, Web, Data and AI for International Development | Solertic',
    'desc': 'One team for reports, websites, MEAL dashboards and responsible AI, for NGOs, UN agencies and donor-funded projects. Fixed prices in USD.',
    'other': ('business', 'Working with a business or public body?', 'See our business services'),
    'hero': [('ohw-dashboard', 'ch02_01'), ('ipas-booklet', 'ch02_03'), ('snapsolutions-platform', 'cover'),
             ('ohw-brand', 'ch01_01'), ('cei-brand', 'ch04_01'), ('ohw-dashboard', 'ch03_01'),
             ('adroit-templates', 'ch01_01'), ('ipas-booklet', 'cover'), ('cei-brand', 'cover')],
  },
}


def reel_pick(where, what):
    """One picture's light copy: (src dir/NN, width, height, alt)."""
    if where in REEL and REEL[where].get('files'):          # a set
        f = REEL[where]['files'][what]
        w, h = REEL[where]['pics'][what]
        proj = f.split('/')[0]
        n = int(f.split('/')[1])
    else:                                                     # a project, by picture key
        proj = where
        keys = [re.sub(rf'^{proj}_', '', os.path.splitext(os.path.basename(p))[0])
                for p in sorted(glob.glob(os.path.join(ROOT, 'img', 'work', proj, '*.jpg'))) if not re.search(r'_(card|m)\.jpg$', p)]
        n = keys.index(what) + 1
        w, h = REEL[proj]['pics'][n - 1]
        f = f'{proj}/{n:02d}'
    keys = [re.sub(rf'^{proj}_', '', os.path.splitext(os.path.basename(p))[0])
            for p in sorted(glob.glob(os.path.join(ROOT, 'img', 'work', proj, '*.jpg'))) if not re.search(r'_(card|m)\.jpg$', p)]
    return f, w, h, ALT.get(proj, {}).get(keys[n - 1], '')


def stream(picks, base):
    """The opening's two columns of work that keep moving (css/site.css .stream, js/motion.js). Every third
    picture is tall. The pictures carry their alt text once; the script's second copy is hidden."""
    cols = [[], []]
    for k, (where, what) in enumerate(picks):
        f, w, h, alt = reel_pick(where, what)
        d, nn = f.split('/')
        tall = ' class="tall"' if k % 4 in (0, 3) else ''
        cols[k % 2].append(f'<img{tall} src="{base}img/reel/{d}/{nn}.webp" srcset="{base}img/reel/{d}/m/{nn}.webp 480w, {base}img/reel/{d}/{nn}.webp 960w, {base}img/reel/{d}/l/{nn}.webp 1600w" '
                           f'sizes="(max-width: 760px) 44vw, 24vw" width="{w}" height="{h}" alt="{E(alt)}" decoding="async">')
    return '<div class="stream sd-stream">' + ''.join(f'<div class="stream__col"><div class="stream__in">{"".join(c)}</div></div>' for c in cols) + '</div>'


def mosaic(picks, base, cls=''):
    """A few pictures, the first big: 9 on a 4 x 3 grid, 5 on a 4 x 2 grid. Light copies with a srcset."""
    n = 9 if len(picks) >= 9 else 5
    tiles = []
    for k, (where, what) in enumerate(picks[:n]):
        f, w, h, alt = reel_pick(where, what)
        d, nn = f.split('/')
        sizes = '(max-width: 760px) 90vw, 30vw' if k == 0 else '(max-width: 760px) 45vw, 15vw'
        tiles.append(f'<img src="{base}img/reel/{d}/{nn}.webp" srcset="{base}img/reel/{d}/m/{nn}.webp 480w, {base}img/reel/{d}/{nn}.webp 960w, {base}img/reel/{d}/l/{nn}.webp 1600w" '
                     f'sizes="{sizes}" width="{w}" height="{h}" alt="{E(alt)}" loading="lazy" decoding="async">')
    return f'<div class="sd-mosaic sd-mosaic--{n} {cls}" data-reveal>{"".join(tiles)}</div>'



def sprite(doc):
    """Review B2: each icon drawn once, as a <symbol> after <body>, and used by reference everywhere."""
    seen = {}
    def use(m):
        inner = m.group(1)
        sid = seen.setdefault(inner, f'hi-{len(seen) + 1}')
        return f'<svg class="hi" width="24" height="24" aria-hidden="true"><use href="#{sid}"/></svg>'
    doc = re.sub(r'<svg class="hi" viewBox="0 0 24 24" width="24" height="24" fill="none" aria-hidden="true">(.*?)</svg>', use, doc, flags=re.S)
    syms = ''.join(f'<symbol id="{sid}" viewBox="0 0 24 24" fill="none">{inner}</symbol>' for inner, sid in seen.items())
    return re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + f'\n<svg width="0" height="0" style="position:absolute" aria-hidden="true">{syms}</svg>', doc, count=1)

def art(name, table=None):
    paths = ''.join(f'<path class="fill" d="{d[3:]}"/>' if d.startswith('#F ') else f'<path d="{d}"/>' for d in (table or ART).get(name, []))
    return f'<svg class="mx-art" viewBox="0 0 200 120" aria-hidden="true">{paths}</svg>' if paths else ''


def amount(p):
    """A price split for show: the first currency large, the second under it, and the rest (a month, plus fees)."""
    text = price(p)
    m = re.match(r'^(From )?((?:CAD|USD) [\d,]+(?: per page| each| per set)?)(?: / (USD [\d,]+))?(.*)$', text)
    if not m:
        return f'<span class="sd-amount__main">{E(text)}</span>'
    frm, main, alt, rest = m.groups()
    return (f'<span class="sd-amount__from">{"From" if frm else ""}</span><span class="sd-amount__main">{E(main)}</span>'
            + (f'<span class="sd-amount__alt">{E(alt)}</span>' if alt else '')
            + (f'<span class="sd-amount__rest">{E(rest.strip(" ,"))}</span>' if rest.strip(' ,') else ''))


def page(key):
    d, c = SIDES[key], COPY[key]
    base = '../'
    quote_url = lambda name=None: f'{base}contact.html?for={key}' + (f'&amp;service={quote(name)}' if name else '') + '#brief'

    # Names a visitor can jump to: services, packages and plans on this page.
    anchors = {}
    for ln in c['lines']:
        for s in ln['services']: anchors[s['name']] = slug(s['name'])
        for p in ln['packages']: anchors[p['name']] = slug(p['name'])
    for p in c['plans']['items']: anchors[p['name']] = slug(p['name'])
    def link_list(text):
        out = []
        for part in [x.strip() for x in dot(text).split(';') if x.strip()]:
            a = anchors.get(part) or next((v for k, v in anchors.items() if part.startswith(k) or k.startswith(part)), None)
            out.append(f'<a href="#{a}">{E(part)}</a>' if a else E(part))
        return ', '.join(out)

    h = c['hero']
    btn1, btn2 = [b.strip() for b in h['buttons'].split('|')]
    other_key, other_q, other_link = d['other']

    menu = ''.join(f'<a href="#{slug(ln["name"])}">{E(SHORT.get(ln["name"], ln["name"]))}</a>' for ln in c['lines'])
    menu += '<a href="#plans">Plans</a><a href="#questions">Questions</a><a href="#prices">Price list</a>'

    who = ''.join(f"""
        <article class="sd-aud" data-art>
          <div class="sd-aud__text">
            <h3>{E(w['name']).replace('-', '\u2011')}</h3>
            <p class="sd-aud__head">{E(w['headline'])}</p>
            <p>{E(w['description'])}</p>
            <p class="sd-for"><span>Good starting points</span> {link_list(w['good_starting_points'])}</p>
          </div>
          {art(w['name'])}
        </article>""" for i, w in enumerate(c['who']))

    def first_sentence(text):
        """A package's one line without the price and time at its end."""
        return re.split(r'(?<=\.)\s+(?=(?:From )?(?:CAD|USD) )', text)[0]

    def front_back(cid, kind, name, lead, amt, time, back, book_text, book_url, extra=''):
        """A card that turns over: the front says what it is and what it costs; the back says what is in it."""
        return f"""
            <article class="sd-flip sd-flip--{kind}" id="{cid}">
              <div class="sd-flip__in">
                <div class="sd-face sd-face--front">
                  <h4>{E(name)}</h4>
                  <p class="sd-face__lead">{E(lead)}</p>
                  <p class="sd-amount">{amt}</p>
                  <p class="sd-facts"><span>{ic('Clock01Icon')}{E(time)}</span>{extra}</p>
                  <p class="sd-face__acts">
                    <button type="button" class="sd-turn" aria-expanded="false" aria-controls="{cid}-back">{ic('InformationCircleIcon')}See what is included</button>
                    <a class="sd-go" href="{book_url}">{E(book_text)}{ic('ArrowRight02Icon')}</a>
                  </p>
                </div>
                <div class="sd-face sd-face--back" id="{cid}-back">
                  <p class="sd-face__mini"><span>{E(name)}</span><span>{amt_plain(amt)} · {E(time)}</span></p>
                  {back}
                  <p class="sd-face__acts">
                    <button type="button" class="sd-turn sd-turn--back" aria-expanded="true" aria-controls="{cid}-back">{ic('ArrowLeft02Icon')}Back</button>
                    <a class="sd-go" href="{book_url}">{E(book_text)}{ic('ArrowRight02Icon')}</a>
                  </p>
                </div>
              </div>
            </article>"""

    def amt_plain(html_amt):
        return re.sub(r'<[^>]+>', ' ', html_amt).replace('  ', ' ').strip()

    def checks(items, icon):
        return '<ul class="sd-ticks">' + ''.join(f'<li>{ic(icon)}{E(x)}</li>' for x in items) + '</ul>'

    def service(s_):
        back = (f'<p class="sd-sub">What you get</p>{checks(s_["get"], "CheckmarkCircle02Icon")}'
                f'<p class="sd-who-for">{ic("UserGroupIcon")}<span>{E(dot(s_["best_for"]))}</span></p>')
        return front_back(slug(s_['name']), 'svc', s_['name'], s_['tagline'], amount(s_['price']), dot(s_['timeline']),
                          back, 'Get a quote', quote_url(s_['name']))

    def package(p):
        back = (f'<div class="sd-pack__lists"><div><p class="sd-sub">Included</p>{checks(p["included"], "CheckmarkCircle02Icon")}</div>'
                f'<div><p class="sd-sub">Not included</p>{checks(p["excluded"], "CancelCircleIcon")}</div></div>'
                f'<p class="sd-for"><span>Good next steps</span> {link_list(p["good_next_steps"])}</p>')
        extra = f'<span>{ic("CheckmarkCircle02Icon")}{len(p["included"])} things included</span>'
        return front_back(slug(p['name']), 'pack', p['name'], first_sentence(p.get('one_line') or p['description']), amount(p['price']),
                          dot(p['timeline']), back, f'Book {p["name"]}', quote_url('Package: ' + p['name']), extra)

    def block(ln, first=False):
        note = f'\n          <p class="sd-note">{E(NOTES[ln["name"]])}</p>' if ln['name'] in NOTES else ''
        picks = LINE_PICKS[key].get(ln['name'], [])
        pnote = PICK_NOTE.get((key, ln['name']))
        media = (AI_DIAGRAM if picks is None else mosaic(picks, base)) + (f'<p class="sd-pick-note">{E(pnote)}</p>' if pnote else '')
        intro = (f'\n          <div class="sd-sheet__intro"><h2 class="sd-sheet__kick" id="lines-title">Services and packages</h2>'
                 f'<p class="sd-intro">{E(PRICE_NOTE)} <a href="#prices">See the price list</a></p></div>') if first else ''
        return f"""
        <section class="sd-sheet sd-block" id="{slug(ln['name'])}" aria-labelledby="{slug(ln['name'])}-title">
         <div class="sd-sheet__in ed-wrap">{intro}
          <div class="sd-block__head{' sd-block__head--diagram' if picks is None else ''}">
            <div class="sd-block__text">
              <h3 class="sd-block__title" id="{slug(ln['name'])}-title">{E(ln['name'])}</h3>
              <p class="sd-block__short">{E(ln.get('short', ''))}</p>
              <p>{E(ln['full'])}</p>
            </div>
            <div class="sd-block__media">{media}</div>
          </div>
          <div class="sd-packs">{''.join(package(p) for p in ln['packages'])}
          </div>
          <div class="sd-cards">{''.join(service(x) for x in ln['services'])}
          </div>{note}
         </div>
        </section>"""
    lines = ''.join(block(ln, i == 0) for i, ln in enumerate(c['lines']))

    def plan(p):
        note = f'\n          <p class="sd-plan__note">{E(p["note"])}</p>' if p.get('note') else ''
        amt = f'\n          <p class="sd-amount">{amount(p["price"])}</p>' if p.get('price') else ''
        return f"""
        <article class="sd-plan" id="{slug(p['name'])}" data-art>
          {art(p['name'], PLAN_ART)}
          <h3>{E(p['name'])}</h3>
          <p class="sd-plan__for">{E(dot(p['for']))}</p>{amt}
          <p class="sd-plan__inc">{E(p['included'])}</p>{note}
        </article>"""
    plans = ''.join(plan(p) for p in c['plans']['items'])

    faq = ''.join(f"""
        <details class="mx-faq"><summary>{E(f['q'])}</summary><p>{E(f['a'])}</p></details>""" for f in c['faq'])

    info = {}
    for ln in c['lines']:
        for s_ in ln['services']: info[s_['name']] = (s_['tagline'], s_['get'], 'What you get')
        for p_ in ln['packages']: info[p_['name']] = (first_sentence(p_.get('one_line') or p_['description']), p_['included'], 'Included')
    for p_ in c['plans']['items']: info[p_['name']] = (dot(p_['for']), [dot(p_['included'])], 'Covered each month')
    def row(i, r):
        line, name, time, cost = r
        nm = re.sub(r'^Package: ', '', name)
        lead, items, label = info.get(nm, ('', [], ''))
        kind = 'Package' if name.startswith('Package: ') else ''
        more = (f'<p class="sd-prow__lead">{E(dot(lead))}</p>' if lead else '') \
             + (f'<p class="sd-sub">{E(label)}</p>{checks(items, "CheckmarkCircle02Icon")}' if items else '') \
             + f'<p class="sd-prow__acts"><a class="sd-link" href="#{slug(nm)}">See it in {E(line)}</a><a class="sd-go" href="{quote_url(name)}">Get a quote{ic("ArrowRight02Icon")}</a></p>'
        return f"""
          <li class="sd-prow">
            <button type="button" class="sd-prow__btn" aria-expanded="false" aria-controls="pr-{i}">
              <span class="sd-prow__name">{E(nm)}{f' <em>{kind}</em>' if kind else ''}</span><span class="sd-prow__line">{E(line)}</span><span class="sd-prow__time">{E(time)}</span><span class="sd-prow__cost">{E(cost)}</span>{ic('ArrowDown02Icon')}
            </button>
            <div class="sd-prow__more" id="pr-{i}"><div class="sd-prow__inner">{more}</div></div>
          </li>"""
    rows = ''.join(row(i, r) for i, r in enumerate(c['prices']))
    th = lambda icon, label: f'<span class="sd-th">{ic(icon)}{E(label)}</span>'

    out = head(base, d['meta_title'], d['desc'], 'img/work/cei-brand/cei-brand_card.jpg', f'\n<script src="{base}js/extras.js" defer></script>') + header(base, d['menu']) + f"""

<main id="main">
  <!-- Opening: the headline and the work, on the sky; then the supporting line in large type. -->
  <section class="pg-hero sd-hero" aria-labelledby="page-title">
    <div class="sky sd-hero__grid">
      <div class="sd-hero__text">
        <h1 class="pg-title sd-title" id="page-title">{E(h['headline'].rstrip('.'))}</h1>
        <p class="sd-actions"><a class="pg-btn" href="{quote_url()}">{E(btn1)} <span aria-hidden="true">{ARR_R}</span></a><a class="sd-link" href="#services">{E(btn2)} <span aria-hidden="true">{ARR_D}</span></a></p>
      </div>
      {stream(d['hero'], base)}
    </div>
  </section>

  <section class="ed-section" aria-label="What to expect">
    <div class="ed-wrap">
      <p class="ed-statement sd-hero__big">{E(h['supporting_text'])}</p>
      <p class="sd-other">{E(other_q)} <a href="{base}{other_key}/" data-side-pick="{other_key}">{E(other_link)} <span aria-hidden="true">{ARR_R}</span></a></p>
    </div>
  </section>

  <section class="ed-section pg-tight" aria-labelledby="who-title">
    <div class="ed-wrap">
      <h2 class="pg-h2 pg-h2--spaced" id="who-title">Who we work with</h2>
      <div class="sd-auds">{who}
      </div>
    </div>
  </section>

  <!-- The section menu holds under the header through these sections and leaves with the last. -->
  <div class="sd-scope">
  <nav class="sd-menu" aria-label="On this page"><div class="sd-menu__in">{menu}</div></nav>

  <!-- Each service line, then the monthly plans. -->
  <div class="sd-sheets" id="services">{lines}
    <section class="sd-sheet" id="plans" aria-labelledby="plans-title">
     <div class="sd-sheet__in ed-wrap">
      <div class="sd-sheet__intro"><h2 class="sd-block__title" id="plans-title">{E(c['plans']['title'])}</h2>
      <p class="sd-intro">{E(c['plans']['intro'])}</p></div>
      <div class="sd-plans sd-plans--{len(c['plans']['items'])}">{plans}
      </div>
     </div>
    </section>
  </div>

  <section class="ed-section" id="questions" aria-labelledby="faq-title">
    <div class="ed-wrap mx-faqs__wrap">
      <h2 class="mx-h2" id="faq-title">Questions</h2>
      <div class="mx-faqs__list">{faq}
      </div>
    </div>
  </section>

  <!-- The price list: the title holds on the left; a row opens
       in place to show what it is (js/extras.js). -->
  <section class="ed-section sd-prices" id="prices" aria-labelledby="prices-title">
    <div class="ed-wrap sd-prices__grid">
      <div class="sd-prices__side">
        <h2 class="pg-h2" id="prices-title">Price list</h2>
        <p class="sd-intro">{E(PRICE_NOTE)} Choose a row to see what it includes.</p>
      </div>
      <div class="sd-plist">
        <p class="sd-plist__head" aria-hidden="true">{th('PackageIcon', 'Service or package')}{th('Layers01Icon', 'Service line')}{th('Clock01Icon', 'Timeline')}{th('Tag01Icon', 'Price, before tax')}</p>
        <ul class="sd-plist__rows">{rows}
        </ul>
      </div>
    </div>
  </section>
  </div>

  <section class="pg-band" aria-labelledby="band-title">
    <div class="ed-wrap">
      <h2 id="band-title">Tell us what you need</h2>
      <p>Tell us your deadline and what you have so far. We reply with a fixed scope, a price and a start date.</p>
      <a class="pg-btn" href="{quote_url()}">Request a quote <span aria-hidden="true">{ARR_R}</span></a>
    </div>
  </section>
</main>

{footer(base)}
</body>
</html>
"""
    # Mark the page's side on <html>, so the site remembers it (js/site.js).
    return out.replace('<html lang="en" class="no-js pg">', f'<html lang="en" class="no-js pg" data-side="{key}">', 1)

if __name__ == '__main__':
    for key in SIDES:
        os.makedirs(os.path.join(ROOT, key), exist_ok=True)
        open(os.path.join(ROOT, key, 'index.html'), 'w').write(sprite(page(key)))
    print('built business/ and development/')
