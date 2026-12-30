"""What the business and development pages sell, kept short: three offers for each service line and three monthly ones,
each with one price in view. The words and prices come from source/copy_sides.json.

Where a package and a service there cover the same work, only the package is an offer. A service that is really a smaller,
larger or partial version of an offer is one of its options: it is listed, with its price, only once the offer is open.
"""
import json, os, re

COPY = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'copy_sides.json')))

# line -> [(package or service, [(service, what is different about it)])]
OFFERS = {
  'business': {
    'Brand and Design': [
      ('Launch Kit', [('Logo and Brand Identity', 'The logo, colors, type and brand guide, without the templates.')]),
      ('Refresh and Templates', [('Brand Refresh and Templates', 'Six templates instead of ten.')]),
      ('Reports and Accessible Documents', [])],
    'Websites and Managed Care': [
      ('Starter Website + Care', [('Website Design and Build', 'Up to 8 pages designed around your content, without the months of care.')]),
      ('Online Stores', []),
      ('Accessibility Check and Fix', [('Accessibility Audit and Fixes', 'An audit, fixes and a retest report, quoted to the size of your site.')])],
    'Data Systems and Dashboards': [
      ('Dashboard Starter', [('Business Dashboards', 'One dashboard, without the data cleanup.'),
                             ('Data Connections and Cleanup', 'Up to 3 sources connected, cleaned and documented, without a dashboard.')]),
      ('Reporting Autopilot', []),
      ('Public Dashboards', [])],
    'AI Integration and Automation': [
      ('AI Front Desk', []),
      ('AI Team Kickstart', [('AI Training for Teams', 'The half-day workshop on its own.'),
                             ('AI Policy and Readiness', 'The policy, the tools list and five ranked uses, without the workshop.')]),
      ('Workflow Automation', [])],
  },
  'development': {
    'Brand and Design': [
      ('Report Design Sprint', [('Reports and Publications', 'Layout of up to 24 pages.'),
                                ('Multilingual Layout', 'Your translated text laid out, including right-to-left scripts.')]),
      ('Visibility Kit', []),
      ('Infographics and Factsheets', [])],
    'Websites and Managed Care': [
      ('Project Website in 30 Days', []),
      ('Multilingual, Low-Bandwidth Sites', []),
      ('Resource Portal', [])],
    'Data Systems and Dashboards': [
      ('Dashboard in 15 Days', [('Dashboard Training and Handover', 'Two live sessions, a recorded walkthrough and an update guide.')]),
      ('Data System Setup', [('Data Collection Systems (KoboToolbox, ODK)', 'Up to 5 forms with an export, without the flow to a dashboard.')]),
      ('Data Visualization for Reports', [])],
    'AI Integration and Automation': [
      ('Responsible AI Starter', [('AI Training for Program Teams', 'One remote half-day session for up to 20 people.')]),
      ('Knowledge Assistant Pilot', []),
      ('Reporting Automation', [])],
  },
}

# Every month: name, its line, its price in view (the lowest of its plans), the plans (service or plan, name to show, what it covers).
MONTHLY = {
  'business': [
    ('Website Care', 'Updates, backups and fixes, so you never have to think about them.', 'From CAD 119 / USD 84 a month',
     [('Website Care: Essential', 'Essential', None), ('Website Care: Plus', 'Plus', None), ('Website Care: Public Sector', 'Public Sector', None)]),
    ('Dashboard and AI Care', 'Regular checks on the dashboard or assistant we built for you.', 'From CAD 96 / USD 68 a month',
     [('AI Assistant Care', 'AI Assistant Care', None), ('Dashboard Care', 'Dashboard Care', None)]),
    ('Monthly Design', 'Steady design help, from social graphics to documents.', 'From CAD 520 / USD 360 a month',
     [('Social and Marketing Design', 'Social and Marketing Design', 'Up to 12 designed pieces a month, sized for each channel.'), ('Design Hours', 'Design Hours', None)]),
  ],
  'development': [
    ('Hosting and Care', 'Hosting, updates and backups for the life of the project.', 'From USD 120 a month',
     [('Managed Hosting and Care', 'Standard', None), ('Managed Hosting and Care: Plus', 'Plus', 'Everything in Standard, plus 3 hours of edits a month.')]),
    ('Dashboard and Assistant Care', 'Regular checks on the dashboard or assistant we built for you.', 'From USD 200 a month',
     [('Knowledge Assistant Care', 'Knowledge Assistant Care', None), ('Dashboard Care', 'Dashboard Care', None)]),
    ('Long-Term Agreement Rate Card', 'Day rates for UN agencies and INGOs that buy by the day.', 'From USD 256 a day', []),
  ],
}
RATES = [('Designer', 'USD 256 a day'), ('Developer or data analyst', 'USD 336 a day'), ('Senior lead', 'USD 440 a day')]

# Names that are no longer offers of their own, and the offer they are now part of (for "good next steps" and starting points).
NOW = {
  'Website Care: Essential': 'Website Care', 'Website Care: Public Sector': 'Website Care', 'Design Hours plan': 'Monthly Design', 'Dashboard Care': 'Dashboard and AI Care',
  'AI Assistant Care': 'Dashboard and AI Care', 'Automated Reporting': 'Reporting Autopilot', 'Website Design and Build': 'Starter Website + Care',
  'AI Training for Teams as a refresher': None, 'a second dashboard': None, 'Multilingual Layout': None, 'AI Training for Program Teams': None,
  'Dashboard Training and Handover': None, 'Managed Hosting and Care': 'Hosting and Care', 'Knowledge Assistant Care': 'Dashboard and Assistant Care',
  'Long-Term Agreement rate card': 'Long-Term Agreement Rate Card',
}


def line_offers(key, ln):
    """[(the package or service, is it a package, [(option, what is different)])] for one service line."""
    by = {x['name']: (x, False) for x in ln['services']} | {x['name']: (x, True) for x in ln['packages']}
    return [(*by[name], [(by[o][0], say) for o, say in opts]) for name, opts in OFFERS[key][ln['name']]]


def monthly(key):
    d = COPY[key]
    by = {x['name']: x for ln in d['lines'] for x in ln['services']} | {p['name']: p for p in d['plans']['items']}
    out = []
    for name, lead, cost, plans in MONTHLY[key]:
        rows = [(show, say or by[n]['included'], by[n]['price'], n) for n, show, say in plans] or [(n, '', c, n) for n, c in RATES]
        notes = [by[n]['note'] for n, *_ in plans if by[n].get('note')] or ([] if plans else [by['Long-Term Agreement rate card']['note']])
        out.append({'name': name, 'lead': lead, 'price': cost, 'rows': rows, 'note': ' '.join(notes)})
    # The price in view must be the lowest one inside.
    num = lambda t: int(re.search(r'(?:CAD|USD) ([\d,]+)', t).group(1).replace(',', ''))
    for m in out:
        assert num(m['price']) == min(num(r[2]) for r in m['rows']), m['name']
    return out
