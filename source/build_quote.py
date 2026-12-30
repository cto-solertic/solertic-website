"""quote.html (the instant quote) and talk.html (Talk to Solertic).

    python3 -B source/build_quote.py   then source/seo.py

The offers and their prices come from source/offers.py, so the quote always matches the business and development pages.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_work import E, ICONS, ROOT, footer, head, header
import offers
from quote_art import svg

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


# --- The instant quote -------------------------------------------------------------------------
# What people can say they need, in their words. Each line: the offer (source/offers.py), its drawing (source/quote_art.py),
# the need, one short line, and the monthly plan worth offering with it. Names, prices, times and contents come from the offer.
AREAS = [('brand', 'Our Brand', 'Logo, templates, reports', 'What Does Your Brand Need?'), ('web', 'Our Website', 'New sites, stores, accessibility', 'What Do You Need Online?'),
         ('data', 'Our Data', 'Dashboards and automatic reports', 'What Should Your Data Do?'), ('ai', 'AI at Work', 'Assistants, automation, training', 'Where Could AI Help?')]
CARE = ('care', 'Monthly care or design', '', 'What Should We Look After?')
SAY = {('development', 'brand'): ('Our Reports and Materials', 'Publications, factsheets, visibility'), ('development', 'web'): ('Our Website', 'Project sites, resource libraries'),
       ('development', 'data'): ('Our Data', 'Field forms, dashboards, charts'), ('development', 'ai'): ('AI at Work', 'Policies, assistants, automation')}
ASK = {('development', 'brand'): 'What Do You Need Designed?', ('development', 'data'): 'What Does Your Data Need?'}
NEEDS = {
    'business': {
        'brand': [('launch-kit', 'brand', 'A new brand', 'Logo, colors, type and your first templates', ''),
                  ('refresh-and-templates', 'templates', 'A fresher version of our brand', 'A sharper logo and ten templates your staff can use', 'monthly-design'),
                  ('reports-and-accessible-documents', 'report', 'A report or public document', 'Designed, and checked for accessibility', '')],
        'web': [('starter-website-plus-care', 'web', 'A new website', 'Up to 6 pages your staff can update themselves', 'website-care'),
                ('online-stores', 'store', 'An online store', 'Products, payments and shipping, ready for orders', 'website-care'),
                ('accessibility-check-and-fix', 'access', 'An accessible website', 'We test your site, fix issues and test it again', 'website-care')],
        'data': [('dashboard-starter', 'data', 'Our key numbers on one screen', 'A dashboard that updates by itself', 'dashboard-and-ai-care'),
                 ('reporting-autopilot', 'autopilot', 'A report that makes itself', 'Built and sent on schedule', ''),
                 ('public-dashboards', 'public', 'A dashboard for the public', 'Accessible, and on your own website', 'dashboard-and-ai-care')],
        'ai': [('ai-front-desk', 'ai', 'Answers for visitors after hours', 'An assistant that knows your own content', 'dashboard-and-ai-care'),
               ('ai-team-kickstart', 'team', 'A team that uses AI well', 'A workshop, a written policy and ready prompts', ''),
               ('workflow-automation', 'flow', 'One less repetitive task', 'Automated, tested, with alerts if it stops', '')],
        'care': [('website-care', 'web', 'Our website', 'Updates, backups and fixes', ''), ('dashboard-and-ai-care', 'data', 'Our dashboard or AI assistant', 'Regular checks and changes', ''),
                 ('monthly-design', 'templates', 'Our everyday design', 'Social graphics, documents and more', '')]},
    'development': {
        'brand': [('report-design-sprint', 'report', 'A report, designed', 'Up to 32 pages, for print and accessible PDF', ''),
                  ('visibility-kit', 'templates', 'Materials that follow donor rules', 'Logo lockups, banner, slides and a short guide', ''),
                  ('infographics-and-factsheets', 'infographic', 'An infographic or factsheet', 'One result on one clear page', '')],
        'web': [('project-website-in-30-days', 'web', 'A project website', 'Up to 8 pages in two languages', 'hosting-and-care'),
                ('multilingual-low-bandwidth-sites', 'multi', 'A site for slow connections', 'Light pages in up to three languages', 'hosting-and-care'),
                ('resource-portal', 'portal', 'A library of our publications', 'Searchable, with up to 200 documents loaded', 'hosting-and-care')],
        'data': [('dashboard-in-15-days', 'data', 'Our indicators on one screen', 'A dashboard for managers and donors', 'dashboard-and-assistant-care'),
                 ('data-system-setup', 'system', 'Digital data collection', 'KoboToolbox or ODK forms that feed a dashboard', 'dashboard-and-assistant-care'),
                 ('data-visualization-for-reports', 'viz', 'Charts and maps for a report', 'Up to ten, in your style', '')],
        'ai': [('responsible-ai-starter', 'policy', 'Clear rules for using AI', 'A policy, a risk register and staff sessions', ''),
               ('knowledge-assistant-pilot', 'know', 'Answers from our own documents', 'An assistant that shows its sources', 'dashboard-and-assistant-care'),
               ('reporting-automation', 'draft', 'Routine reports, drafted for us', 'From your data, approved by a person', '')],
        'care': [('hosting-and-care', 'web', 'Our website', 'Hosting, updates and backups', ''), ('dashboard-and-assistant-care', 'data', 'Our dashboard or assistant', 'Regular checks and changes', '')]},
}
# The one lighter version of an offer that can take its place in the quote.
LIGHTER = {'launch-kit': 'Logo and Brand Identity', 'refresh-and-templates': 'Brand Refresh and Templates', 'starter-website-plus-care': 'Website Design and Build', 'accessibility-check-and-fix': 'Accessibility Audit and Fixes',
           'dashboard-starter': 'Business Dashboards', 'ai-team-kickstart': 'AI Training for Teams', 'report-design-sprint': 'Reports and Publications', 'data-system-setup': 'Data Collection Systems (KoboToolbox, ODK)',
           'responsible-ai-starter': 'AI Training for Program Teams'}


def quote_items():
    """Every offer in the quote, and the names of smaller options that lead to one."""
    items, alias = {}, {}
    for k in SIDES:
        full = {slug(x['name']): (x, opts) for ln in offers.COPY[k]['lines'] for x, _, opts in offers.line_offers(k, ln)}
        plans = {slug(m['name']): m for m in offers.monthly(k)}
        used = [n[0] for needs in NEEDS[k].values() for n in needs]
        missing = (set(full) | {s for s, m in plans.items() if 'a month' in m['price']}) ^ set(used)
        assert not missing, f'{k}: the quote and source/offers.py do not have the same offers: {missing}'
        for area, needs in NEEDS[k].items():
            for sid, art, _, _, care in needs:
                if area == 'care':
                    m = plans[sid]
                    items[f'{k}:{sid}'] = dict(area=area, art=art, name=m['name'], time='', has=m['lead'], month=True, **price(m['price']))
                    for show, _, _, name in m['rows']: alias[f'{k}:{slug(name)}'] = [f'{k}:{sid}', 0]
                    continue
                x, opts = full[sid]
                has = x.get('included') or x['get']
                it = dict(area=area, art=art, name=x['name'], time=x['timeline'].rstrip('.'), has=', '.join([has[0]] + [h if re.match(r'[A-Z]{2}|[A-Z][a-z]+[A-Z]|Shopify|Website Care', h) else h[0].lower() + h[1:] for h in has[1:]]) + '.', month=False, care=care, **price(x['price']))
                it['after'] = any('3 months of' in h for h in has)
                for o, say in opts:
                    light = o['name'] == LIGHTER.get(sid)
                    if light: it['light'] = dict(name=o['name'], has=say, time=o.get('timeline', '').rstrip('.'), **price(o['price']))
                    alias[f'{k}:{slug(o["name"])}'] = [f'{k}:{sid}', int(light)]
                items[f'{k}:{sid}'] = it
    return items, alias


def quote_page():
    items, alias = quote_items()
    tick = '<svg class="qt-tick" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12.5 9.5 18 20 6.5"/></svg>'
    tile = lambda kind, name, value, art, big, small='', cls='': f"""
            <label class="qt-tile {cls}" data-art="{art}"><input type="{kind}" name="{name}" value="{E(value)}"><span class="qt-tile__words"><b>{E(big)}</b>{f'<small>{E(small)}</small>' if small else ''}</span>{svg(art) if art else ''}{tick if kind == 'checkbox' else ''}</label>"""
    who = ''.join(tile('radio', 'for', k, k, n, s) for k, (n, s) in SIDES.items())
    steps, asks = '', {}
    for k in SIDES:
        areas = [(a, *SAY.get((k, a), (n, s))) for a, n, s, _ in AREAS]
        steps += f"""
        <fieldset class="qt-step" data-step="{k}:what" hidden><legend class="qt-legend">What are you working on?</legend>
          <div class="qt-tiles qt-tiles--four">{''.join(tile('checkbox', f'area-{k}', a, {'brand': 'report' if k == 'development' else 'brand'}.get(a, a), n, s) for a, n, s in areas)}{tile('checkbox', f'area-{k}', 'care', 'care', CARE[1], cls='qt-tile--slim')}{tile('checkbox', f'area-{k}', 'help', 'help', 'Not sure yet', cls='qt-tile--slim')}
          </div>
        </fieldset>"""
        for a, _, _, ask in AREAS + [CARE]:
            ask = asks[f'{k}:{a}'] = ASK.get((k, a), ask)
            steps += f"""
        <fieldset class="qt-step" data-step="{k}:{a}" hidden><legend class="qt-legend">{E(ask)}</legend>
          <div class="qt-tiles qt-tiles--rows">{''.join(tile('radio', f'item-{k}-{a}', f'{k}:{sid}', art, need, say) for sid, art, need, say, _ in NEEDS[k][a])}
          </div>
        </fieldset>"""
    when = ''.join(tile('radio', 'when', w, art, w) for w, art in zip(WHEN, ('now', 'soon', 'later')))
    arts = {a: svg(a) for a in ['business', 'development', 'care', 'help', *{i['art'] for i in items.values()}, 'ai']}
    body = f"""  <section class="qt" data-tone="light" aria-labelledby="qt-title">
    <div class="qt-side">
      <div class="qt-fill" aria-hidden="true"></div>
      <div class="qt-bar" role="progressbar" aria-label="Your quote" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><i></i><b></b></div>
      <div class="qt-head">
        <h1 id="qt-title" tabindex="-1">Your Price in About a Minute</h1>
        <p class="qt-say">A few quick taps. No email needed to see it.</p>
      </div>
      <div class="qt-board" aria-hidden="true"></div>
      <div class="qt-sum" hidden>
        <p class="qt-total"><span class="qt-from"></span><span class="qt-num"></span></p>
        <p class="qt-month"></p>
        <div class="qt-cur" role="group" aria-label="Currency"><button type="button" data-cur="cad" aria-pressed="true">CAD</button><button type="button" data-cur="usd" aria-pressed="false">USD</button></div>
      </div>
      <p class="qt-live" role="status" aria-live="polite"></p>
    </div>

    <form class="qt-main" action="/api/quote" method="post" novalidate data-mailto="hello@solertic.com">
      <noscript><p class="qt-no">The instant quote needs JavaScript. You can <a href="contact.html">send us a brief</a> instead, and we reply with a fixed price.</p></noscript>
      <div class="qt-steps">
        <fieldset class="qt-step" data-step="for"><legend class="qt-legend">Who is it for?</legend>
          <div class="qt-tiles qt-tiles--two">{who}
          </div>
        </fieldset>{steps}
        <fieldset class="qt-step" data-step="when" hidden><legend class="qt-legend">When do you need it?</legend>
          <div class="qt-tiles qt-tiles--rows">{when}
          </div>
        </fieldset>
        <fieldset class="qt-step qt-price" data-step="price" hidden><legend class="qt-legend">Your quote, and where to send it</legend>
          <ul class="qt-lines" role="list"></ul>
          <div class="qt-fields">
            <div class="pg-field"><label for="q-name">Your name</label><input id="q-name" name="name" type="text" autocomplete="name" required></div>
            <div class="pg-field"><label for="q-email">Work email</label><input id="q-email" name="email" type="email" autocomplete="email" required></div>
            <button type="button" class="qt-more" aria-expanded="false" aria-controls="q-more">Add your organization or a note</button>
            <div class="qt-extra" id="q-more" hidden>
              <div class="pg-field"><label for="q-org">Organization</label><input id="q-org" name="org" type="text" autocomplete="organization"></div>
              <div class="pg-field"><label for="q-note">Anything we should know?</label><input id="q-note" name="note" type="text" maxlength="1000"></div>
            </div>
          </div>
          <div class="qt-trap" aria-hidden="true"><label for="q-website">Leave this empty</label><input id="q-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
          <div class="qt-check" data-turnstile="0x4AAAAAAG06BEKjRWaPKVYo"></div>
          <p class="qt-note">Starting prices, before tax. Please leave out passwords and confidential details. <a href="privacy.html">Privacy Policy</a></p>
        </fieldset>
        <div class="qt-step qt-done" data-step="done" hidden>
          <p class="qt-done__text"></p>
          <ol class="qt-next3" role="list"><li>{tick}<span>Your request, sent</span></li><li><i></i><span>A fixed written quote by email, in less than 24 hours</span></li><li><i></i><span>You say yes, and we start</span></li></ol>
          <div class="qt-done__acts"><a class="pg-btn" href="talk.html">Talk to Solertic <span aria-hidden="true">→</span></a><a class="sv-link" href="work.html">See our work</a></div>
        </div>
      </div>
      <div class="qt-foot" hidden>
        <button type="button" class="qt-back"><span aria-hidden="true">←</span> <span class="qt-back__word">Back</span></button>
        <p class="qt-strip" aria-hidden="true"><span class="qt-minis"></span><span class="qt-strip__num"></span></p>
        <p class="qt-error" role="alert"></p>
        <button type="button" class="pg-btn qt-next" hidden>Next</button>
      </div>
    </form>
    <script type="application/json" id="qt-data">{json.dumps({'items': items, 'alias': alias, 'asks': asks, 'arts': arts}, separators=(',', ':')).replace('</', '<' + chr(92) + '/')}</script>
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
