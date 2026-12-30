#!/usr/bin/env python3
"""The drawings of Popular Starting Points on the homepage (index.html, .mx-price__art), one for each package.

The same style as How We Work (js/sketches.js) and Why Solertic (source/build_why.py): sharp outlines of one weight,
flat line ends, square corners and small solid marks, in the color of the words. Each is on 240 x 150, in the order
the lines are drawn; 'fill:' is a solid mark. Run it, then source/seo.py.
"""
import re

from build_doors import ROOT
from build_why import draw

RING = lambda x, y, r: f'M{x-r} {y} A{r} {r} 0 1 0 {x+r} {y} A{r} {r} 0 1 0 {x-r} {y}'
CHIP = lambda x, y, s: [f'M{x} {y} H{x+s} V{y+s} H{x} Z', f'M{x+s*.38:g} {y+s*.28:g} L{x+s*.7:g} {y+s*.5:g} L{x+s*.38:g} {y+s*.72:g} Z'] + \
    [f'M{x+s*k:g} {a} V{b}' for k in (.3, .7) for a, b in ((y - 8, y), (y + s, y + s + 8))] + [f'M{a} {y+s*k:g} H{b}' for k in (.3, .7) for a, b in ((x - 8, x), (x + s, x + s + 8))]
PERSON = lambda x, y: [RING(x, y, 9), f'M{x-19} {y+34} Q{x-17} {y+15} {x} {y+15} Q{x+17} {y+15} {x+19} {y+34} Z']

DRAWINGS = {
    # The site, the sign for accessibility, the issues ticked off, and the check.
    'accessibility-check-and-fix': [
        'M1 2 H176 V126 H1 Z', 'M1 18 H176', 'M10 10 H14', 'M20 10 H24', 'M30 10 H34',
        RING(52, 72, 37), 'fill:M48 47 H56 V55 H48 Z', 'M31 65 H73', 'M52 65 V77 L41 96', 'M52 77 L63 96',
        'M104 46 L110 52 L121 39', 'M130 46 H162', 'M104 72 L110 78 L121 65', 'M130 72 H154',
        RING(192, 100, 28), 'M179 100 L189 110 L206 90', 'M210 122 L234 146', 'M215 117 L239 141',
    ],
    # The site on a screen and on a phone, and the hand that updates it.
    'starter-website-plus-care': [
        'M1 2 H180 V126 H1 Z', 'M1 18 H180', 'M10 10 H14', 'M20 10 H24', 'M30 10 H34',
        'M15 32 H166 V68 H15 Z', 'M27 45 H80', 'M27 56 H62', 'fill:M140 45 H154 V56 H140 Z',
        'M15 82 H58 V112 H15 Z', 'M69 82 H112 V112 H69 Z', 'M123 88 H166', 'M123 98 H158', 'M123 108 H162',
        'M196 40 H239 V126 H196 Z', 'M205 52 H230 V72 H205 Z', 'M205 82 H230', 'M205 91 H222', 'fill:M213 110 H222 V119 H213 Z',
    ],
    # The team in front of the screen, and the written policy.
    'ai-team-kickstart': [
        'M1 2 H146 V86 H1 Z', *CHIP(57, 28, 32), *PERSON(36, 113), *PERSON(111, 113),
        'M170 34 H220 L239 53 V148 H170 Z', 'M220 34 V53 H239', 'M182 54 H206',
        'M182 78 L187 83 L196 72', 'M204 78 H227', 'M182 98 L187 103 L196 92', 'M204 98 H222', 'M182 128 H204', 'fill:M218 122 H227 V131 H218 Z',
    ],
    # The report, open, and the pen.
    'report-design-sprint': [
        'M94 20 L1 8 V130 L94 142 Z', 'M94 20 L187 8 V130 L94 142',
        'M15 27 L58 32', 'M15 44 L80 52', 'M15 57 L80 65', 'M15 70 L66 77', 'M15 88 L80 96 V122 L15 114 Z',
        'M109 115 L173 107', 'M115 114 V90 L127 88 V112', 'M135 111 V74 L147 72 V110', 'fill:M155 109 V58 L167 56 V107 Z', 'M109 36 L150 31',
        'M226 34 L239 45 L206 86 L193 75 Z', 'M193 75 L188 93 L206 86',
    ],
    # The indicators, on one screen.
    'dashboard-in-15-days': [
        'M1 2 H239 V120 H1 Z', 'M96 120 L90 146', 'M144 120 L150 146', 'M76 146 H164',
        'M15 16 H76 V56 H15 Z', 'M25 28 H50', 'M25 42 H64', 'M88 16 H152 V56 H88 Z', 'M98 28 H124', 'M98 42 H140', 'fill:M213 18 H224 V29 H213 Z', 'M166 24 H200',
        'M15 106 H140', 'M24 106 V90 H36 V106', 'M46 106 V80 H58 V106', 'M68 106 V86 H80 V106', 'M90 106 V74 H102 V106', 'fill:M112 68 H124 V106 H112 Z',
        RING(194, 78, 28), 'M194 78 V50', 'M194 78 L218 92',
    ],
    # The policy, and the shield that keeps its use safe.
    'responsible-ai-starter': [
        'M1 2 H88 L110 24 V148 H1 Z', 'M88 2 V24 H110', *CHIP(27, 32, 28),
        'M16 90 H94', 'M16 104 H82', 'M16 118 H94', 'M16 132 H48',
        'M184 24 L236 42 V82 Q236 124 184 146 Q132 124 132 82 V42 Z', 'M160 84 L178 102 L210 66',
    ],
}


def run():
    f = ROOT / 'index.html'
    s = f.read_text()
    for name, lines in DRAWINGS.items():
        art = f'<svg class="mx-price__art" data-art-of="{name}" viewBox="0 0 240 150" aria-hidden="true">{draw(lines)}</svg>'
        s, n = re.subn(rf'<svg class="mx-price__art" data-art-of="{name}".*?</svg>', lambda m: art, s, count=1, flags=re.S)
        assert n == 1, name
    f.write_text(s)
    print('Popular Starting Points drawn')


if __name__ == '__main__':
    run()
