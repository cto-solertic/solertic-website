#!/usr/bin/env python3
"""The four drawings of Why Solertic on the homepage (index.html, .mx-why__art).

Minimal on purpose: a few strokes each, all of one weight and one color, the color of the words beside them.
Four that become one, a quote that is ticked, a magnifier that finds a tick, and a key. No fills, no words.
They draw themselves in once and then stay still (css/mix.css). Run it, then source/seo.py.
"""
import re

from build_doors import ROOT, disc

DRAWINGS = {  # each on 120 x 120, in the order the strokes are drawn
    'team': [disc(12, 14, 8), disc(44, 14, 8), disc(76, 14, 8), disc(108, 14, 8),
             'M12 22C12 56 60 44 60 76', 'M44 22C44 48 60 48 60 76', 'M76 22C76 48 60 48 60 76', 'M108 22C108 56 60 44 60 76',
             disc(60, 94, 18)],
    'scope': ['M74 8H28a8 8 0 0 0 -8 8V104a8 8 0 0 0 8 8H92a8 8 0 0 0 8 -8V34z', 'M74 8V26a8 8 0 0 0 8 8H100', 'M38 54H82', 'M38 70H64', 'M58 92L66 100L84 82'],
    'proof': [disc(52, 52, 42), 'M82 82L112 112', 'M35 53L47 65L70 41'],
    'handover': [disc(36, 84, 26), 'M54.500 65.500L110 10', 'M84 36L100 52', 'M98 22L112 36'],
}


def run():
    left = {'team': 3, 'scope': 19, 'proof': 9, 'handover': 9}  # each starts on the left edge of the words
    f = ROOT / 'index.html'
    s = f.read_text()
    for name, strokes in DRAWINGS.items():
        body = ''.join(f'<path pathLength="1" style="--i:{i}" d="{d}"/>' for i, d in enumerate(strokes))
        art = f'<svg class="mx-why__art mx-why__art--{name}" viewBox="{left[name]} -6 120 120" aria-hidden="true">{body}</svg>'
        s, n = re.subn(rf'<svg class="mx-why__art mx-why__art--{name}".*?</svg>', lambda m: art, s, count=1, flags=re.S)
        assert n == 1, name
    f.write_text(s)
    print('Why Solertic drawn')


if __name__ == '__main__':
    run()
