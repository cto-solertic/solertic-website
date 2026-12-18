"""The homepage's full-screen slider, written into index.html between <!-- hero:start --> and
<!-- hero:end -->.

One major piece per slide, filling the screen. `pos` is the picture's focal point on wide screens and
`pos_m` on phones (portrait), as CSS object-position, so each piece shows its best part when cropped.
The first slide loads at once; the others get their sources from js/mix.js just before they show.

Run after build_reel.py:  python3 -B source/build_hero.py
"""
import html, os, re
from build_gallery import ROOT, reel_index

SLIDES = [
    # (project, picture key, caption, what, alt, pos, pos_m)
    ('purplebird-brand', 'ch03_02', 'PurpleBird', 'Website', 'The PurpleBird website on a laptop', '50% 50%', '52% 50%'),
    ('ohw-dashboard', 'ch02_01', 'OHW', 'MEAL Dashboard', 'The OHW MEAL dashboard on a laptop', '50% 50%', '20% 50%'),
    ('kebabco-brand', 'cover', 'Kebab&Co', 'Brand Identity', 'Kebab&Co posters on a street wall', '50% 50%', '56% 50%'),
    ('zaytoun-brand', 'cover', 'Zaytoun International Market', 'Brand and Signage', 'Zaytoun store signage', '50% 40%', '27% 40%'),
    ('snapsolutions-platform', 'cover', 'SnapSolutions', 'Platform', 'The SnapSolutions platform on a laptop', '50% 55%', '50% 55%'),
    ('cei-brand', 'ch04_01', 'CEI Impact', 'Website', 'The CEI Impact website on a desktop screen', '50% 50%', '52% 50%'),
    ('kebabco-brand', 'ch03_08', 'Kebab&Co', 'Catering Van', 'The Kebab&Co catering van wrap', '50% 50%', '30% 50%'),
]


def run():
    idx = reel_index()
    out = []
    for k, (slug, key, cap, what, alt, pos, pos_m) in enumerate(SLIDES):
        nn, (w, h) = idx[(slug, key)]
        base = f'img/reel/{slug}'
        srcset = (f'{base}/m/{nn}.jpg 480w, {base}/{nn}.jpg 960w, {base}/l/{nn}.jpg 1600w, '
                  f'img/work/{slug}/{slug}_{key}.jpg 2000w')
        attrs = (f'src="{base}/l/{nn}.jpg" srcset="{srcset}" fetchpriority="high"' if k == 0
                 else f'data-srcset="{srcset}"')
        out.append(
            f'      <figure class="mx-slide{" is-on" if k == 0 else ""}" style="--pos:{pos}; --pos-m:{pos_m}" '
            f'data-href="work/{slug}.html" data-cap="{html.escape(cap)}" data-what="{html.escape(what)}">'
            f'<img {attrs} sizes="100vw" width="{w}" height="{h}" alt="{html.escape(alt)}" decoding="async"></figure>')
    first = SLIDES[0]
    block = ('<!-- hero:start -->\n' + '\n'.join(out) + '\n      <!-- hero:end -->')
    p = os.path.join(ROOT, 'index.html')
    s = open(p).read()
    s, n = re.subn(r'<!-- hero:start -->.*?<!-- hero:end -->', lambda m: block, s, flags=re.S)
    assert n == 1, 'markers not found'
    # The caption and count in the bar start on the first slide.
    s = re.sub(r'(<a class="mx-slides__cap" href=")[^"]*(">).*?(</a>)',
               lambda m: f'{m.group(1)}work/{first[0]}.html{m.group(2)}<b>{html.escape(first[2])}</b> {html.escape(first[3])}{m.group(3)}', s, flags=re.S)
    s = re.sub(r'(<p class="mx-slides__count" aria-hidden="true"><b>)\d+(</b> / )\d+', lambda m: f'{m.group(1)}1{m.group(2)}{len(SLIDES)}', s)
    open(p, 'w').write(s)
    print(len(SLIDES), 'slides')


if __name__ == '__main__':
    run()
