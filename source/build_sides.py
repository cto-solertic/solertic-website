#!/usr/bin/env python3
"""Builds the two audience pages, business/index.html and development/index.html.

The words come from the final website copy (Solertic Website Copy, December 15, 2026):
source/copy_sides.json, made by source/extract_copy.py from the .docx. Templates are left
out until there is a place to buy them. Run:

    python3 source/build_sides.py
"""
import json, os, re, html
from urllib.parse import quote
from build_work import ROOT, head, header, footer

E = lambda s: html.escape(s or '', quote=True)
COPY = json.load(open(os.path.join(ROOT, 'source', 'copy_sides.json')))
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', s.lower().replace('+', ' plus ')).strip('-')
dot = lambda s: (s or '').rstrip('.')
price = lambda s: dot(s).replace(', before tax', '')

PRICE_NOTE = 'Starting prices, before tax. A written quote confirms the final price.'
NOTES = {
  'Websites and Managed Care': 'We test against WCAG 2.1 Level AA and give you a dated report. This is a test record, not legal advice.',
  'AI Integration and Automation': 'A person reviews AI output before it reaches you. We do not put confidential data into public AI tools without written agreement.',
}

SIDES = {
  'business': {
    'menu': 'Business',
    'meta_title': 'Design, Web, Data and AI for Business | Solertic',
    'desc': 'One team for brand, websites, dashboards and AI, for businesses and the public sector in Canada and the United States. Fixed prices in CAD and USD.',
    'other': ('development', 'Working in international development?', 'See our development services'),
  },
  'development': {
    'menu': 'NGOs and development',
    'meta_title': 'Design, Web, Data and AI for NGOs and the UN | Solertic',
    'desc': 'One team for reports, websites, MEAL dashboards and responsible AI, for NGOs, UN agencies and donor-funded projects. Fixed prices in USD.',
    'other': ('business', 'Working with a business or public body?', 'See our business services'),
  },
}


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

    who = ''.join(f'''
        <article class="sd-who__item" data-draw>
          <h3>{E(w['name'])}</h3>
          <p class="sd-who__head">{E(w['headline'])}</p>
          <p>{E(w['description'])}</p>
          <p class="sd-for"><span>Good starting points</span> {link_list(w['good_starting_points'])}</p>
        </article>''' for w in c['who'])

    def service(s):
        get = ''.join(f'<li>{E(x)}</li>' for x in s['get'])
        return f'''
            <article class="sd-svc" id="{slug(s['name'])}" data-draw>
              <h4>{E(s['name'])}</h4>
              <p class="sd-svc__tag">{E(s['tagline'])}</p>
              <p class="sd-meta"><span>{E(dot(s['timeline']))}</span><span class="sd-price">{E(price(s['price']))}</span></p>
              <details class="sd-more">
                <summary>See what is included</summary>
                <p>{E(s['full_description'])}</p>
                <ul>{get}</ul>
                <p class="sd-for"><span>Best for</span> {E(dot(s['best_for']))}</p>
              </details>
              <a class="sd-quote" href="{quote_url(s['name'])}" aria-label="{E(s['button'])}">Get a quote <span aria-hidden="true">→</span></a>
            </article>'''

    def package(p):
        inc = ''.join(f'<li>{E(x)}</li>' for x in p['included'])
        exc = ''.join(f'<li>{E(x)}</li>' for x in p['excluded'])
        return f'''
            <article class="sd-pack" id="{slug(p['name'])}">
              <p class="sd-pack__kind">Package</p>
              <h4>{E(p['name'])}</h4>
              <p class="sd-pack__text">{E(p['description'])}</p>
              <p class="sd-meta"><span>{E(dot(p['timeline']))}</span><span class="sd-price">{E(price(p['price']))}</span></p>
              <details class="sd-more">
                <summary>See what is included</summary>
                <div class="sd-pack__lists">
                  <div><p class="sd-sub">Included</p><ul>{inc}</ul></div>
                  <div><p class="sd-sub">Not included</p><ul>{exc}</ul></div>
                </div>
                <p class="sd-for"><span>Good next steps</span> {link_list(p['good_next_steps'])}</p>
              </details>
              <a class="sd-book" href="{quote_url('Package: ' + p['name'])}">{E(p['button'])} <span aria-hidden="true">→</span></a>
            </article>'''

    def block(ln):
        note = f'\n          <p class="sd-note">{E(NOTES[ln["name"]])}</p>' if ln['name'] in NOTES else ''
        return f'''
        <div class="sd-block" id="{slug(ln['name'])}">
          <div class="sd-line" data-draw>
            <h3><i class="sq" data-dot aria-hidden="true"></i>{E(ln['name'])}</h3>
            <p>{E(ln['full'])}</p>
          </div>
          <div class="sd-packs">{''.join(package(p) for p in ln['packages'])}
          </div>
          <div class="sd-svcs">{''.join(service(s) for s in ln['services'])}
          </div>{note}
        </div>'''
    lines = ''.join(block(ln) for ln in c['lines'])

    def plan(p):
        note = f'\n          <p class="sd-plan__note">{E(p["note"])}</p>' if p.get('note') else ''
        return f'''
        <article class="sd-plan" id="{slug(p['name'])}" data-draw>
          <h3>{E(p['name'])}</h3>
          <p class="sd-for"><span>For</span> {E(dot(p['for']))}</p>
          <p>{E(p['included'])}</p>{f'''
          <p class="sd-price">{E(price(p['price']))}</p>''' if p.get('price') else ''}{note}
        </article>'''
    plans = ''.join(plan(p) for p in c['plans']['items'])

    faq = ''.join(f'''
        <details class="sd-faq">
          <summary>{E(f['q'])}</summary>
          <p>{E(f['a'])}</p>
        </details>''' for f in c['faq'])

    rows = ''.join('\n            <tr>' + ''.join(f'<td>{E(x)}</td>' for x in (r[1], r[0], r[2], r[3])) + '</tr>' for r in c['prices'])

    out = head(base, d['meta_title'], d['desc'], 'img/work/cei-brand/cei-brand_card.jpg') + header(base, d['menu']) + f'''

<main id="main">
  <section class="pg-hero sd-hero" data-tone="light" aria-labelledby="page-title">
    <div class="ed-wrap">
      <h1 class="pg-title sd-title" id="page-title">{E(h['headline'].rstrip('.'))}<span class="mx-stop" data-dot data-dot-at="0.42"></span></h1>
      <div class="cs-hero__foot">
        <p class="cs-lead">{E(h['supporting_text'])}</p>
      </div>
      <p class="sd-actions"><a class="pg-btn" href="{quote_url()}">{E(btn1)} <span aria-hidden="true">→</span></a><a class="sd-link" href="#services">{E(btn2)} <span aria-hidden="true">↓</span></a></p>
      <p class="sd-other">{E(other_q)} <a href="{base}{other_key}/" data-side-pick="{other_key}">{E(other_link)} <span aria-hidden="true">→</span></a></p>
    </div>
  </section>

  <section class="ed-section pg-tight" data-tone="light" aria-labelledby="who-title">
    <div class="ed-wrap">
      <h2 class="pg-h2 pg-h2--spaced" id="who-title">Who we work with<span class="mx-stop" data-dot></span></h2>
      <div class="sd-who sd-who--{len(c['who'])}">{who}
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
    <div class="ed-wrap sd-split">
      <h2 class="pg-h2" id="faq-title">Questions<span class="mx-stop" data-dot></span></h2>
      <div class="sd-faqs">{faq}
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

for key in SIDES:
    os.makedirs(os.path.join(ROOT, key), exist_ok=True)
    open(os.path.join(ROOT, key, 'index.html'), 'w').write(page(key))
print('built business/ and development/')
