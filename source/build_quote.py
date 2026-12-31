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
# Whose calendars it shows, 30 minutes at a time. The staff in Bookings must be the same people.
HOSTS = [('anosha-nazari', 'Anosha Nazari', 'Chief Executive Officer'), ('sami-nazari', 'Sami Nazari', 'Chief Technology Officer')]

SIDES = {'business': ('Business or Public Agency', 'Companies, non-profits, municipalities and public agencies'),
         'development': ('Development Organization', 'UN agencies, NGOs, foundations and donor-funded projects')}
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
# What people can say they need, in their words. Each line: the offer (source/offers.py), the need, one short line, and
# the monthly plan worth offering with it. Names, prices, times and contents come from the offer.
AREAS = [('brand', 'Our Brand', 'Logo, templates, reports', 'What Does Your Brand Need?'), ('web', 'Our Website', 'New sites, stores, accessibility', 'What Do You Need Online?'),
         ('data', 'Our Data', 'Dashboards and automatic reports', 'What Should Your Data Do?'), ('ai', 'AI at Work', 'Assistants, automation, training', 'Where Could AI Help?')]
CARE = ('care', 'Monthly Care', 'Website, dashboard or everyday design', 'What Should We Look After?')
SAY = {('development', 'brand'): ('Our Reports and Materials', 'Publications, factsheets, visibility'), ('development', 'web'): ('Our Website', 'Project sites, resource libraries'),
       ('development', 'data'): ('Our Data', 'Field forms, dashboards, charts'), ('development', 'ai'): ('AI at Work', 'Policies, assistants, automation')}
ASK = {('development', 'brand'): 'What Do You Need Designed?', ('development', 'data'): 'What Does Your Data Need?'}
NEEDS = {
    'business': {
        'brand': [('launch-kit', 'A new brand', 'Logo, colors, type and your first templates', ''),
                  ('refresh-and-templates', 'A fresher version of our brand', 'A sharper logo and ten templates your staff can use', 'monthly-design'),
                  ('reports-and-accessible-documents', 'A report or public document', 'Designed, and checked for accessibility', '')],
        'web': [('starter-website-plus-care', 'A new website', 'Up to 6 pages your staff can update themselves', 'website-care'),
                ('online-stores', 'An online store', 'Products, payments and shipping, ready for orders', 'website-care'),
                ('accessibility-check-and-fix', 'An accessible website', 'We test your site, fix issues and test it again', 'website-care')],
        'data': [('dashboard-starter', 'Our key numbers on one screen', 'A dashboard that updates by itself', 'dashboard-and-ai-care'),
                 ('reporting-autopilot', 'A report that makes itself', 'Built and sent on schedule', ''),
                 ('public-dashboards', 'A dashboard for the public', 'Accessible, and on your own website', 'dashboard-and-ai-care')],
        'ai': [('ai-front-desk', 'Answers for visitors after hours', 'An assistant that knows your own content', 'dashboard-and-ai-care'),
               ('ai-team-kickstart', 'A team that uses AI well', 'A workshop, a written policy and ready prompts', ''),
               ('workflow-automation', 'One less repetitive task', 'Automated, tested, with alerts if it stops', '')],
        'care': [('website-care', 'Our website', 'Updates, backups and fixes', ''), ('dashboard-and-ai-care', 'Our dashboard or AI assistant', 'Regular checks and changes', ''),
                 ('monthly-design', 'Our everyday design', 'Social graphics, documents and more', '')]},
    'development': {
        'brand': [('report-design-sprint', 'A report, designed', 'Up to 32 pages, for print and accessible PDF', ''),
                  ('visibility-kit', 'Materials that follow donor rules', 'Logo lockups, banner, slides and a short guide', ''),
                  ('infographics-and-factsheets', 'An infographic or factsheet', 'One result on one clear page', '')],
        'web': [('project-website-in-30-days', 'A project website', 'Up to 8 pages in two languages', 'hosting-and-care'),
                ('multilingual-low-bandwidth-sites', 'A site for slow connections', 'Light pages in up to three languages', 'hosting-and-care'),
                ('resource-portal', 'A library of our publications', 'Searchable, with up to 200 documents loaded', 'hosting-and-care')],
        'data': [('dashboard-in-15-days', 'Our indicators on one screen', 'A dashboard for managers and donors', 'dashboard-and-assistant-care'),
                 ('data-system-setup', 'Digital data collection', 'KoboToolbox or ODK forms that feed a dashboard', 'dashboard-and-assistant-care'),
                 ('data-visualization-for-reports', 'Charts and maps for a report', 'Up to ten, in your style', '')],
        'ai': [('responsible-ai-starter', 'Clear rules for using AI', 'A policy, a risk register and staff sessions', ''),
               ('knowledge-assistant-pilot', 'Answers from our own documents', 'An assistant that shows its sources', 'dashboard-and-assistant-care'),
               ('reporting-automation', 'Routine reports, drafted for us', 'From your data, approved by a person', '')],
        'care': [('hosting-and-care', 'Our website', 'Hosting, updates and backups', ''), ('dashboard-and-assistant-care', 'Our dashboard or assistant', 'Regular checks and changes', '')]},
}
# One small Hugeicon beside each answer (add new ones in source/hugeicons.py). The price screen reuses the one of what was picked.
ICON = {'business': 'Building03', 'development': 'Globe', 'brand': 'PaintBoard', 'web': 'Browser', 'data': 'Analytics01', 'ai': 'AiMagic', 'care': 'CustomerSupport',
        'launch-kit': 'PenTool03', 'refresh-and-templates': 'MagicWand01', 'reports-and-accessible-documents': 'File02', 'starter-website-plus-care': 'Laptop', 'online-stores': 'ShoppingBag01',
        'accessibility-check-and-fix': 'UniversalAccess', 'dashboard-starter': 'DashboardSquare01', 'reporting-autopilot': 'FileSync', 'public-dashboards': 'PresentationBarChart01',
        'ai-front-desk': 'AiChat02', 'ai-team-kickstart': 'Mentoring', 'workflow-automation': 'WorkflowSquare01', 'website-care': 'Browser', 'dashboard-and-ai-care': 'Analytics01', 'monthly-design': 'PaintBrush04',
        'report-design-sprint': 'File02', 'visibility-kit': 'Megaphone01', 'infographics-and-factsheets': 'Infographic', 'project-website-in-30-days': 'Laptop', 'multilingual-low-bandwidth-sites': 'Wifi01',
        'resource-portal': 'Library', 'dashboard-in-15-days': 'DashboardSquare01', 'data-system-setup': 'SmartPhone01', 'data-visualization-for-reports': 'PieChart', 'responsible-ai-starter': 'SecurityCheck',
        'knowledge-assistant-pilot': 'FileSearch', 'reporting-automation': 'FilePen', 'hosting-and-care': 'Browser', 'dashboard-and-assistant-care': 'Analytics01',
        WHEN[0]: 'Flash', WHEN[1]: 'Calendar03', WHEN[2]: 'Clock01'}
ico = lambda name: ICONS[name + 'Icon']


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
            for sid, _, _, care in needs:
                if area == 'care':
                    m = plans[sid]
                    items[f'{k}:{sid}'] = dict(area=area, name=m['name'], time='', has=m['lead'], month=True, **price(m['price']))
                    for show, _, _, name in m['rows']: alias[f'{k}:{slug(name)}'] = [f'{k}:{sid}', 0]
                    continue
                x, opts = full[sid]
                has = x.get('included') or x['get']
                it = dict(area=area, name=x['name'], time=x['timeline'].rstrip('.'), has=', '.join([has[0]] + [h if re.match(r'[A-Z]{2}|[A-Z][a-z]+[A-Z]|Shopify|Website Care', h) else h[0].lower() + h[1:] for h in has[1:]]) + '.', month=False, care=care, **price(x['price']))
                it['after'] = any('3 months of' in h for h in has)
                for o, say in opts:
                    light = o['name'] == LIGHTER.get(sid)
                    if light: it['light'] = dict(name=o['name'], has=say, time=o.get('timeline', '').rstrip('.'), **price(o['price']))
                    alias[f'{k}:{slug(o["name"])}'] = [f'{k}:{sid}', int(light)]
                items[f'{k}:{sid}'] = it
    return items, alias


def quote_page():
    items, alias = quote_items()
    tick = '<svg class="qt-tick" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5 10 17.5 19.5 7"/></svg>'
    def choice(kind, name, value, big, small=''):
        return f"""
            <label class="qt-row"><input type="{kind}" name="{name}" value="{E(value)}"><span class="qt-ico">{ico(ICON[value.split(":")[-1]])}</span><span><b>{E(big)}</b>{f'<small>{E(small)}</small>' if small else ''}</span><i>{tick if kind == 'checkbox' else '<span aria-hidden="true">→</span>'}</i></label>"""
    def step(sid, title, say, body, hidden=True):
        return f"""
        <fieldset class="qt-step" data-step="{sid}" data-title="{E(title)}" data-say="{E(say)}"{' hidden' if hidden else ''}><legend class="qt-hide">{E(title)}</legend>{body}
        </fieldset>"""
    rows = lambda x: f"""
          <div class="qt-rows">{x}
          </div>"""
    steps = step('for', 'Your Price in About a Minute', 'No email needed to see it. I am with a…', rows(''.join(choice('radio', 'for', k, n, t) for k, (n, t) in SIDES.items())), False)
    for k in SIDES:
        areas = [(a, *SAY.get((k, a), (n, t))) for a, n, t, _ in AREAS] + [CARE[:3]]
        if k == 'development': areas[-1] = (areas[-1][0], areas[-1][1], 'Website hosting, dashboard or assistant')
        steps += step(f'{k}:what', 'What Do You Need Help With?', 'Pick one or more.', rows(''.join(choice('checkbox', f'area-{k}', *a) for a in areas)) + """
          <button type="button" class="qt-link qt-unsure">""" + ico('Bulb') + """Not sure yet? Let us suggest something</button>""")
        for a, _, _, ask in AREAS + [CARE]:
            steps += step(f'{k}:{a}', ASK.get((k, a), ask), 'Pick the closest one.', rows(''.join(choice('radio', f'item-{k}-{a}', f'{k}:{sid}', need, say) for sid, need, say, _ in NEEDS[k][a])))
    steps += step('when', 'When Do You Need It?', 'Last question.', rows(''.join(choice('radio', 'when', w, w) for w in WHEN)))
    body = f"""  <section class="qt" data-tone="light" aria-labelledby="qt-title">
    <form class="qt-sheet" action="/api/quote" method="post" novalidate data-mailto="hello@solertic.com">
      <div class="qt-bar" role="progressbar" aria-label="Your quote" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><i></i></div>
      <div class="qt-head">
        <h1 id="qt-title" tabindex="-1">Your Price in About a Minute</h1>
        <p class="qt-say">No email needed to see it. I am with a…</p>
      </div>
      <noscript><p class="qt-no">The instant quote needs JavaScript. You can <a href="contact.html">send us a brief</a> instead, and we reply with a fixed price.</p></noscript>
      <div class="qt-steps">{steps}
        <fieldset class="qt-step" data-step="price" data-title="Here Is Your Price" data-say="" hidden><legend class="qt-hide">Your price, and where to send the quote</legend>
          <div class="qt-price">
            <div class="qt-sum">
              <p class="qt-total"><span class="qt-from"></span><span class="qt-num"></span></p>
              <p class="qt-month"></p>
              <button type="button" class="qt-link qt-cur"></button>
              <ul class="qt-lines" role="list"></ul>
            </div>
            <div class="qt-ask">
              <h2>Want It in Writing?</h2>
              <p class="qt-ask__say">We reply with a fixed quote in less than 24 hours.</p>
              <div class="pg-field qt-field"><label for="q-name">Your name</label>{ico("User")}<input id="q-name" name="name" type="text" autocomplete="name" required></div>
              <div class="pg-field qt-field"><label for="q-email">Work email</label>{ico("Mail01")}<input id="q-email" name="email" type="email" autocomplete="email" required></div>
              <button type="button" class="qt-link qt-more" aria-expanded="false" aria-controls="q-more">Add a note</button>
              <div class="pg-field" id="q-more" hidden><label for="q-note">Anything we should know?</label><input id="q-note" name="note" type="text" maxlength="1000"></div>
              <div class="qt-hide" aria-hidden="true"><label for="q-website">Leave this empty</label><input id="q-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>
              <div class="qt-check" data-turnstile="0x4AAAAAAG06BEKjRWaPKVYo"></div>
              <button type="button" class="pg-btn qt-send">Send me the quote</button>
              <p class="qt-error" role="alert"></p>
              <p class="qt-note"><span>Prices are before tax. </span>Please leave out passwords and confidential details. <a href="privacy.html">Privacy Policy</a></p>
            </div>
          </div>
        </fieldset>
        <div class="qt-step" data-step="done" data-title="Thank You" data-say="" hidden>
          <ol class="qt-after" role="list"><li>{tick}<span>Your request is with us</span></li><li><i>{ico("Mail01")}</i><span>A fixed written quote by email, in less than 24 hours</span></li><li><i>{ico("Rocket01")}</i><span>You say yes, and we start</span></li></ol>
          <p class="qt-done"><a class="pg-btn" href="talk.html">Talk to Solertic <span aria-hidden="true">→</span></a><a class="qt-link" href="work.html">See our work</a></p>
        </div>
      </div>
      <div class="qt-foot" hidden><button type="button" class="qt-back"><span aria-hidden="true">←</span> Back</button><button type="button" class="pg-btn qt-next" hidden>Continue</button></div>
      <p class="qt-hide qt-live" role="status" aria-live="polite"></p>
    </form>
    <script type="application/json" id="qt-data">{json.dumps({'items': items, 'alias': alias}, separators=(',', ':')).replace('</', '<' + chr(92) + '/')}</script>
  </section>"""
    return page('Instant Quote | Solertic', 'Answer a few quick questions and see a starting price in about a minute. We confirm it with a fixed written quote.', 'quote.css',
                '\n<script src="js/quote.js" defer></script>', 'pg-quote', body).replace('\n<script src="js/page.js" defer></script>', '')


def talk_page():
    mail = 'mailto:hello@solertic.com?subject=Talk%20to%20Solertic&amp;body=Hello%2C%0A%0AI%20would%20like%20to%20talk%20about%3A%0A%0ATimes%20that%20suit%20me%20%28and%20my%20time%20zone%29%3A%0A'
    who = ''.join(f'<li><img src="img/team/{s}-bw.webp" width="720" height="900" alt="" decoding="async"><p><b>{n}</b>{r}</p></li>' for s, n, r in HOSTS)
    if BOOKINGS_URL:
        assert re.match(r'https://(outlook\.office(365)?\.com|outlook\.cloud\.microsoft|book\.ms)/', BOOKINGS_URL), 'BOOKINGS_URL is not a Microsoft Bookings address (see frame-src in _headers)'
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
      <p class="tk-say">Take 30 minutes with our CEO or our CTO. Tell us what you are working on, and ask us anything.</p>
      <ul class="tk-who" role="list">{who}</ul>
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
