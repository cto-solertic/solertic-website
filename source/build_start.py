"""Packages, Solutions and Services on the homepage (index.html, between the start markers).

    python3 -B source/build_start.py   then source/seo.py

Three names in each column, no prices. Every name must be an offer in source/offers.py: it links to that offer.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_quote import catalog, slug
from build_work import E, ROOT

SHOW = {
    'business': ('Businesses and Government', {
        'Packages': ['Launch Kit', 'Starter Website + Care', 'AI Team Kickstart'],
        'Solutions': ['Online Stores', 'Reporting Autopilot', 'AI Front Desk'],
        'Services': ['Refresh and Templates', 'Accessibility Check and Fix', 'Reports and Accessible Documents']}),
    'development': ('International Development', {
        'Packages': ['Visibility Kit', 'Project Website in 30 Days', 'Dashboard in 15 Days'],
        'Solutions': ['Data System Setup', 'Resource Portal', 'Knowledge Assistant Pilot'],
        'Services': ['Report Design Sprint', 'Infographics and Factsheets', 'Data Visualization for Reports']}),
}

# Phones, where three names share two lines.
SHORT = {'Starter Website + Care': 'Starter Website', 'Accessibility Check and Fix': 'Accessibility', 'Reports and Accessible Documents': 'Reports',
         'Project Website in 30 Days': 'Website in 30 Days', 'Infographics and Factsheets': 'Infographics', 'Data Visualization for Reports': 'Data Visualization',
         'Knowledge Assistant Pilot': 'Knowledge Assistant'}


def label(n):
    return f'<b>{E(n)}</b><b class="is-short">{E(SHORT[n])}</b>' if n in SHORT else f'<b>{E(n)}</b>'


def side(key):
    name, kinds = SHOW[key]
    known = {i['name'] for _, items in catalog(key) for i in items}
    out = f'      <div class="mx-start__side">\n        <h3>{E(name)}</h3>\n'
    for kind, names in kinds.items():
        assert set(names) <= known, (set(names) - known, known)
        lis = ''.join(f'<li><a href="{key}/#{slug(n)}" data-side-pick="{key}">{label(n)} <span aria-hidden="true">→</span></a></li>' for n in names)
        out += f'        <div class="mx-kind"><h4>{kind}</h4><ul role="list">{lis}</ul></div>\n'
    return out + '      </div>\n'


if __name__ == '__main__':
    p = os.path.join(ROOT, 'index.html'); s = open(p).read()
    new = f"""  <!-- Packages, solutions and services: two rows, one for each side (source/build_start.py). -->
  <section class="mx-start ed-section" data-tone="light" data-pill="Packages and Services" aria-labelledby="start-title">
    <div class="ed-wrap">
      <h2 class="mx-h2" id="start-title">Packages, Solutions and Services<span class="mx-stop" data-dot="stop"></span></h2>
    </div>
    <div class="mx-start__sides">
{side('business')}{side('development')}    </div>
  </section>
"""
    s, n = re.subn(r'  <!-- (?:Popular starting points|Packages, solutions and services):.*?</section>\n', lambda _: new, s, count=1, flags=re.S)
    assert n == 1
    open(p, 'w').write(s); print('homepage: packages, solutions and services')
