#!/usr/bin/env python3
"""The four drawings of Why Solertic on the homepage (index.html, .mx-why__art).

The same style as How We Work and What We Stand For (js/sketches.js), and the same ideas as the four on About, with
fewer parts: sharp outlines of one weight, flat line ends, square corners, a few small solid marks, all in the color
of the words beside them. They draw themselves in once and then stay still (css/mix.css).
Run it, then source/seo.py.
"""
import re

from build_doors import ROOT

DRAWINGS = {  # each on 240 x 150, in the order the lines are drawn; 'fill:' is a solid mark
    # Brand, website, data and AI, joined to one named lead.
    'team': [
        'M106 48 A14 14 0 1 0 134 48 A14 14 0 1 0 106 48', 'M90 106 Q92 74 120 74 Q148 74 150 106 Z', 'fill:M115 87 H125 V97 H115 Z',
        'M57 25 H78 V48 H96', 'M183 25 H162 V48 H144', 'M57 125 H72 V96 H84', 'M183 125 H168 V96 H156',
        'M1 2 H57 V48 H1 Z', 'M15 37 L34 12 L45 21 L27 37 Z', 'M28 20 L39 28',
        'M183 2 H239 V48 H183 Z', 'M183 14 H239', 'M193 25 H220', 'M193 36 H229',
        'M1 102 H57 V148 H1 Z', 'M13 138 V125 H22 V138', 'M25 138 V117 H34 V138', 'fill:M37 110 H46 V138 H37 Z', 'M9 138 H50',
        'M183 102 H239 V148 H183 Z', 'M198 114 H224 V136 H198 Z', 'M207 119 L217 125 L207 131 Z', 'M206 108 V114', 'M216 108 V114', 'M206 136 V142', 'M216 136 V142',
    ],
    # What is included (ticked) and what is not (crossed); the price on its tag, and locked.
    'scope': [
        'M1 2 H112 V148 H1 Z', 'M16 21 H66', 'fill:M87 16 H97 V26 H87 Z',
        'M16 48 L22 54 L33 41', 'M46 48 H97', 'M16 70 L22 76 L33 63', 'M46 70 H86', 'M16 92 L22 98 L33 85', 'M46 92 H94',
        'M16 109 H97', 'M18 122 L31 135', 'M31 122 L18 135', 'M46 129 H80',
        'M134 34 L158 8 H239 V60 H158 Z', 'M150 29 H160 V39 H150 Z', 'M212 22 H190 V34 H212 V46 H190', 'M201 15 V22', 'M201 46 V53',
        'M158 100 H216 V148 H158 Z', 'M170 100 V90 A17 17 0 0 1 204 90 V100', 'fill:M182 114 H192 V124 H182 Z', 'M187 124 V135',
    ],
    # The test report, line by line, and the seal of the second specialist who checked it.
    'proof': [
        'M1 2 H94 L116 24 V148 H1 Z', 'M94 2 V24 H116', 'M16 22 H66',
        'M16 54 L22 60 L33 47', 'M46 54 H100', 'M16 80 L22 86 L33 73', 'M46 80 H90', 'M16 106 L22 112 L33 99', 'M46 106 H97', 'M16 130 H60', 'fill:M91 125 H101 V135 H91 Z',
        'M152 52 A36 36 0 1 0 224 52 A36 36 0 1 0 152 52', 'M162 52 A26 26 0 1 0 214 52 A26 26 0 1 0 162 52', 'M176 52 L185 61 L201 43',
        'M168 82 V126 L188 113 L208 126 V82',
    ],
    # Your site running, on day one, and the key, which stays with you.
    'handover': [
        'M19 34 H151 V126 H19 Z', 'M1 126 H169 L157 146 H13 Z', 'M70 126 V133 H100 V126',
        'M33 48 H137 V62 H33 Z', 'M41 55 H66', 'fill:M123 50 H132 V59 H123 Z', 'M66 93 L79 106 L104 79',
        'M188 14 H239 V72 H188 Z', 'M188 30 H239', 'M201 6 V21', 'M226 6 V21', 'M206 47 L214 41 V62', 'M206 62 H222',
        'M180 112 H210 V142 H180 Z', 'fill:M190 122 H200 V132 H190 Z', 'M210 127 H240', 'M223 127 V139', 'M235 127 V137',
    ],
}


def draw(lines):
    """The paths of a drawing. source/build_start.py uses it too."""
    return ''.join(f'<path class="k" style="--i:{i}" d="{d[5:]}"/>' if d.startswith('fill:') else f'<path pathLength="1" style="--i:{i}" d="{d}"/>'
                   for i, d in enumerate(lines))


def run():
    f = ROOT / 'index.html'
    s = f.read_text()
    for name, lines in DRAWINGS.items():
        art = f'<svg class="mx-why__art mx-why__art--{name}" viewBox="0 0 240 150" aria-hidden="true">{draw(lines)}</svg>'
        s, n = re.subn(rf'<svg class="mx-why__art mx-why__art--{name}".*?</svg>', lambda m: art, s, count=1, flags=re.S)
        assert n == 1, name
    f.write_text(s)
    print('Why Solertic drawn')


if __name__ == '__main__':
    run()
