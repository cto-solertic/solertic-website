"""quote.html (the instant quote) and talk.html (Talk to Solertic).

    python3 -B source/build_quote.py   then source/seo.py

The offers and their prices come from source/offers.py, so the quote always matches the business and development pages.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_work import E, ICONS, ROOT, footer, head, header
import offers

# The public address of the Microsoft Bookings page (Bookings > Share > Copy link). While it is empty, talk.html offers an email instead.
BOOKINGS_URL = ''

SIDES = {'business': ('Businesses and Government', 'Companies, non-profits, municipalities and public agencies'),
         'development': ('International Development', 'UN agencies, NGOs, foundations and donor-funded projects')}
WHEN = ['As soon as possible', 'In the next three months', 'Later. I am planning ahead']
slug = lambda t: re.sub(r'[^a-z0-9]+', '-', t.lower().replace('+', 'plus')).strip('-')


def price(text):
    """'From CAD 960 / USD 680 plus platform fees, before tax.' -> its parts."""
    num = lambda c: (lambda m: int(m.group(1).replace(',', '')) if m else None)(re.search(c + r' ([\d,]+)', text))
    unit = re.search(r'\b(each|per set|per page)\b', text)
    return {'cad': num('CAD'), 'usd': num('USD'), 'from': text.startswith('From'), 'unit': unit.group(1) if unit else '', 'fees': 'platform fees' in text}


def catalog(key):
    out = []
    for ln in offers.COPY[key]['lines']:
        out.append((ln['name'], [dict(id=slug(x['name']), name=x['name'], time=x['timeline'].rstrip('.'), month=False, **price(x['price']))
                                 for x, _, _ in offers.line_offers(key, ln)]))
    out.append(('Every Month', [dict(id=slug(m['name']), name=m['name'], time='', month=True, **price(m['price']))
                                for m in offers.monthly(key) if 'a month' in m['price']]))
    return out


def page(title, desc, css, js, cls, body, current=''):
    top = head('', title, desc, 'img/feature.jpg', js)
    top = top.replace('<link rel="stylesheet" href="css/work.css">', f'<link rel="stylesheet" href="css/{css}">').replace('class="no-js pg"', f'class="no-js pg {cls}"')
    return top + header('', current) + f'\n\n<main id="main">\n{body}\n</main>\n\n{footer("")}\n</body>\n</html>\n'


def quote_page():
    data = {k: catalog(k) for k in SIDES}
    tick = ICONS['CheckmarkCircle02Icon']
    who = ''.join(f"""
          <label class="qt-who"><input type="radio" name="for" value="{k}"><span class="qt-who__name">{E(n)}</span><span class="qt-who__say">{E(s)}</span><span class="qt-go" aria-hidden="true">→</span></label>""" for k, (n, s) in SIDES.items())
    picks = ''.join(f"""
          <div class="qt-picks" data-for="{k}" hidden>{''.join(f'''
            <div class="qt-group" role="group" aria-label="{E(line)}"><p class="qt-group__name">{E(line)}</p>{''.join(f"""
              <label class="qt-pick"><input type="checkbox" name="item" value="{k}:{i['id']}"><span>{E(i['name'])}</span><i aria-hidden="true">{tick}</i></label>""" for i in items)}
            </div>''' for line, items in groups)}
          </div>""" for k, groups in data.items())
    when = ''.join(f"""
          <label class="qt-when"><input type="radio" name="when" value="{E(w)}"><span>{E(w)}</span><span class="qt-go" aria-hidden="true">→</span></label>""" for w in WHEN)
    flat = {f'{k}:{i["id"]}': i for k, groups in data.items() for _, items in groups for i in items}
    alias = {}
    for k in SIDES:   # links that name a smaller option open with the offer it belongs to
        for ln in offers.COPY[k]['lines']:
            for x, _, opts in offers.line_offers(k, ln):
                for o, _ in opts: alias[f'{k}:{slug(o["name"])}'] = f'{k}:{slug(x["name"])}'
    body = f"""  <section class="qt" data-tone="light" aria-labelledby="qt-title">
    <div class="qt-side">
      <div class="qt-fill" aria-hidden="true"></div>
      <div class="qt-bar" role="progressbar" aria-label="Your quote" aria-valuemin="1" aria-valuemax="4" aria-valuenow="1"><i></i></div>
      <div class="qt-head">
        <h1 id="qt-title" tabindex="-1">Your Price in About a Minute</h1>
        <p class="qt-say">Four quick steps. You see the price before you give us your name.</p>
      </div>
      <div class="qt-sum" hidden>
        <p class="qt-sum__label">Your estimate</p>
        <p class="qt-total"><span class="qt-from"></span><span class="qt-num"></span></p>
        <p class="qt-month"></p>
        <div class="qt-cur" role="group" aria-label="Currency"><button type="button" data-cur="cad" aria-pressed="true">CAD</button><button type="button" data-cur="usd" aria-pressed="false">USD</button></div>
      </div>
      <p class="qt-live" role="status" aria-live="polite"></p>
    </div>

    <form class="qt-main" action="/api/quote" method="post" novalidate data-mailto="hello@solertic.com">
      <noscript><p class="qt-no">The instant quote needs JavaScript. You can <a href="contact.html">send us a brief</a> instead, and we reply with a fixed price.</p></noscript>
      <div class="qt-steps">
        <fieldset class="qt-step" data-step="1"><legend class="qt-legend">Who is it for?</legend>
          <div class="qt-pair">{who}
          </div>
        </fieldset>
        <fieldset class="qt-step" data-step="2" hidden><legend class="qt-legend">What do you need?</legend>{picks}
          <label class="qt-pick qt-pick--help"><input type="checkbox" name="help" value="yes"><span>I am not sure yet. Help me choose</span><i aria-hidden="true">{tick}</i></label>
        </fieldset>
        <fieldset class="qt-step" data-step="3" hidden><legend class="qt-legend">When do you need it?</legend>
          <div class="qt-list">{when}
          </div>
        </fieldset>
        <fieldset class="qt-step" data-step="4" hidden><legend class="qt-legend">Where should we send it?</legend>
          <ul class="qt-lines" role="list"></ul>
          <div class="qt-fields">
            <div class="pg-field"><label for="q-name">Your name</label><input id="q-name" name="name" type="text" autocomplete="name" required></div>
            <div class="pg-field"><label for="q-email">Work email</label><input id="q-email" name="email" type="email" autocomplete="email" required></div>
            <div class="pg-field"><label for="q-org">Organization</label><input id="q-org" name="org" type="text" autocomplete="organization"></div>
            <div class="pg-field"><label for="q-note">Anything we should know?</label><input id="q-note" name="note" type="text" maxlength="1000"></div>
          </div>
          <div class="qt-trap" aria-hidden="true"><label for="q-website">Leave this empty</label><input id="q-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
          <div class="qt-check" data-turnstile="0x4AAAAAAG06BEKjRWaPKVYo"></div>
          <p class="qt-note">Starting prices, before tax. Please leave out passwords and confidential details. <a href="privacy.html">Privacy Policy</a></p>
        </fieldset>
        <div class="qt-step qt-done" data-step="5" hidden>
          <p class="qt-done__text"></p>
          <div class="qt-done__acts"><a class="pg-btn" href="talk.html">Talk to Solertic <span aria-hidden="true">→</span></a><a class="sv-link" href="work.html">See our work</a></div>
        </div>
      </div>
      <div class="qt-foot">
        <button type="button" class="qt-back" hidden>Back</button>
        <p class="qt-error" role="alert"></p>
        <button type="button" class="pg-btn qt-next" hidden>Next</button>
      </div>
    </form>
    <script type="application/json" id="qt-data">{json.dumps({'items': flat, 'alias': alias}, separators=(',', ':'))}</script>
  </section>"""
    return page('Instant Quote | Solertic', 'Pick what you need and see a starting price in about a minute. We confirm it with a fixed written quote.', 'quote.css',
                '\n<script src="js/quote.js" defer></script>', 'pg-quote', body).replace('\n<script src="js/page.js" defer></script>', '')


def talk_page():
    mail = 'mailto:hello@solertic.com?subject=Talk%20to%20Solertic&amp;body=Hello%2C%0A%0AI%20would%20like%20to%20talk%20about%3A%0A%0ATimes%20that%20suit%20me%20%28and%20my%20time%20zone%29%3A%0A'
    if BOOKINGS_URL:
        box = f'<iframe class="tk-book" src="{E(BOOKINGS_URL)}" title="Choose a time to talk to Solertic" loading="eager"></iframe>'
        side = f'<a class="sv-link" href="{E(BOOKINGS_URL)}" target="_blank" rel="noopener">Open the calendar in a new tab</a>'
    else:
        box = f"""<div class="tk-mail"><h2>Send Us Two or Three Times That Suit You</h2>
        <p>Add your time zone and a line about the project. We reply with a calendar invitation.</p>
        <a class="pg-btn" href="{mail}">Email us your times <span aria-hidden="true">→</span></a></div>"""
        side = ''
    body = f"""  <section class="tk" data-tone="light" aria-labelledby="page-title">
    <div class="tk-side">
      <h1 id="page-title">Talk to Solertic</h1>
      <p class="tk-say">Tell us what you are working on, and ask us anything.</p>
      <ul class="tk-links" role="list"><li><a href="quote.html">Get an instant quote</a></li><li><a href="contact.html">Send a written brief</a></li><li><a href="mailto:hello@solertic.com">hello@solertic.com</a></li></ul>
      {side}
    </div>
    <div class="tk-main">{box}</div>
  </section>"""
    return page('Talk to Solertic', 'Choose a time to talk with the Solertic team about your brand, website, data or AI project.', 'quote.css', '', 'pg-talk', body).replace('\n<script src="js/page.js" defer></script>', '')


if __name__ == '__main__':
    for name, text in (('quote.html', quote_page()), ('talk.html', talk_page())):
        open(os.path.join(ROOT, name), 'w').write(text)
    print('built quote.html and talk.html')
