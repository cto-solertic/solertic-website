"""The homepage's "From Solertic" rows, written into index.html between
<!-- works:start --> and <!-- works:end -->.

Two rows, each with every project once: the top one moves right and the bottom one left, in a loop
(js/mix.js, css/screens.css). Without motion each row is a strip to scroll sideways.
Pictures are the light reel copies (img/reel/<project>/m|.|l/NN.webp, from build_reel.py), chosen
by the browser through srcset, not the 2000px originals.

Run after build_reel.py:  python3 -B source/build_gallery.py, then source/seo.py
"""
import html, os, re
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (project, picture number, description, client, work type). Keep a project's two pictures apart.
ROWS = [
    [('ohw-dashboard', '09', 'An analysis screen of the OHW dashboard, its parts lifted into layers', 'OHW', 'MEAL dashboard'),
     ('kebabco-brand', '27', 'Kebab & Co takeaway boxes, stacked', 'Kebab & Co', 'Brand and packaging'),
     ('zaytoun-brand', '23', 'The Zaytoun online store on a laptop', 'Zaytoun International Market', 'Online store'),
     ('ohw-brand', '10', 'OHW brand guidelines in a stack, with business cards', 'OHW', 'Brand identity'),
     ('snapsolutions-platform', '09', 'The SnapSolutions home page on a laptop', 'SnapSolutions', 'Consulting platform'),
     ('adroit-templates', '11', 'Adroit business cards, seen up close', 'Adroit Associates', 'Brand and documents'),
     ('purplebird-brand', '14', 'The PurpleBird website on a laptop', 'PurpleBird', 'Website'),
     ('ipas-booklet', '09', 'The Ipas Ethiopia booklet open on a study page', 'Ipas Ethiopia', 'Research booklet'),
     ('cei-brand', '10', 'The CEI symbol in raised color', 'CEI Impact', 'Identity and website')],
    [('zaytoun-brand', '26', 'The seven Zaytoun dried fruit pouches in a row', 'Zaytoun International Market', 'Brand and packaging'),
     ('purplebird-brand', '11', 'The PurpleBird website on rows of phones', 'PurpleBird', 'Website'),
     ('cei-brand', '09', 'Printed CEI company profiles in a stack', 'CEI Impact', 'Identity and website'),
     ('kebabco-brand', '33', 'The Kebab & Co website on rows of phones', 'Kebab & Co', 'Website and brand'),
     ('ipas-booklet', '08', 'A stack of printed Ipas Ethiopia booklets', 'Ipas Ethiopia', 'Research booklet'),
     ('ohw-dashboard', '12', 'A chart on the OHW dashboard, seen up close', 'OHW', 'MEAL dashboard'),
     ('snapsolutions-platform', '11', 'SnapSolutions MEL brochures in a stack', 'SnapSolutions', 'Consulting platform'),
     ('ohw-brand', '11', 'The OHW logo on business cards, seen up close', 'OHW', 'Brand identity'),
     ('adroit-templates', '10', 'Adroit booklets in a stack', 'Adroit Associates', 'Document system')],
]


def run():
    old = open(os.path.join(ROOT, 'index.html')).read()
    icons = re.search(r'<button class="mx-wall__pause".*?>(<svg.*?)</button>', old, re.S).group(1)
    rows = []
    for row, way in zip(ROWS, ('right', 'left')):
        items = []
        for slug, nn, alt, client, kind in row:
            base = f'img/reel/{slug}'
            w, h = Image.open(os.path.join(ROOT, base, nn + '.webp')).size
            items.append(
                f'        <li class="mx-works__item"><a href="work/{slug}.html">'
                f'<img src="{base}/{nn}.webp" srcset="{base}/m/{nn}.webp 480w, {base}/{nn}.webp 960w, {base}/l/{nn}.webp 1600w" '
                f'sizes="(max-width: 760px) 80vw, (orientation: portrait) 64vw, 32vw" width="{w}" height="{h}" alt="{html.escape(alt)}" loading="lazy" decoding="async">'
                f'<span class="ed-gallery__cap"><b>{html.escape(client)}</b> <span class="mx-works__kind">{html.escape(kind)}</span></span></a></li>')
        rows.append(f'      <ul class="mx-works__row" data-way="{way}" role="list">\n' + '\n'.join(items) + '\n      </ul>')
    count = sum(len(r) for r in ROWS)
    block = ('<!-- works:start -->\n'
             '  <section class="mx-works ed-section" data-tone="light" data-pill="From Solertic" aria-labelledby="gallery-title">\n'
             '    <div class="ed-wrap">\n'
             f'      <h2 class="mx-works__title" id="gallery-title">From Solertic<span class="mx-stop" data-dot="stop"></span></h2>\n'
             '      <div class="mx-works__grid">\n' + '\n'.join(rows) + '\n      </div>\n'
             f'      <button class="mx-works__pause" type="button" aria-pressed="false" aria-label="Pause the moving rows">{icons}</button>\n'
             '      <a class="mx-more mx-works__more" href="work.html">See all work <span aria-hidden="true">'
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
