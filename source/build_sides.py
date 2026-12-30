#!/usr/bin/env python3
"""Builds the two audience pages, business/index.html and development/index.html.

The words come from the final website copy (Solertic Website Copy, December 15, 2026):
source/copy_sides.json, made by source/extract_copy.py from the .docx. Templates are left
out until there is a place to buy them.

Layout, in the homepage's design: every section fills one screen and one scroll moves one section (js/paging.js).
The opening on the sky with the work edge to edge; who we work with in columns of our blues; a screen for each
service line (its text and a picture, then its two packages and four services with their prices); the monthly
plans; the price list; questions. A package, service or plan opens a blue panel over its own board that shows what
is in it (js/sides.js). The styles are css/sides.css.
Icons are Hugeicons (source/icons.json).
The pictures use the reel's light copies (img/reel, made by source/build_reel.py, run it first). Run:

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

# Review B5: how an AI setup works, drawn instead of borrowed project photos (there is no AI case yet).
AI_ART = ['M4 40 H66 L88 62 V160 H4 Z', 'M66 40 V62 H88', 'M20 84 H72', 'M20 102 H72', 'M20 120 H56', '#F M20 134 H30 V144 H20 Z',
          'M102 100 H134', 'M124 90 L134 100 L124 110',
          'M152 72 H208 V128 H152 Z', '#F M172 87 L190 100 L172 113 Z', 'M166 58 V72', 'M194 58 V72', 'M166 128 V142', 'M194 128 V142', 'M138 86 H152', 'M138 114 H152', 'M208 86 H222', 'M208 114 H222',
          'M226 100 H258', 'M248 90 L258 100 L248 110',
          'M272 40 H356 V160 H272 Z', 'M292 98 L308 114 L338 78', 'M288 140 H340', 'M288 58 H322']
AI_LABEL = 'Your documents and data go to an assistant set up with your rules. Your team checks its answers before they are used.'

# Blue line drawings, one per audience, on a 200 x 120 board. "#F " marks the one filled square.
ART = {
  'Small and mid-sized businesses': ['M34 30 H166 L160 50 H40 Z', 'M40 50 V104 H160 V50', 'M52 64 H78 V84 H52 Z', 'M122 64 H148 V84 H122 Z', 'M90 70 H110 V104 H90 Z', '#F M94 36 H106 V44 H94 Z'],
  'Non-profits and associations': ['M46 36 H62 V52 H46 Z', 'M92 28 H108 V44 H92 Z', 'M138 36 H154 V52 H138 Z', 'M54 52 V72', 'M100 44 V72', 'M146 52 V72', 'M40 72 H160', 'M70 80 H130 V104 H70 Z', '#F M94 86 H106 V98 H94 Z'],
  'Municipalities and public agencies': ['M36 44 L100 18 L164 44 Z', 'M52 52 V94', 'M76 52 V94', 'M100 52 V94', 'M124 52 V94', 'M148 52 V94', 'M40 94 H160 V102 H40 Z', 'M32 102 H168 V110 H32 Z', '#F M94 30 H106 V38 H94 Z'],
  'UN agencies and country offices': ['M60 60 A40 40 0 1 0 140 60 A40 40 0 1 0 60 60', 'M100 20 V100', 'M60 60 H140', 'M66 40 H134', 'M66 80 H134', 'M100 20 A18 40 0 1 0 100 100 A18 40 0 1 0 100 20', '#F M150 22 H162 V34 H150 Z'],
  'International NGOs': ['M30 24 H50 V44 H30 Z', 'M150 24 H170 V44 H150 Z', 'M30 78 H50 V98 H30 Z', 'M150 78 H170 V98 H150 Z', 'M50 34 L88 56', 'M150 34 L112 56', 'M50 88 L88 66', 'M150 88 L112 66', 'M88 50 H112 V72 H88 Z', '#F M94 56 H106 V66 H94 Z'],
  'Local and national NGOs': ['M50 56 L100 22 L150 56', 'M60 50 V104 H140 V50', 'M88 74 H112 V104 H88 Z', '#F M66 64 H80 V78 H66 Z', 'M120 64 H134 V78 H120 Z'],
  'Foundations and donor-funded projects': ['M50 16 H122 V104 H50 Z', 'M64 34 H108', 'M64 48 H108', 'M64 62 H94', 'M128 70 A18 18 0 1 0 164 70 A18 18 0 1 0 128 70', 'M136 84 L132 108 L146 100 L160 108 L156 84', '#F M140 64 H152 V76 H140 Z'],
}

SIDES = {
  'business': {
    'menu': 'Businesses and Government',
    'meta_title': 'Design, Web, Data and AI for Businesses and Government | Solertic',
    'desc': 'One team for brand, websites, dashboards and AI, for businesses and government in Canada and the United States. Fixed prices in CAD and USD.',
    'other': ('development', 'Working in international development?', 'See our development services'),
    # The hero mosaic: the first picture big. ('set', i) picks from a set, ('project', key) from a project.
    # Five strong pieces, the first shown big: sites, the dashboard, brand work at full scale.
    # Review B4: business work only (the OHW dashboard is the one data case so far).
    'hero': [('purplebird-brand', 'ch03_02'), ('kebabco-brand', 'ch04_01'), ('zaytoun-brand', 'ch04_02'),
             ('ohw-dashboard', 'ch03_01'), ('purplebird-brand', 'ch03_01')],
  },
  'development': {
    'menu': 'International Development',
    'meta_title': 'Design, Web, Data and AI for International Development | Solertic',
    'desc': 'One team for reports, websites, MEAL dashboards and responsible AI, for NGOs, UN agencies and donor-funded projects. Fixed prices in USD.',
    'other': ('business', 'Working with a business or public body?', 'See our business services'),
    'hero': [('ohw-dashboard', 'ch02_01'), ('ipas-booklet', 'ch02_03'), ('snapsolutions-platform', 'cover'),
             ('ohw-brand', 'ch01_01'), ('cei-brand', 'ch04_01')],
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


def pic(pick, base, sizes, eager=False):
    """One picture, light copies with a srcset."""
    f, w, h, alt = reel_pick(*pick)
    d, nn = f.split('/')
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img src="{base}img/reel/{d}/{nn}.webp" srcset="{base}img/reel/{d}/m/{nn}.webp 480w, {base}img/reel/{d}/{nn}.webp 960w, {base}img/reel/{d}/l/{nn}.webp 1600w" '
            f'sizes="{sizes}" width="{w}" height="{h}" alt="{E(alt)}" {load} decoding="async">')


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

def art(paths, box='0 0 200 120'):
    out = ''.join(f'<path class="fill" d="{d[3:]}"/>' if d.startswith('#F ') else f'<path d="{d}"/>' for d in paths)
    return f'<svg class="mx-art" viewBox="{box}" aria-hidden="true">{out}</svg>'


def short_price(p):
    """One price for a cell: (From, CAD or USD amount, the rest). The other currency is in the panel and the price list."""
    text = re.sub(r'\s*\([^)]*\)', '', price(p))
    m = re.match(r'^(From )?((?:CAD|USD) [\d,]+)(?: / USD [\d,]+)?(.*)$', text)
    frm, main, rest = m.groups()
    return frm or '', main, rest.strip(' ,')


def page(key):
    d, c = SIDES[key], COPY[key]
    base = '../'
    quote_url = lambda name=None: f'{base}contact.html?for={key}' + (f'&amp;service={quote(name)}' if name else '') + '#brief'

    # Names a visitor can jump to: services, packages and plans on this page.
    anchors = {}
    for ln in c['lines']:
        for x in ln['services'] + ln['packages']: anchors[x['name']] = slug(x['name'])
    for p in c['plans']['items']: anchors[p['name']] = slug(p['name'])
    def link_list(text):
        out = []
        for part in [x.strip() for x in dot(text).split(';') if x.strip()]:
            a = anchors.get(part) or next((v for k, v in anchors.items() if part.startswith(k) or k.startswith(part)), None)
            out.append(f'<a href="#{a}">{E(part)}</a>' if a else f'<span>{E(part)}</span>')
        return ''.join(out)

    h = c['hero']
    btn1, btn2 = [b.strip() for b in h['buttons'].split('|')]
    other_key, other_q, other_link = d['other']

    menu = ''.join(f'<a href="#{slug(ln["name"])}">{E(SHORT.get(ln["name"], ln["name"]))}</a>' for ln in c['lines'])
    menu += '<a href="#plans">Plans</a><a href="#prices">Price list</a><a href="#questions">Questions</a>'

    who = ''.join(f"""
        <article class="sv-aud" data-art>
          <h3>{E(w['name']).replace('-', '&#8209;')}</h3>
          <p class="sv-aud__text">{E(w['headline'])}</p>
          <p class="sv-aud__links">{link_list(w['good_starting_points'])}</p>
          {art(ART[w['name']])}
        </article>""" for w in c['who'])

    def first_sentence(text):
        """A package's one line without the price and time at its end."""
        return re.split(r'(?<=\.)\s+(?=(?:From )?(?:CAD|USD) )', text)[0]

    def ticks(title, items, icon):
        return f'<div><p class="sv-more__sub">{E(title)}</p><ul>' + ''.join(f'<li>{ic(icon)}{E(x)}</li>' for x in items) + '</ul></div>'

    def item(name, lead, cost, time, about, lists, book_text, book_url, note='', cls=''):
        """A cell with the name, one line and one price, and the panel it opens."""
        sid = slug(name)
        frm, main, rest = short_price(cost) if cost else ('', '', '')
        amt = f'<p class="sv-cell__price">{f"<small>{frm.strip()}</small> " if frm else ""}<b>{E(main)}</b>{f" <small>{E(rest)}</small>" if rest else ""}</p>' if cost else ''
        when = f'<p class="sv-cell__time">{E(time)}</p>' if time else ''
        return f"""
            <li class="sv-item{cls}" id="{sid}">
              <div class="sv-cell">
                <h4><button type="button" aria-expanded="false" aria-controls="{sid}-more">{E(name)}</button></h4>
                <p class="sv-cell__lead">{E(lead)}</p>
                {when}{amt}<span class="sv-cell__plus" aria-hidden="true">+</span>
              </div>
              <div class="sv-more" id="{sid}-more" role="region" aria-label="{E(name)}">
                <div class="sv-more__main">
                  <p class="sv-more__name">{E(name)}</p>
                  <p class="sv-more__about">{E(about)}</p>
                  {f'<p class="sv-more__price">{E(price(cost))}</p>' if cost else ''}
                  {f'<p class="sv-more__time">{E(time)}</p>' if time else ''}
                  <a class="sv-btn" href="{book_url}">{E(book_text)}{ARR_R}</a>
                </div>
                <div class="sv-more__lists">{lists}{f'<p class="sv-more__note">{E(note)}</p>' if note else ''}</div>
              </div>
            </li>"""

    def package(p, note):
        lists = (ticks('Included', p['included'], 'CheckmarkCircle02Icon') + ticks('Not included', p['excluded'], 'CancelCircleIcon')
                 + f'<p class="sv-more__next">Good next steps {link_list(p["good_next_steps"])}</p>')
        return item(p['name'], first_sentence(p.get('one_line') or p['description']), p['price'], dot(p['timeline']), p['description'], lists,
                    f'Book {p["name"]}', quote_url('Package: ' + p['name']), note)

    def service(x, note):
        return item(x['name'], x['tagline'], x['price'], dot(x['timeline']), x['tagline'] + ' Best for: ' + x['best_for'][0].lower() + x['best_for'][1:] if not x['best_for'][:2].isupper() else x['tagline'] + ' Best for: ' + x['best_for'],
                    ticks('What you get', x['get'], 'CheckmarkCircle02Icon'), 'Get a quote', quote_url(x['name']), note)

    def plan(p):
        return item(p['name'], p['included'], p.get('price'), '', p['for'], ticks('Covered each month' if p.get('price') else 'Day rates', [dot(x)[0].upper() + dot(x)[1:] for x in ([p['included']] if p.get('price') else p['included'].split('; '))], 'CheckmarkCircle02Icon'),
                    'Get a quote', quote_url(p['name']), p.get('note', ''))

    def block(ln):
        sid, note = slug(ln['name']), NOTES.get(ln['name'], '')
        picks, pnote = LINE_PICKS[key][ln['name']], PICK_NOTE.get((key, ln['name']))
        media = (f'<div class="sv-pic sv-pic--art" data-art role="img" aria-label="{AI_LABEL}">{art(AI_ART, "0 0 360 200")}</div>' if picks is None
                 else f'<div class="sv-pic">{pic(picks[0], base, "(max-width: 940px) 100vw, 40vw")}</div>')
        small = ' '.join(x for x in (pnote, note) if x)
        return f"""
  <section class="sv-line" id="{sid}" data-tone="light" aria-labelledby="{sid}-title">
    <div class="sv-line__side">
      <div class="sv-line__text">
        <h2 class="sv-h2" id="{sid}-title">{E(ln['name'])}<span class="mx-stop" data-dot data-dot-at="page"></span></h2>
        <p class="sv-line__short">{E(ln.get('short', ''))}</p>
        <p class="sv-line__full">{E(ln['full'])}</p>{f'<p class="sv-line__note">{E(small)}</p>' if small else ''}
      </div>
      {media}
    </div>
    <div class="sv-board">
      <h3>Packages</h3>
      <ul class="sv-row sv-row--2" role="list">{''.join(package(p, note) for p in ln['packages'])}
      </ul>
      <h3>Services</h3>
      <ul class="sv-row sv-row--4" role="list">{''.join(service(x, note) for x in ln['services'])}
      </ul>
    </div>
  </section>
"""
    lines = ''.join(block(ln) for ln in c['lines'])
    plans = c['plans']['items']

    # The price list: every price in both currencies, by service line. A row goes to its package or service.
    def prices(ln):
        rows = [r for r in c['prices'] if r[0] == ln['name']]
        rows.sort(key=lambda r: not r[1].startswith('Package: '))
        lis = ''.join(f"""
            <li><a href="#{slug(re.sub('^Package: ', '', n))}"><span>{E(re.sub('^Package: ', '', n))}</span><small>{E(cost)}</small></a></li>""" for _, n, _, cost in rows)
        return f"""
        <div class="sv-price">
          <h3><button type="button" aria-expanded="true">{E(ln['name'])}</button></h3>
          <ul role="list">{lis}
          </ul>
        </div>"""

    faq = ''.join(f"""
        <details class="mx-faq"><summary>{E(f['q'])}</summary><p>{E(f['a'])}</p></details>""" for f in c['faq'])

    extra = f'\n<link rel="stylesheet" href="{base}css/sides.css">\n<script src="{base}js/extras.js" defer></script>\n<script src="{base}js/sides.js" defer></script>'
    top = head(base, d['meta_title'], d['desc'], 'img/work/cei-brand/cei-brand_card.jpg', extra)
    top = top.replace(f'<script src="{base}js/page.js" defer>', f'<script src="{base}js/paging.js" defer></script>\n<script src="{base}js/page.js" defer>')
    out = top + header(base, d['menu']) + f"""

<main id="main">
  <section class="pg-hero sv-hero" data-tone="light" aria-labelledby="page-title">
    <div class="sv-hero__text">
      <h1 class="pg-title" id="page-title">{E(h['headline'].rstrip('.'))}<span class="mx-stop" data-dot data-dot-at="page"></span></h1>
      <p class="sv-hero__lead">{E(h['supporting_text'])}</p>
      <p class="sv-hero__acts"><a class="pg-btn" href="{quote_url()}">{E(btn1)} <span aria-hidden="true">{ARR_R}</span></a><a class="sv-link" href="#{slug(c['lines'][0]['name'])}">{E(btn2)} <span aria-hidden="true">{ARR_D}</span></a></p>
      <p class="sv-hero__other">{E(other_q)} <a class="sv-link" href="{base}{other_key}/" data-side-pick="{other_key}">{E(other_link)}</a></p>
    </div>
    <div class="sv-hero__pics">{pic(d['hero'][0], base, '(max-width: 760px) 100vw, 50vw', True)}{''.join(pic(x, base, '(max-width: 760px) 50vw, 25vw') for x in d['hero'][1:3])}</div>
  </section>

  <section class="sv-who" data-tone="light" aria-labelledby="who-title">
    <h2 class="sv-h2" id="who-title">Who we work with<span class="mx-stop" data-dot data-dot-at="page"></span></h2>
    <div class="sv-auds sv-auds--{len(c['who'])}">{who}
    </div>
  </section>

  <!-- The menu of this page: under the header from the first service line to the questions (js/sides.js). -->
  <nav class="sv-nav" aria-label="On this page"><div class="sv-nav__in">{menu}</div></nav>
{lines}
  <section class="sv-plans" id="plans" data-tone="light" aria-labelledby="plans-title">
    <div class="sv-top">
      <h2 class="sv-h2" id="plans-title">{E(c['plans']['title'])}<span class="mx-stop" data-dot data-dot-at="page"></span></h2>
      <p>{E(c['plans']['intro'])}</p>
    </div>
    <div class="sv-board">
      <ul class="sv-row sv-row--plans sv-row--n{len(plans)}" role="list">{''.join(plan(p) for p in plans)}
      </ul>
    </div>
  </section>

  <section class="sv-prices" id="prices" data-tone="light" aria-labelledby="prices-title">
    <div class="sv-top">
      <h2 class="sv-h2" id="prices-title">Price list<span class="mx-stop" data-dot data-dot-at="page"></span></h2>
      <p>{E(PRICE_NOTE)}</p>
    </div>
    <div class="sv-list">{''.join(prices(ln) for ln in c['lines'])}
    </div>
  </section>

  <section class="sv-faqs" id="questions" data-tone="light" aria-labelledby="faq-title">
    <h2 class="sv-h2" id="faq-title">Questions<span class="mx-stop" data-dot data-dot-at="page"></span></h2>
    <div class="mx-faqs__list">{faq}
    </div>
  </section>
</main>

{footer(base)}
</body>
</html>
"""
    # Mark the page's side on <html>, so the site remembers it (js/site.js).
    return out.replace('<html lang="en" class="no-js pg">', f'<html lang="en" class="no-js pg pg-side" data-side="{key}">', 1)

if __name__ == '__main__':
    for key in SIDES:
        os.makedirs(os.path.join(ROOT, key), exist_ok=True)
        open(os.path.join(ROOT, key, 'index.html'), 'w').write(sprite(page(key)))
    print('built business/ and development/')
