#!/usr/bin/env python3
"""Builds the two audience pages, business/index.html and development/index.html.

The words come from the final website copy (Solertic Website Copy, December 15, 2026):
source/copy_sides.json, made by source/extract_copy.py from the .docx. Templates are left
out until there is a place to buy them.

Layout, top to bottom: a hero with a mosaic of the work; a sticky menu of the sections; who we
work with, each audience with an orange line drawing; each service line with its own mosaic, its
two packages as dark pricing cards and its four services as light ones; monthly plans as pricing
cards; questions that open with the answer streaming in (js/extras.js); the full price list.
The mosaics use the reel's light copies (img/reel, made by source/build_reel.py, run it first). Run:

    python3 source/build_sides.py
"""
import glob, json, os, re, html
from urllib.parse import quote
from build_work import ROOT, ALT, head, header, footer

E = lambda s: html.escape(s or '', quote=True)
COPY = json.load(open(os.path.join(ROOT, 'source', 'copy_sides.json')))
REEL = {s['slug']: s for s in json.load(open(os.path.join(ROOT, 'img', 'reel', 'reel.json')))}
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
LINE_SET = {'Brand and Design': 'svc-brand', 'Websites and Managed Care': 'web', 'Data Systems and Dashboards': 'svc-data', 'AI Integration and Automation': 'svc-ai'}

# Orange line drawings, one per audience, on a 200 x 120 board. "#F " marks the one filled square.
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
    'menu': 'Business',
    'meta_title': 'Design, Web, Data and AI for Business | Solertic',
    'desc': 'One team for brand, websites, dashboards and AI, for businesses and the public sector in Canada and the United States. Fixed prices in CAD and USD.',
    'other': ('development', 'Working in international development?', 'See our development services'),
    # The hero mosaic: the first picture big. ('set', i) picks from a set, ('project', key) from a project.
    'hero': [('web', 0), ('svc-data', 0), ('svc-brand', 0), ('web', 4), ('svc-ai', 1), ('svc-brand', 3), ('web', 2), ('svc-data', 2), ('web', 6)],
  },
  'development': {
    'menu': 'NGOs and development',
    'meta_title': 'Design, Web, Data and AI for NGOs and the UN | Solertic',
    'desc': 'One team for reports, websites, MEAL dashboards and responsible AI, for NGOs, UN agencies and donor-funded projects. Fixed prices in USD.',
    'other': ('business', 'Working with a business or public body?', 'See our business services'),
    'hero': [('svc-data', 0), ('ipas-booklet', 'cover'), ('ohw-brand', 'cover'), ('svc-data', 2), ('ipas-booklet', 'ch02_01'),
             ('ohw-brand', 'ch02_01'), ('snapsolutions-platform', 'ch04_02'), ('svc-data', 3), ('ohw-brand', 'ch03_01')],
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


def mosaic(picks, base, cls=''):
    """A few pictures, the first big: 9 on a 4 x 3 grid, 5 on a 4 x 2 grid. Light copies with a srcset."""
    n = 9 if len(picks) >= 9 else 5
    tiles = []
    for k, (where, what) in enumerate(picks[:n]):
        f, w, h, alt = reel_pick(where, what)
        d, nn = f.split('/')
        sizes = '(max-width: 760px) 90vw, 30vw' if k == 0 else '(max-width: 760px) 45vw, 15vw'
        tiles.append(f'<img src="{base}img/reel/{d}/{nn}.jpg" srcset="{base}img/reel/{d}/m/{nn}.jpg 480w, {base}img/reel/{d}/{nn}.jpg 960w, {base}img/reel/{d}/l/{nn}.jpg 1600w" '
                     f'sizes="{sizes}" alt="{E(alt)}" loading="lazy" decoding="async">')
    return f'<div class="sd-mosaic sd-mosaic--{n} {cls}" data-reveal>{"".join(tiles)}</div>'


def art(name):
    paths = ''.join(f'<path class="fill" d="{d[3:]}"/>' if d.startswith('#F ') else f'<path d="{d}"/>' for d in ART.get(name, []))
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

    who = ''.join(f'''
        <article class="sd-aud" data-art>
          {art(w['name'])}
          <h3>{E(w['name'])}</h3>
          <p class="sd-aud__head">{E(w['headline'])}</p>
          <p>{E(w['description'])}</p>
          <p class="sd-for"><span>Good starting points</span> {link_list(w['good_starting_points'])}</p>
        </article>''' for w in c['who'])

    def service(s):
        get = ''.join(f'<li>{E(x)}</li>' for x in s['get'])
        return f'''
            <article class="sd-card" id="{slug(s['name'])}">
              <h4>{E(s['name'])}</h4>
              <p class="sd-card__tag">{E(s['tagline'])}</p>
              <p class="sd-amount">{amount(s['price'])}</p>
              <p class="sd-card__time">{E(dot(s['timeline']))}</p>
              <details class="sd-more">
                <summary>See what is included</summary>
                <p>{E(s['full_description'])}</p>
                <ul>{get}</ul>
                <p class="sd-for"><span>Best for</span> {E(dot(s['best_for']))}</p>
              </details>
              <a class="sd-card__go" href="{quote_url(s['name'])}" aria-label="{E(s['button'])}">Get a quote <span aria-hidden="true">→</span></a>
            </article>'''

    def package(p):
        inc = ''.join(f'<li>{E(x)}</li>' for x in p['included'])
        exc = ''.join(f'<li>{E(x)}</li>' for x in p['excluded'])
        return f'''
            <article class="sd-card sd-card--pack" id="{slug(p['name'])}">
              <p class="sd-card__kind">Package</p>
              <h4>{E(p['name'])}</h4>
              <p class="sd-card__tag">{E(p['description'])}</p>
              <p class="sd-amount">{amount(p['price'])}</p>
              <p class="sd-card__time">{E(dot(p['timeline']))}</p>
              <details class="sd-more">
                <summary>See what is included</summary>
                <div class="sd-pack__lists">
                  <div><p class="sd-sub">Included</p><ul>{inc}</ul></div>
                  <div><p class="sd-sub">Not included</p><ul>{exc}</ul></div>
                </div>
                <p class="sd-for"><span>Good next steps</span> {link_list(p['good_next_steps'])}</p>
              </details>
              <a class="sd-card__book" href="{quote_url('Package: ' + p['name'])}">{E(p['button'])} <span aria-hidden="true">→</span></a>
            </article>'''

    def block(ln):
        note = f'\n          <p class="sd-note">{E(NOTES[ln["name"]])}</p>' if ln['name'] in NOTES else ''
        pics = [(LINE_SET[ln['name']], i) for i in range(len(REEL[LINE_SET[ln['name']]]['files']))]
        return f'''
        <div class="sd-block" id="{slug(ln['name'])}">
          <div class="sd-block__head">
            <div class="sd-block__text">
              <h3><i class="sq" data-dot aria-hidden="true"></i>{E(ln['name'])}</h3>
              <p class="sd-block__short">{E(ln.get('short', ''))}</p>
              <p>{E(ln['full'])}</p>
            </div>
            {mosaic(pics, base)}
          </div>
          <p class="sd-row-label">Packages</p>
          <div class="sd-packs">{''.join(package(p) for p in ln['packages'])}
          </div>
          <p class="sd-row-label">Services</p>
          <div class="sd-cards">{''.join(service(s) for s in ln['services'])}
          </div>{note}
        </div>'''
    lines = ''.join(block(ln) for ln in c['lines'])

    def plan(p):
        note = f'\n          <p class="sd-plan__note">{E(p["note"])}</p>' if p.get('note') else ''
        amt = f'\n          <p class="sd-amount">{amount(p["price"])}</p>' if p.get('price') else ''
        return f'''
        <article class="sd-card sd-card--plan" id="{slug(p['name'])}">
          <h3>{E(p['name'])}</h3>
          <p class="sd-for"><span>For</span> {E(dot(p['for']))}</p>{amt}
          <p class="sd-card__tag">{E(p['included'])}</p>{note}
        </article>'''
    plans = ''.join(plan(p) for p in c['plans']['items'])

    faq = ''.join(f'''
        <details class="mx-faq"><summary>{E(f['q'])}</summary><p>{E(f['a'])}</p></details>''' for f in c['faq'])

    rows = ''.join('\n            <tr>' + ''.join(f'<td>{E(x)}</td>' for x in (r[1], r[0], r[2], r[3])) + '</tr>' for r in c['prices'])

    out = head(base, d['meta_title'], d['desc'], 'img/work/cei-brand/cei-brand_card.jpg', f'\n<script src="{base}js/extras.js" defer></script>') + header(base, d['menu']) + f'''

<main id="main">
  <section class="pg-hero sd-hero" data-tone="light" aria-labelledby="page-title">
    <div class="ed-wrap sd-hero__grid">
      <div class="sd-hero__text">
        <h1 class="pg-title sd-title" id="page-title">{E(h['headline'].rstrip('.'))}<span class="mx-stop" data-dot data-dot-at="0.42"></span></h1>
        <p class="cs-lead">{E(h['supporting_text'])}</p>
        <p class="sd-actions"><a class="pg-btn" href="{quote_url()}">{E(btn1)} <span aria-hidden="true">→</span></a><a class="sd-link" href="#services">{E(btn2)} <span aria-hidden="true">↓</span></a></p>
        <p class="sd-other">{E(other_q)} <a href="{base}{other_key}/" data-side-pick="{other_key}">{E(other_link)} <span aria-hidden="true">→</span></a></p>
      </div>
      {mosaic(d['hero'], base, 'sd-mosaic--hero')}
    </div>
  </section>

  <nav class="sd-menu" aria-label="On this page"><div class="sd-menu__in">{menu}</div></nav>

  <section class="ed-section pg-tight" data-tone="light" aria-labelledby="who-title">
    <div class="ed-wrap">
      <h2 class="pg-h2 pg-h2--spaced" id="who-title">Who we work with<span class="mx-stop" data-dot></span></h2>
      <div class="sd-auds sd-auds--{len(c['who'])}">{who}
      </div>
    </div>
  </section>

  <section class="ed-section" id="services" data-tone="light" aria-labelledby="lines-title">
    <div class="ed-wrap">
      <h2 class="pg-h2" id="lines-title">Services and packages<span class="mx-stop" data-dot></span></h2>
      <p class="sd-intro">{E(PRICE_NOTE)} <a href="#prices">See the price list</a></p>
      <div class="sd-lines">{lines}
      </div>
    </div>
  </section>

  <section class="ed-section" id="plans" data-tone="light" aria-labelledby="plans-title">
    <div class="ed-wrap">
      <h2 class="pg-h2" id="plans-title">{E(c['plans']['title'])}<span class="mx-stop" data-dot></span></h2>
      <p class="sd-intro">{E(c['plans']['intro'])}</p>
      <div class="sd-plans">{plans}
      </div>
    </div>
  </section>

  <section class="ed-section" id="questions" data-tone="light" aria-labelledby="faq-title">
    <div class="ed-wrap mx-faqs__wrap">
      <h2 class="mx-h2" id="faq-title">Questions<span class="mx-stop" data-dot></span></h2>
      <div class="mx-faqs__list">{faq}
      </div>
    </div>
  </section>

  <section class="ed-section" id="prices" data-tone="light" aria-labelledby="prices-title">
    <div class="ed-wrap">
      <h2 class="pg-h2" id="prices-title">Price list<span class="mx-stop" data-dot></span></h2>
      <p class="sd-intro">{E(PRICE_NOTE)}</p>
      <div class="sd-table" tabindex="0" role="region" aria-labelledby="prices-title">
        <table>
          <thead><tr><th scope="col">Service or package</th><th scope="col">Service line</th><th scope="col">Timeline</th><th scope="col">Price, before tax</th></tr></thead>
          <tbody>{rows}
          </tbody>
        </table>
      </div>
    </div>
  </section>

  <section class="pg-band" data-dot="section" data-tone="orange" aria-labelledby="band-title">
    <div class="ed-wrap">
      <h2 id="band-title">Tell us what you need<span class="mx-stop"></span></h2>
      <p>Tell us your deadline and what you have so far. We reply with a fixed scope, a price and a start date.</p>
      <a class="pg-btn" href="{quote_url()}">Request a quote <span aria-hidden="true">→</span></a>
    </div>
  </section>
</main>

{footer(base)}
</body>
</html>
'''
    # Mark the page's side on <html>, so the site remembers it (js/site.js).
    return out.replace('<html lang="en" class="no-js pg">', f'<html lang="en" class="no-js pg" data-side="{key}">', 1)

if __name__ == '__main__':
    for key in SIDES:
        os.makedirs(os.path.join(ROOT, key), exist_ok=True)
        open(os.path.join(ROOT, key, 'index.html'), 'w').write(page(key))
    print('built business/ and development/')
