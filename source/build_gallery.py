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

# Rows, top to bottom (review Q5): (project, picture key, description, columns of 12, tier, client, work type).
# Kebab & Co shows its current website until the new kebabandco.com screenshots exist (review Q3).
ROWS = [
    [('ohw-dashboard', 'ch03_01', 'The OHW Monitoring and Evaluation home screen', 8, 'A', 'OHW', 'MEAL dashboard, KoboToolbox to React'),
     ('kebabco-brand', 'ch04_01', 'The Kebab & Co website', 4, 'A', 'Kebab & Co', 'Website and brand')],
    [('zaytoun-brand', 'ch04_02', 'The Zaytoun online store on a laptop', 4, 'A', 'Zaytoun International Market', 'Online store'),
     ('snapsolutions-platform', 'cover', 'The SnapSolutions platform on a laptop', 4, 'A', 'SnapSolutions', 'Consulting platform'),
     ('purplebird-brand', 'ch03_02', 'The PurpleBird website on a laptop', 4, 'A', 'PurpleBird', 'Website')],
    [('cei-brand', 'ch04_01', 'The CEI website on desktop', 6, 'A', 'CEI Impact', 'Identity and website'),
     ('adroit-templates', 'ch01_01', 'Adroit document templates', 3, 'B', 'Adroit Associates', 'Document system'),
     ('ipas-booklet', 'ch02_03', 'The Ipas Ethiopia booklet open on a study spread', 3, 'B', 'Ipas Ethiopia', 'Research booklet')],
]
# Each row's height as a share of the grid's width (all tiles in a row share it; pictures fill by cropping).
ROW_H = [0.40, 0.24, 0.27]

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
    for row, rh in zip(ROWS, ROW_H):
        items = []
        for slug, key, alt, span, tier, client, kind in row:
            nn, (w, h) = idx[(slug, key)]
            base = f'img/reel/{slug}'
            size = f'(max-width: 760px) {100 if tier == "A" else 50}vw, {round(span / 12 * 100)}vw'
            items.append(
                f'        <li data-tier="{tier}" style="--span:{span}"><a href="work/{slug}.html"><span class="hm-works__pic">'
                f'<img src="{base}/{nn}.webp" srcset="{base}/m/{nn}.webp 480w, {base}/{nn}.webp 960w, {base}/l/{nn}.webp 1600w" '
                f'sizes="{size}" width="{w}" height="{h}" alt="{html.escape(alt)}" loading="lazy" decoding="async"></span>'
                f'<span class="hm-works__cap"><b>{html.escape(client)}</b> {html.escape(kind)}</span></a></li>')
        rows.append(f'      <ul class="hm-works__row" style="--rh:{rh}" role="list">\n' + '\n'.join(items) + '\n      </ul>')
    count = sum(len(r) for r in ROWS)
    block = ('<!-- works:start -->\n'
             '  <section class="hm-works ed-section" aria-labelledby="gallery-title">\n'
             '    <div class="ed-wrap">\n'
             '      <div class="hm-works__head"><h2 class="hm-h2" id="gallery-title">From Solertic</h2><a class="link" href="work.html">See all work</a></div>\n'
             '      <div class="hm-works__grid">\n' + '\n'.join(rows) + '\n      </div>\n'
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
