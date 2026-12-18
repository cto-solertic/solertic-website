"""The homepage's "From Solertic" grid, written into index.html between
<!-- works:start --> and <!-- works:end -->.

Each picture keeps its own ratio. Pictures in one row share a height, so a row of two makes each
piece big and a row of three makes them smaller: the major work (websites, the dashboard, the
platform, brand moments at full scale) sits in rows of two, smaller pieces in rows of three.
Pictures are the light reel copies (img/reel/<project>/m|.|l/NN.jpg, from build_reel.py), chosen
by the browser through srcset, not the 2000px originals.

Run after build_reel.py:  python3 source/build_gallery.py
"""
import glob, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = {'kebabco-brand': 'Kebab & Co', 'zaytoun-brand': 'Zaytoun International Market', 'cei-brand': 'CEI Impact',
         'purplebird-brand': 'PurpleBird', 'ohw-dashboard': 'OHW MEAL Dashboard', 'adroit-templates': 'Adroit Associates',
         'snapsolutions-platform': 'SnapSolutions', 'ohw-brand': 'OHW Brand Identity', 'ipas-booklet': 'Ipas Ethiopia'}

# Rows, top to bottom: (project, picture key, description). Two per row = featured, three = supporting.
ROWS = [
    [('ohw-dashboard', 'ch02_01', 'The OHW dashboard: summary cards, charts and map'),
     ('kebabco-brand', 'cover', 'Kebab & Co posters on a street wall')],
    [('purplebird-brand', 'ch03_02', 'The PurpleBird website on a laptop'),
     ('cei-brand', 'ch04_01', 'The CEI website on desktop'),
     ('zaytoun-brand', 'ch04_03', 'The Zaytoun online store on a phone')],
    [('snapsolutions-platform', 'cover', 'The SnapSolutions platform on a laptop'),
     ('zaytoun-brand', 'cover', 'Zaytoun store signage')],
    [('kebabco-brand', 'ch03_08', 'The Kebab & Co catering van wrap'),
     ('ipas-booklet', 'ch02_03', 'The Ipas Ethiopia booklet open on a study spread'),
     ('ohw-brand', 'ch01_01', 'The OHW brand guideline booklet')],
    [('purplebird-brand', 'cover', 'The PurpleBird website on a tablet'),
     ('kebabco-brand', 'ch04_01', 'The Kebab & Co website')],
    [('cei-brand', 'cover', 'The CEI Impact identity across print and screens'),
     ('zaytoun-brand', 'ch02_05', 'The Zaytoun sign on the building'),
     ('snapsolutions-platform', 'ch03_01', 'The SnapSolutions buying routes on phones')],
    [('ohw-dashboard', 'ch03_03', 'Multi-select analysis with a chart and table'),
     ('zaytoun-brand', 'ch02_01', 'A Zaytoun billboard')],
]


def reel_index():
    """(project, key) -> (NN, [w, h]) exactly as build_reel.py numbers its copies."""
    reel = {s['slug']: s for s in json.load(open(os.path.join(ROOT, 'img', 'reel', 'reel.json'))) if not s.get('card') and 'files' not in s}
    out = {}
    for slug in NAMES:
        srcs = [p for p in sorted(glob.glob(os.path.join(ROOT, 'img', 'work', slug, '*.jpg'))) if not re.search(r'_(card|m)\.jpg$', p)]
        for i, src in enumerate(srcs):
            key = re.sub(rf'^{slug}_', '', os.path.splitext(os.path.basename(src))[0])
            out[(slug, key)] = (f'{i + 1:02d}', reel[slug]['pics'][i])
    return out


def run():
    idx = reel_index()
    rows = []
    for row in ROWS:
        many = len(row)
        size = '(max-width: 760px) 100vw, 50vw' if many == 2 else '(max-width: 760px) 50vw, 33vw'
        items = []
        for slug, key, alt in row:
            nn, (w, h) = idx[(slug, key)]
            base = f'img/reel/{slug}'
            items.append(
                f'        <li class="mx-works__item" style="--r:{w / h:.4f}"><a href="work/{slug}.html">'
                f'<img src="{base}/{nn}.jpg" srcset="{base}/m/{nn}.jpg 480w, {base}/{nn}.jpg 960w, {base}/l/{nn}.jpg 1600w" '
                f'sizes="{size}" width="{w}" height="{h}" alt="{html.escape(alt)}" loading="lazy" decoding="async">'
                f'<span class="ed-gallery__cap">{html.escape(NAMES[slug])}</span></a></li>')
        rows.append(f'      <ul class="mx-works__row" data-n="{many}" role="list">\n' + '\n'.join(items) + '\n      </ul>')
    count = sum(len(r) for r in ROWS)
    block = ('<!-- works:start -->\n'
             '  <section class="mx-works ed-section" data-tone="light" data-pill="From Solertic" aria-labelledby="gallery-title">\n'
             '    <div class="ed-wrap">\n'
             f'      <h2 class="mx-works__title" id="gallery-title">From Solertic<span class="mx-stop" data-dot="stop"></span><sup>({count})</sup></h2>\n'
             '      <div class="mx-works__grid">\n' + '\n'.join(rows) + '\n      </div>\n'
             '      <a class="mx-more mx-works__more" href="work.html">See the work <span aria-hidden="true">'
             '<svg class="hi" viewBox="0 0 24 24" width="24" height="24" fill="none" aria-hidden="true"><path d="M18.5 12L4.99997 12" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5"/><path d="M13 18C13 18 19 13.5811 19 12C19 10.4188 13 6 13 6" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5"/></svg>'
             '</span></a>\n'
             '    </div>\n'
             '  </section>\n'
             '  <!-- works:end -->')
    p = os.path.join(ROOT, 'index.html')
    s = open(p).read()
    s, n = re.subn(r'<!-- works:start -->.*?<!-- works:end -->', lambda m: block, s, flags=re.S)
    assert n == 1, 'markers not found'
    open(p, 'w').write(s)
    print(count, 'pictures in', len(ROWS), 'rows')


if __name__ == '__main__':
    run()
