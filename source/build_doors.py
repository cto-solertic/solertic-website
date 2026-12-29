#!/usr/bin/env python3
"""The drawings along the bottom of the two We Work With cards on the homepage (index.html, .mx-door__scene).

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
    """A pole with a flag that waves."""
    return p('l', vl(x, y, h)) + g('mv-flag', p('k', f'M{x} {y+1}q{w/4} -4 {w/2} 0t{w/2} 0v17q{-w/4} 4 {-w/2} 0t{-w/2} 0z'))


def business():
    # Towers, far away: each one a slab with its own rhythm of lines.
    def floors(x, y, w, step):
        return p('t1', r(x, y, w, G - y)) + p('f', ''.join(hl(x, yy, w) for yy in range(y + step, G - 4, step)), at=x)

    def fins(x, y, w, n):
        return p('t1', r(x, y, w, G - y)) + p('f', ''.join(vl(x + w * i / n, y, G - y) for i in range(1, n)), at=x)

    far = (floors(92, 118, 62, 14) + fins(168, 74, 46, 5) + floors(258, 132, 48, 12)
           + fins(346, 84, 54, 6) + p('l', vl(373, 60, 24)) + floors(414, 34, 48, 13)
           + p('t1', f'M520 {G}V112L578 86V{G}z') + p('f', ''.join(f'M520 {y}L578 {y-26}' for y in range(134, 262, 22)), at=520)
           + floors(838, 66, 52, 14) + p('l', vl(864, 42, 24)) + fins(904, 116, 60, 7) + floors(1004, 88, 50, 13) + fins(1076, 138, 66, 6))
    # A café on the corner, and a tall shop house beside it.
    near = p('t2', r(322, 168, 112, G - 168)) + p('l', hl(316, 168, 124) + hl(322, 176, 112))
    near += p('l', ''.join(r(x, 184, 14, 18) for x in (336, 371, 406)), at=336)
    near += p('t1', r(332, 226, 58, 22)) + p('l', vl(361, 226, 22)) + p('t3', r(402, 222, 22, G - 222))
    near += p('k', ''.join(f'M{x} 208h11.2v9a5.6 5.6 0 0 1 -11.2 0z' for x in (322, 344.4, 366.8, 389.2, 411.6)), at=322)
    near += p('l', ''.join(f'M{x} 208h11.2v9a5.6 5.6 0 0 1 -11.2 0z' for x in (333.2, 355.6, 378, 400.4, 422.8)), at=333)
    near += p('t1', f'M446 {G}V152L488 120L530 152V{G}z') + p('l', f'M440 156.500L488 120L536 156.500') + p('l', disc(488, 150, 7))
    near += p('l', ''.join(r(x, 172, 16, 26) + vl(x + 8, 172, 26) for x in (460, 500)), at=460) + p('t3', r(478, 218, 20, G - 218)) + p('l', hl(456, 210, 64))
    # The town hall.
    m = 700
    near += p('t2', r(m - 104, 178, 208, 66)) + p('t1', r(m - 112, 244, 224, 6) + r(m - 118, 250, 236, 6)) + p('l', hl(m - 110, 178, 220))
    near += p('l', ''.join(r(x, 194, 13, 32) + hl(x, 208, 13) for x in (m - 92, m - 68, m + 55, m + 79)), at=m - 92)
    near += p('t1', f'M{m-20} 146V74h40V146z') + p('l', hl(m - 25, 74, 50) + hl(m - 20, 110, 40))
    near += p('t3', f'M{m-20} 74a20 22 0 0 1 40 0z')
    near += p('t1', f'M{m-54} 178L{m} 142L{m+54} 178z') + p('t1', r(m - 46, 178, 92, 66))
    near += p('l', ''.join(r(m - 44 + i * 16.4, 184, 6, 60) for i in range(6)), at=m - 44) + p('t3', r(m - 9, 212, 18, 32))
    near += p('t2', disc(m, 92, 11)) + p('l', f'M{m} 92h6', at=m) + g('mv-hand', p('l', f'M{m} 92v-8', at=m), style=f'transform-origin:{m}px 92px')
    near += flag(m, 16, 36)
    # A library on the right, trees and a street lamp.
    near += p('t2', r(980, 184, 116, G - 184)) + p('l', hl(974, 184, 128)) + p('l', ''.join(f'M{x} 240v-28a10 10 0 0 1 20 0v28z' for x in (992, 1028, 1064)), at=992)
    near += p('t2', r(150, 190, 96, G - 190)) + p('l', hl(144, 190, 108)) + p('l', ''.join(r(x, 206, 14, 20) for x in (164, 191, 218)), at=164)
    near += tree(284, 70, 18) + tree(566, 62, 16) + tree(846, 74, 19) + tree(886, 54, 14, 't3') + tree(1132, 68, 18) + tree(56, 66, 18)
    near += p('l', f'M936 {G}V176q0 -9 9 -9h9') + p('k', r(951, 166, 11, 4))
    # A streetcar that goes by.
    car = p('t1', f'M8 238q0 -8 8 -8h138q10 0 13 9l5 24v11h-164z', at=0) + p('l', hl(8, 262, 162), at=0)
    car += p('t3', ''.join(r(x, 237, 20, 17) for x in (18, 44, 96, 122)), at=0) + p('l', r(70, 237, 20, 37) + vl(80, 237, 37) + 'M148 237h7l5 17h-12z', at=0)
    car += p('k', r(8, 266, 62, 3) + r(90, 266, 80, 3), at=0) + p('t2', disc(36, 276, 6) + disc(52, 276, 6) + disc(118, 276, 6) + disc(134, 276, 6), at=0)
    sky = g('mv-cloud', cloud(150, 60)) + g('mv-cloud mv-cloud--b', cloud(592, 70, .8)) + g('mv-cloud', cloud(960, 50, .9))
    return g('mx-scene__far', sky, far), g('mx-scene__near', near), g('mv-ride mv-ride--tram', car)


def development():
    # Hills like the lines of a map: each keeps its shape as it steps down.
    def hill(k, pts, n, step):
        def line(dy):
            q = [(x, min(G, y + dy)) for x, y in pts]
            d = f'M{q[0][0]} {q[0][1]:g}'
            for (x0, y0), (x1, y1) in zip(q, q[1:]):
                c = (x1 - x0) * .45
                d += f'C{x0+c:g} {y0:g} {x1-c:g} {y1:g} {x1} {y1:g}'
            return d
        return p(k, line(0) + f'V{G}H{pts[0][0]}z') + p('f', ''.join(line(step * i) for i in range(1, n + 1)), at=pts[0][0])

    far = hill('t1', [(-20, 150), (150, 84), (330, 150), (520, 60), (740, 142), (940, 52), (1220, 140)], 4, 13)
    mid = hill('t2', [(-20, 196), (210, 172), (430, 206), (640, 170), (850, 204), (1050, 168), (1220, 194)], 3, 12)
    # A radio mast on the hill, sending.
    x, y = 520, 60
    far_mast = p('l', f'M{x-9} {y+6}L{x} {y-38}L{x+9} {y+6}M{x-6} {y-8}h12M{x-3.500} {y-20}h7') + p('k', disc(x, y - 40, 2.6))
    far_mast += ''.join(g('mv-wave', p('l', f'M{x-q} {y-40-q}a{q*1.42:.1f} {q*1.42:.1f} 0 0 0 0 {2*q}M{x+q} {y-40-q}a{q*1.42:.1f} {q*1.42:.1f} 0 0 1 0 {2*q}', at=x), style=f'--n:{n}') for n, q in enumerate((6, 11, 16)))
    # The school.
    s = 372
    near = p('t1', r(s, 200, 184, G - 200)) + p('t3', f'M{s-14} 200L{s+12} 168H{s+172}L{s+198} 200z')
    near += p('f', ''.join(f'M{s+12+i*20} 168L{s-14+i*26.500+0:g} 200' for i in range(1, 8)), at=s)
    near += p('t2', ''.join(r(a, 212, 24, 20) for a in (s + 12, s + 44, s + 116, s + 148))) + p('l', ''.join(vl(a + 12, 212, 20) for a in (s + 12, s + 44, s + 116, s + 148)))
    near += p('t3', r(s + 80, 214, 24, G - 214)) + p('l', hl(s - 14, 200, 212))
    near += flag(588, 146, G - 146, 28)
    # The water tower. It drips into a bucket.
    w = 640
    near += p('l', f'M{w+4} 166L{w-4} {G}M{w+48} 166L{w+56} {G}M{w+2} 188L{w+53} 226M{w+50} 188L{w-1} 226M{w+1.500} 188h49M{w-1.500} 226h55')
    near += p('t1', r(w, 122, 52, 40)) + p('t3', r(w, 138, 52, 24)) + p('l', hl(w - 5, 162, 62) + hl(w - 5, 166, 62)) + p('t2', f'M{w-5} 122L{w+26} 104L{w+57} 122z')
    near += p('l', f'M{w+26} 166V206H{w+76}v6', at=w) + g('mv-drop', p('k', f'M{w+76} 215q4 6 0 8q-4 -2 0 -8z')) + p('t3', f'M{w+68} 244h16l-2 12h-12z')
    # Two tents.
    for a, b, h in ((722, 78, 56), (788, 58, 42)):
        c = a + b / 2
        near += p('t1', f'M{a} {G}L{c:g} {G-h}L{a+b} {G}z') + p('t3', f'M{c-9:g} {G}L{c:g} {G-h}L{c+9:g} {G}z') + p('l', f'M{a-7} {G}L{a+b*.2:g} {G-h*.4:g}M{a+b+7} {G}L{a+b*.8:g} {G-h*.4:g}')
    # A wind pump, turning.
    q = 872
    near += p('l', f'M{q-15} {G}L{q-2} 128M{q+15} {G}L{q+2} 128M{q-12} 226h24M{q-9} 196h18M{q-6} 166h12M{q-12} 226L{q+9} 196M{q-9} 196L{q+6} 166')
    near += p('t3', f'M{q+4} 124h24l10 -9v24l-10 -9h-24z')
    blades = ''.join(f'<path class="t2" pathLength="1" style="--i:.72" transform="rotate({n*45} {q} 126)" d="M{q-1.500:g} 120L{q-6} 98h12L{q+1.500:g} 120z"/>' for n in range(8))
    near += g('mv-spin', blades, p('l', disc(q, 126, 27), at=q), p('k', disc(q, 126, 3.4)), style=f'transform-origin:{q}px 126px')
    # Solar panels, a house and trees.
    for a in (252, 306):
        near += p('t3', f'M{a} 244l12 -30h40l-12 30z') + p('l', f'M{a+13.300:g} 244l12 -30M{a+26.600:g} 244l12 -30M{a+6} 229h40M{a+22} 244v12')
    near += p('t1', r(1010, 206, 84, G - 206)) + p('t2', f'M1000 206L1052 172L1104 206z') + p('l', r(1024, 218, 18, 18)) + p('t3', r(1060, 218, 18, G - 218))
    near += tree(222, 66, 17, 't3') + tree(616, 50, 13, 't3') + tree(950, 72, 19, 't3') + tree(1132, 60, 16, 't3') + tree(86, 68, 18, 't3') + tree(130, 50, 13, 't3')
    # A car on its way.
    car = p('t1', 'M4 274v-15q0 -4 4 -4h12l8 -17h38l14 17l17 4q5 1 5 6v9z', at=0) + p('t3', 'M25 255l6 -12h13v12zM49 243h15l9 12h-24z', at=0) + p('l', 'M30 234h36M34 234v4M62 234v4', at=0)
    car += p('t2', disc(24, 274, 8) + disc(80, 274, 8), at=0) + p('k', disc(24, 274, 2.6) + disc(80, 274, 2.6), at=0)
    bird = lambda a, b: p('l', f'M{a} {b}q5 -7 9 0q4 -7 9 0')
    sky = g('mv-cloud', cloud(250, 62, .9)) + g('mv-cloud mv-cloud--b', cloud(690, 56)) + g('mv-birds', bird(760, 96), bird(784, 84), bird(806, 98))
    return g('mx-scene__far', sky, far, far_mast), g('mx-scene__near', mid, near), g('mv-ride mv-ride--car', car)


def svg(parts):
    far, near, ride = parts
    ground = p('t2', f'M-10 {G}h1220v60h-1220z', at=0)
    road = p('l', hl(-10, R, 1220), at=0)
    s = f'<svg class="mx-door__scene" viewBox="0 0 1200 300" preserveAspectRatio="xMidYMax slice" aria-hidden="true">{far}{ground}{near}{road}{ride}</svg>'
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
