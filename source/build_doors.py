#!/usr/bin/env python3
"""The drawings along the bottom of the two We Work With cards on the homepage (index.html, .mx-door__scene).

Businesses and Government is a city: upright, on a street. International Development is a river valley: only curves.
Fine navy lines, light blue tints, and one solid blue for a few accents. Each is 1200 x 300 and stands on the bottom
of its card. A card shows as much of the middle as its width allows, so the main things stand between x = 300 and
x = 900 and the rest is extra. The lines draw themselves in from left to right, then a few things keep moving
(js/doors.js, css/mix.css). Colours are set in css/mix.css, so a card can turn blue and the drawing can follow.

Classes: t1, t2, t3 = a tint with a line round it; l = a line; f = a fine, lighter line; k = solid blue.
Run it, then source/seo.py.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
G = 256   # where the buildings stand
R = 282   # the road, in front of them


def r(x, y, w, h):
    return f'M{x:g} {y:g}h{w:g}v{h:g}h{-w:g}z'


def rr(x, y, w, h, q=3):
    """A box with round corners."""
    q = min(q, w / 2, h / 2)
    a = lambda dx, dy: f'a{q:g} {q:g} 0 0 1 {dx:g} {dy:g}'
    return f'M{x+q:g} {y:g}h{w-2*q:g}{a(q, q)}v{h-2*q:g}{a(-q, q)}h{2*q-w:g}{a(-q, -q)}v{2*q-h:g}{a(q, -q)}z'


def top(x, y, w, h, q=8):
    """A wall with round corners at the top only."""
    return f'M{x:g} {y+h:g}V{y+q:g}a{q} {q} 0 0 1 {q} {-q}h{w-2*q:g}a{q} {q} 0 0 1 {q} {q}V{y+h:g}z'


def disc(x, y, q):
    return f'M{x-q:g} {y:g}a{q} {q} 0 1 0 {2*q} 0a{q} {q} 0 1 0 {-2*q} 0z'


def hl(x, y, w):
    return f'M{x:g} {y:g}h{w:g}'


def vl(x, y, h):
    return f'M{x:g} {y:g}v{h:g}'


def p(k, *d, at=None):
    """A path. It starts to draw when the sweep from left to right reaches it (its first x, or at)."""
    d = ''.join(d)
    x = at if at is not None else float(re.match(r'M\s*(-?[\d.]+)', d).group(1))
    i = max(0, min(1, x / 1200))
    length = '' if k == 'k' else ' pathLength="1"'
    return f'<path class="{k}"{length} style="--i:{i:.2f}" d="{d}"/>'


def g(cls, *paths, style=''):
    return f'<g class="{cls}"{f" style={chr(34)}{style}{chr(34)}" if style else ""}>' + ''.join(paths) + '</g>'


def tree(x, h=64, q=17, tint='t2'):
    return p(tint, disc(x, G - h + q, q)) + p('l', vl(x, G - h + q * .7, h - q * .7) + f'M{x} {G-h+q*1.5:g}l{q*.45:.1f} {-q*.5:.1f}')


def cloud(x, y, k=1):
    f = lambda v: f'{v*k:.1f}'
    return p('t1', f'M{x} {y}h{f(74)}a{f(11)} {f(11)} 0 0 0 {f(-3)} {f(-21)}a{f(17)} {f(17)} 0 0 0 {f(-31)} {f(-9)}a{f(13)} {f(13)} 0 0 0 {f(-23)} {f(8)}a{f(11)} {f(11)} 0 0 0 {f(-17)} {f(22)}z', at=x)


def flag(x, y, h, w=30):
    """A pole with a flag: a long ribbon of waves that slides behind a window the size of the flag."""
    n = 3
    ribbon = f'M{x-w} {y+5}' + f'q{w/4} -5 {w/2} 0t{w/2} 0' + f't{w/2} 0' * (2 * n - 2) + 'v17' + f'q{-w/4} 5 {-w/2} 0t{-w/2} 0' + f't{-w/2} 0' * (2 * n - 2) + 'z'
    return p('l', vl(x, y, h)) + f'<clipPath id="door-flag"><path d="{rr(x, y-2, w, 34, 2)}"/></clipPath><g clip-path="url(#door-flag)">' + g('mv-flag', p('k', ribbon, at=x)) + '</g>'


def business():
    # Towers, far away: each one a slab with its own rhythm of lines.
    def floors(x, y, w, step):
        return p('t1', top(x, y, w, G - y)) + p('f', ''.join(hl(x, yy, w) for yy in range(y + step, G - 4, step)), at=x)

    def fins(x, y, w, n):
        return p('t1', top(x, y, w, G - y)) + p('f', ''.join(vl(x + w * i / n, y, G - y) for i in range(1, n)), at=x)

    far = (floors(92, 118, 62, 14) + fins(168, 74, 46, 5) + floors(258, 132, 48, 12)
           + fins(346, 84, 54, 6) + p('l', vl(373, 60, 24)) + floors(414, 34, 48, 13)
           + p('t1', f'M520 {G}V121q0 -7 6 -10L570 91q8 -3 8 5V{G}z') + p('f', ''.join(f'M520 {y}L578 {y-26}' for y in range(140, 262, 24)), at=520)
           + floors(838, 66, 52, 14) + p('l', vl(864, 42, 24)) + fins(904, 116, 60, 7) + floors(1004, 88, 50, 13) + fins(1076, 138, 66, 6))
    # A café on the corner, and a tall shop house beside it.
    near = p('t2', top(322, 168, 112, G - 168, 6)) + p('l', hl(316, 168, 124) + hl(322, 176, 112))
    near += p('l', ''.join(rr(x, 184, 14, 18) for x in (336, 371, 406)), at=336)
    near += p('t1', rr(332, 226, 58, 22)) + p('l', vl(361, 226, 22)) + p('t3', top(402, 222, 22, G - 222, 5))
    near += p('k', ''.join(f'M{x} 208h11.2v9a5.6 5.6 0 0 1 -11.2 0z' for x in (322, 344.4, 366.8, 389.2, 411.6)), at=322)
    near += p('l', ''.join(f'M{x} 208h11.2v9a5.6 5.6 0 0 1 -11.2 0z' for x in (333.2, 355.6, 378, 400.4, 422.8)), at=333)
    near += p('t1', f'M446 {G}V154q0 -3 3 -5L484 123q4 -3 8 0L527 149q3 2 3 5V{G}z') + p('l', f'M440 156.500L483 123.500q5 -4 10 0L536 156.500') + p('l', disc(488, 150, 7))
    near += p('l', ''.join(rr(x, 172, 16, 26) + vl(x + 8, 172, 26) for x in (460, 500)), at=460) + p('t3', top(478, 216, 20, G - 216, 10)) + p('l', hl(456, 210, 64))
    # The town hall.
    m = 700
    near += p('t2', top(m - 104, 178, 208, 66, 5)) + p('t1', rr(m - 112, 244, 224, 6) + rr(m - 118, 250, 236, 6)) + p('l', hl(m - 110, 178, 220))
    near += p('l', ''.join(rr(x, 194, 13, 32) + hl(x, 208, 13) for x in (m - 92, m - 68, m + 55, m + 79)), at=m - 92)
    near += p('t1', f'M{m-20} 146V74h40V146z') + p('l', hl(m - 25, 74, 50) + hl(m - 20, 110, 40))
    near += p('t3', f'M{m-20} 74a20 22 0 0 1 40 0z')
    near += p('t1', f'M{m-54} 178L{m} 142L{m+54} 178z') + p('t1', r(m - 46, 178, 92, 66))
    near += p('l', ''.join(r(m - 44 + i * 16.4, 184, 6, 60) for i in range(6)), at=m - 44) + p('t3', top(m - 9, 210, 18, 34, 9))
    near += p('t2', disc(m, 92, 11)) + p('l', f'M{m} 92h6', at=m) + g('mv-hand', p('l', f'M{m} 92v-8', at=m), style=f'transform-origin:{m}px 92px')
    near += flag(m, 16, 36)
    # A library on the right, trees and a street lamp.
    near += p('t2', top(980, 184, 116, G - 184, 6)) + p('l', hl(974, 184, 128)) + p('l', ''.join(f'M{x} 240v-28a10 10 0 0 1 20 0v28z' for x in (992, 1028, 1064)), at=992)
    near += p('t2', top(150, 190, 96, G - 190, 6)) + p('l', hl(144, 190, 108)) + p('l', ''.join(rr(x, 206, 14, 20) for x in (164, 191, 218)), at=164)
    near += tree(284, 70, 18) + tree(566, 62, 16) + tree(846, 74, 19) + tree(886, 54, 14, 't3') + tree(1132, 68, 18) + tree(56, 66, 18)
    near += p('l', f'M936 {G}V176q0 -9 9 -9h9') + p('k', rr(951, 166, 11, 4))
    # A streetcar that goes by.
    car = p('t1', f'M8 242q0 -12 12 -12h130q13 0 16 11l6 22v5q0 6 -6 6h-152q-6 0 -6 -6z', at=0) + p('l', hl(8, 262, 162), at=0)
    car += p('t3', ''.join(rr(x, 237, 20, 17) for x in (18, 44, 96, 122)), at=0) + p('l', top(70, 237, 20, 37, 3) + vl(80, 237, 37) + 'M148 237h7l5 17h-12z', at=0)
    car += p('k', r(8, 266, 62, 3) + r(90, 266, 80, 3), at=0) + p('t2', disc(36, 276, 6) + disc(52, 276, 6) + disc(118, 276, 6) + disc(134, 276, 6), at=0)
    sky = g('mv-cloud', cloud(150, 60)) + g('mv-cloud mv-cloud--b', cloud(592, 70, .8)) + g('mv-cloud', cloud(960, 50, .9))
    return g('mx-scene__far', sky, far), g('mx-scene__near', near), g('mv-ride mv-ride--tram', car)


def smooth(pts, dy=0):
    """A soft line through the points."""
    q = [(x, y + dy) for x, y in pts]
    d = f'M{q[0][0]} {q[0][1]:g}'
    for (x0, y0), (x1, y1) in zip(q, q[1:]):
        c = (x1 - x0) * .45
        d += f'C{x0+c:g} {y0:g} {x1-c:g} {y1:g} {x1} {y1:g}'
    return d


def leafy(x, y, k=1, tint='t3'):
    """A tree as one soft leaf on a stem."""
    f = lambda v: f'{v*k:.1f}'
    return g('mv-sway' if x in (384, 414, 442, 908) else 'mv-still', p(tint, f'M{x} {y-14*k:.1f}c{f(-19)} {f(-3)} {f(-18)} {f(-34)} 0 {f(-54)}c{f(18)} {f(20)} {f(19)} {f(51)} 0 {f(54)}z'), p('l', f'M{x} {y}V{y-44*k:.1f}M{x} {y-24*k:.1f}l{f(7)} {f(-8)}M{x} {y-31*k:.1f}l{f(-6)} {f(-7)}'), style=f'--n:{x%7}')


def reeds(x, y, k=1):
    """Long leaves in front, bending a little in the wind."""
    f = lambda v: f'{v*k:.1f}'
    out = ''
    for dx, h, t in ((-30, 52, 't2'), (34, 48, 't2'), (-14, 78, 't3'), (18, 72, 't3'), (2, 94, 't2')):
        w = 8
        out += p(t, f'M{x-3} {y}C{x+dx*k*.1-w*k:.1f} {y-h*k*.45:.1f} {x+dx*k*.55-w*k:.1f} {y-h*k*.8:.1f} {x+dx*k:.1f} {y-h*k:.1f}C{x+dx*k*.6+w*k:.1f} {y-h*k*.7:.1f} {x+dx*k*.2+w*k:.1f} {y-h*k*.4:.1f} {x+3} {y}z')
    return g('mv-sway mv-sway--b', out, style=f'--n:{x%5}')


def home(x, y, k=1, w=40):
    """A small house with a soft roof, a door and a window; a wide one (w) is the school, with more windows."""
    f = lambda v: f'{v*k:.1f}'
    X = lambda v: f'{x+v*k:.1f}'
    Y = lambda v: f'{y-v*k:.1f}'
    h, o = w / 2, w / 2 + 6
    windows = [v for v in range(int(-h + 7), int(h - 12), 14) if abs(v + 5) > 9] if w > 50 else [6]
    out = p('t1', f'M{X(-h)} {Y(24)}V{Y(0)}H{X(h)}V{Y(24)}z')
    out += p('t3', f'M{X(-o)} {Y(22)}q{f(-3)} {f(-1)} 0 {f(-4)}L{X(-6)} {Y(43)}q{f(6)} {f(-4)} {f(12)} 0L{X(o)} {Y(26)}q{f(3)} {f(3)} 0 {f(4)}z')
    d = -5 if w > 50 else -12
    out += p('k', f'M{X(d)} {Y(0)}v{f(-11)}a{f(5)} {f(5)} 0 0 1 {f(10)} 0v{f(11)}z')
    return out + p('l', ''.join(rr(round(x + v * k, 1), round(y - 16 * k, 1), round(8 * k, 1), round(8 * k, 1), 1.5) for v in windows), at=x)


def development():
    """A river valley: no streets and no straight walls, only soft lines, so it never looks like the city beside it."""
    def hill(k, pts, n, step):
        return p(k, smooth(pts) + f'V310H{pts[0][0]}z') + p('f', ''.join(smooth(pts, step * i) for i in range(1, n + 1)), at=pts[0][0])

    far = hill('t1', [(-20, 120), (190, 58), (430, 136), (650, 92), (850, 46), (1060, 108), (1220, 70)], 5, 11)
    x, y = 850, 46
    far += p('l', f'M{x-7} {y+3}L{x} {y-20}L{x+7} {y+3}') + p('k', disc(x, y - 21, 2.6))
    far += ''.join(g('mv-wave', p('l', f'M{x-q} {y-21-q*.7:.1f}q{-q*.45:.1f} {q*.7:.1f} 0 {q*1.4:.1f}M{x+q} {y-21-q*.7:.1f}q{q*.45:.1f} {q*.7:.1f} 0 {q*1.4:.1f}', at=x), style=f'--n:{n}') for n, q in enumerate((7, 13, 19)))
    left = hill('t2', [(-20, 150), (120, 128), (330, 122), (520, 162), (700, 196), (1220, 230)], 0, 0)
    side = [(606, 178), (740, 154), (900, 128), (1080, 146), (1220, 126)]
    right = p('t2 ns', smooth(side) + 'V310H606z') + p('l', smooth(side))
    # Fields on both sides, ploughed along the slope.
    rows = p('f', ''.join(f'M-20 {172+i*17}C160 {146+i*17} 330 {142+i*19} {560-i*20} {186+i*20}' for i in range(7)), at=0)
    rows += p('f', ''.join(f'M{735+i*14} {176+i*19}C{860+i*10} {150+i*17} 1040 {166+i*17} 1220 {148+i*18}' for i in range(7)), at=735)
    # The river, from the valley to the front.
    river = p('t3', 'M608 180C640 178 676 182 670 193C660 210 528 206 506 232C486 256 520 276 452 312H846C826 280 652 266 662 238C672 216 742 208 734 188C726 170 652 174 608 180z', at=560)
    flow = ''.join(f'<path class="mv-flow" style="--n:{n}" d="{d}"/>' for n, d in enumerate((
        'M690 184C704 188 708 192 700 198C680 214 588 214 566 238C548 260 600 280 560 312', 'M700 206C680 216 604 222 590 244C574 264 670 280 690 312', 'M540 222C510 246 548 270 500 312')))
    # A footbridge: the deck is a curve, and the rail follows it.
    on = lambda t: (482 + 206 * t, (1 - t) ** 2 * 238 + 2 * t * (1 - t) * 192 + t * t * 240)
    bridge = p('t1', 'M482 238Q585 192 688 240v7Q585 204 482 245z')
    bridge += p('l', f'M{on(.06)[0]:.1f} {on(.06)[1]-13:.1f}Q585 {180} {on(.94)[0]:.1f} {on(.94)[1]-13:.1f}' + ''.join(f'M{on(t)[0]:.1f} {on(t)[1]:.1f}v-13' for t in (.06, .236, .412, .588, .764, .94)))
    boat = g('mv-boat', p('t1', 'M612 281h56q-6 14 -18 14h-22q-12 0 -16 -14z') + p('l', 'M636 281V240') + p('t2', 'M640 242q26 16 22 32q-12 3 -22 1z') + p('k', 'M632 250q-13 12 -14 23q8 2 14 1z'))
    homes = home(806, 204, .8) + home(866, 200, .74) + home(838, 246, 1.02, 78) + home(1010, 214, .86) + home(1062, 206, .74)
    trees = leafy(384, 178, .8) + leafy(414, 184, .98) + leafy(764, 200, .74) + leafy(908, 232, 1.05) + leafy(442, 206, .7) + leafy(180, 186, 1) + leafy(212, 192, .76) + leafy(1118, 218, 1) + leafy(960, 196, .7)
    front = reeds(330, 312, 1.05) + reeds(392, 314, .7) + reeds(886, 314, .82) + reeds(70, 314, .9) + reeds(1140, 314, 1)
    bird = lambda a, b: p('l', f'M{a} {b}q5 -7 9 0q4 -7 9 0')
    sky = g('mv-cloud', cloud(330, 50, .8)) + g('mv-birds', bird(560, 70), bird(584, 58), bird(606, 72))
    return g('mx-scene__far', sky, far), g('mx-scene__near', left, right, rows, river, flow, homes, trees, bridge, boat, front), None


def svg(parts):
    far, near, ride = parts
    ground = p('t2', f'M-10 {G}h1220v60h-1220z', at=0) if ride else ''
    road = p('l', hl(-10, R, 1220), at=0) + ride if ride else ''
    s = f'<svg class="mx-door__scene" viewBox="0 0 1200 300" preserveAspectRatio="xMidYMax slice" aria-hidden="true">{far}{ground}{near}{road}</svg>'
    return re.sub(r'(\.\d*?[1-9])0+(?=\D)|\.0+(?=\D)', lambda m: m.group(1) or '', s)


def run():
    f = ROOT / 'index.html'
    s = f.read_text()
    for key, parts in (('business', business()), ('development', development())):
        pat = rf'(<a class="mx-door mx-door--{key}".*?)<svg class="mx-door__scene".*?</svg>'
        s, n = re.subn(pat, lambda m: m.group(1) + svg(parts), s, count=1, flags=re.S)
        assert n == 1, key
    f.write_text(s)
    print('scenes drawn')


if __name__ == '__main__':
    run()
