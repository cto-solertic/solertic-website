#!/usr/bin/env python3
"""The drawings along the bottom of the two We Work With cards on the homepage (index.html, .mx-door__scene).

Both are infographics made of familiar symbols, and they must not look like each other:
- Businesses and Government: a rising bar chart. Its bars carry a shop, a briefcase, people (non-profits) and a
  government building, in the order of the card's text, under a growth line.
- International Development: a globe, with health, education, water, farming and community around it.

Fine navy lines, light blue tints, and one solid blue for accents. Each is 1200 x 300 and stands on the bottom of its
card. A card shows as much of the middle as its width allows, so what matters stands between x = 300 and x = 900.
js/doors.js turns the globe and starts the motion; css/mix.css has the colours, so a card can turn blue and the drawing
can follow. doors.json holds the coastlines (Natural Earth, public domain, simplified) and the icons (Hugeicons).

Classes: t1, t2, t3 = a tint with a line round it; l = a line; f = a fine, lighter line; k = solid blue; kl = a blue line.
Run it, then source/seo.py.
"""
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / 'source' / 'doors.json').read_text())


def rr(x, y, w, h, q=3):
    """A box with round corners."""
    q = min(q, w / 2, h / 2)
    a = lambda dx, dy: f'a{q:g} {q:g} 0 0 1 {dx:g} {dy:g}'
    return f'M{x+q:g} {y:g}h{w-2*q:g}{a(q, q)}v{h-2*q:g}{a(-q, q)}h{2*q-w:g}{a(-q, -q)}v{2*q-h:g}{a(q, -q)}z'


def top(x, y, w, h, q=8):
    """A box with round corners at the top only."""
    return f'M{x:g} {y+h:g}V{y+q:g}a{q} {q} 0 0 1 {q} {-q}h{w-2*q:g}a{q} {q} 0 0 1 {q} {q}V{y+h:g}z'


def disc(x, y, q):
    return f'M{x-q:g} {y:g}a{q:g} {q:g} 0 1 0 {2*q:g} 0a{q:g} {q:g} 0 1 0 {-2*q:g} 0z'


def p(k, d, at, extra=''):
    """A path. at (0 to 1200) says when the sweep from left to right reaches it and it starts to draw."""
    length = '' if k == 'k' else ' pathLength="1"'
    return f'<path class="{k}"{length} style="--i:{max(0, min(1, at / 1200)):.2f}"{extra} d="{d}"/>'


def g(cls, *paths, n=None, at=None):
    style = f' style="--n:{n}"' if n is not None else ''
    move = f' transform="translate({at[0]:g} {at[1]:g})"' if at else ''
    return f'<g{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}{style}{move}>' + ''.join(paths) + '</g>'


# --- Businesses and Government ---------------------------------------------------------------------------
# Each symbol stands on (0, 0), about 70 wide.
def shop(x):
    aw = lambda i: f'M{-36+i*12} -40h12v11a6 6 0 0 1 -12 0z'
    return (p('t1', top(-31, -40, 62, 40, 3), x) + p('k', ''.join(aw(i) for i in (0, 2, 4)), x) + p('t1', ''.join(aw(i) for i in (1, 3, 5)), x)
            + p('l', 'M-36 -40L-31 -52H31L36 -40z', x) + p('t3', top(8, -21, 15, 21, 3), x) + p('l', rr(-23, -20, 23, 12, 2), x))


def briefcase(x):
    return (p('l', 'M-13 -44v-6q0 -6 6 -6h14q6 0 6 6v6', x) + p('t1', rr(-34, -44, 68, 44, 7), x)
            + p('l', 'M-34 -27Q0 -12 34 -27', x) + p('k', rr(-6, -25, 12, 10, 3), x))


def people(x):
    side = lambda s: p('t2', disc(s * 25, -38, 7.5), x) + p('t2', f'M{s*25-14} 0v-10a14 14 0 0 1 28 0v10z', x)
    heart = 'M0 -7C-9 -13 -9 -21 -4 -21C-2 -21 -1 -20 0 -18.500C1 -20 2 -21 4 -21C9 -21 9 -13 0 -7z'
    return side(-1) + side(1) + p('t1', disc(0, -49, 10), x) + p('t1', 'M-20 0v-14a20 20 0 0 1 40 0v14z', x) + p('k', heart, x)


def government(x):
    cols = ''.join(rr(v, -38, 7, 28, 1.5) for v in (-29, -15.5, -2, 11.5, 25))
    return (p('t1', rr(-40, -6, 80, 6, 2) + rr(-35, -11, 70, 5, 2), x) + p('t1', cols, x) + p('t1', rr(-37, -44, 74, 6, 2), x)
            + p('t2', 'M-38 -44L-3 -63q3 -1.600 6 0L38 -44z', x) + p('k', disc(0, -52, 3.6), x))


def business():
    grid = p('f', ''.join(f'M-10 {y}h1220' for y in (60, 120, 180, 240)), 0)
    bars, w, step = '', 122, 150
    # From the far left to the far right; only the four in the middle carry a symbol.
    for n, (h, tint, thing) in enumerate(((22, 't1', None), (38, 't1', None), (62, 't1', shop), (98, 't2', briefcase), (134, 't2', people),
                                          (170, 't3', government), (206, 't2', None), (236, 't1', None))):
        mid = 68 + n * step
        body = p(tint if thing else tint + ' soft', top(mid - w / 2, 300 - h, w, h + 40, 9), mid)
        if thing:
            body += g('', thing(mid), at=(mid, 300 - h))
        bars += g('mv-grow', g('mv-float', body, n=n), n=n)
    line = 'M296 184C480 158 640 82 878 16'
    growth = p('kl', line, 300) + p('kl', 'M856 9L880 15.500L866 36', 880) + f'<path class="mv-run" d="{line}"/>'
    return g('mx-scene__far', grid) + bars + growth


# --- International Development -----------------------------------------------------------------------------
CX, CY, R, TILT, START = 600, 330, 212, -20, 18  # js/doors.js has the same numbers


def globe_land(lon0):
    """The coastlines as seen from above (TILT, lon0). js/doors.js does the same for every frame."""
    s0, c0, out = math.sin(math.radians(TILT)), math.cos(math.radians(TILT)), ''

    def see(lon, lat):
        a, b = math.radians(lat), math.radians(lon - lon0)
        return (math.cos(a) * math.sin(b), s0 * math.cos(a) * math.cos(b) - c0 * math.sin(a), s0 * math.sin(a) + c0 * math.cos(a) * math.cos(b))

    at = lambda q: f'{CX+q[0]*R:.1f} {CY+q[1]*R:.1f}'
    half = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)

    def soft(run):
        """The rest of a coastline as one soft curve."""
        return ''.join(f'Q{at(run[i])} {at(half(run[i], run[i + 1]) if i < len(run) - 2 else run[i + 1])}' for i in range(1, len(run) - 1)) or 'L' + at(run[-1])

    def edge(a, b):
        t = a[2] / (a[2] - b[2])
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        k = math.hypot(x, y)
        return (x / k, y / k, 0)

    for ring in DATA['land']:
        pts = [see(*c) for c in ring]
        if all(q[2] > 0 for q in pts):
            mid = half(pts[-1], pts[0])
            out += 'M' + at(mid) + soft([mid, *pts, mid]) + 'z'
            continue
        if all(q[2] <= 0 for q in pts):
            continue
        runs, first = [], next(i for i in range(len(pts)) if pts[i - 1][2] <= 0 < pts[i][2])
        for i in range(len(pts)):
            a, b = pts[(first + i - 1) % len(pts)], pts[(first + i) % len(pts)]
            if a[2] <= 0 < b[2]:
                runs.append([edge(a, b)])
            if b[2] > 0:
                runs[-1].append(b)
            elif a[2] > 0:
                runs[-1].append(edge(a, b))
        left = list(range(len(runs)))
        while left:
            start = i = left[0]
            out += 'M' + at(runs[i][0])
            while True:
                left.remove(i)
                out += soft(runs[i])
                end = math.atan2(runs[i][-1][1], runs[i][-1][0])
                gap = lambda j: (math.atan2(runs[j][0][1], runs[j][0][0]) - end) % (2 * math.pi)
                i = min([*left, start], key=gap)
                out += f'A{R} {R} 0 {int(gap(i) > math.pi)} 1 {at(runs[i][0])}'
                if i == start:
                    break
            out += 'z'
    return out


def meridians(lon0):
    s0, c0, out = math.sin(math.radians(TILT)), math.cos(math.radians(TILT)), ''
    for m in range(0, 360, 30):
        pen = False
        for lat in range(-60, 91, 10):
            a, b = math.radians(lat), math.radians(m - lon0)
            z = s0 * math.sin(a) + c0 * math.cos(a) * math.cos(b)
            if z > 0:
                out += f'{"L" if pen else "M"}{CX+R*math.cos(a)*math.sin(b):.1f} {CY+R*(s0*math.cos(a)*math.cos(b)-c0*math.sin(a)):.1f}'
            pen = z > 0
    return out


def parallels():
    s0, c0, out = math.sin(math.radians(TILT)), math.cos(math.radians(TILT)), ''
    for lat in (-30, 0, 30, 60):
        pen = False
        for lon in range(-180, 181, 6):
            a, b = math.radians(lat), math.radians(lon)
            z = s0 * math.sin(a) + c0 * math.cos(a) * math.cos(b)
            if z > 0:
                out += f'{"L" if pen else "M"}{CX+R*math.cos(a)*math.sin(b):.1f} {CY+R*(s0*math.cos(a)*math.cos(b)-c0*math.sin(a)):.1f}'
            pen = z > 0
    return out


def development():
    # Wide, faint rings fill the card to its sides.
    rings = ''.join(f'<path class="ring" d="{disc(CX, CY, q)}"/>' for q in (660, 540, 420, 320))
    ball = p('t1', disc(CX, CY, R), 390) + p('f globe__lines', meridians(START), 420) + p('f', parallels(), 400)
    ball += p('t3 globe__land', globe_land(START), 430) + p('l', disc(CX, CY, R), 390)
    orbit, out = 268, ''
    for n, (key, a) in enumerate((('health', -66), ('education', -33), ('water', 0), ('farming', 33), ('community', 66))):
        s, c = math.sin(math.radians(a)), -math.cos(math.radians(a))
        x, y = CX + s * orbit, CY + c * orbit
        spoke = f'M{CX+s*R:.1f} {CY+c*R:.1f}L{CX+s*(orbit-26):.1f} {CY+c*(orbit-26):.1f}'
        icon = ''.join(p('kl', d, x) for d in DATA['icons'][key])
        out += p('l', spoke, x) + p('k', disc(round(CX + s * R, 1), round(CY + c * R, 1), 4), x)
        out += g('mv-grow', g('mv-float', p('t1', disc(round(x, 1), round(y, 1), 26), x) + f'<g transform="translate({x-14.4:.1f} {y-14.4:.1f}) scale(1.2)">{icon}</g>', n=n), n=n + 2)
    path = f'M{CX-orbit} {CY}A{orbit} {orbit} 0 0 1 {CX+orbit} {CY}'
    return g('mx-scene__far', rings) + f'<path class="mv-orbit" d="{path}"/>' + ball + out


def svg(body):
    s = f'<svg class="mx-door__scene" viewBox="0 0 1200 300" preserveAspectRatio="xMidYMax slice" aria-hidden="true">{body}</svg>'
    return re.sub(r'(\.\d*?[1-9])0+(?=\D)|\.0+(?=\D)', lambda m: m.group(1) or '', s)


def run():
    f = ROOT / 'index.html'
    s = f.read_text()
    for key, body in (('business', business()), ('development', development())):
        pat = rf'(<a class="mx-door mx-door--{key}".*?)<svg class="mx-door__scene".*?</svg>'
        s, n = re.subn(pat, lambda m: m.group(1) + svg(body), s, count=1, flags=re.S)
        assert n == 1, key
    f.write_text(s)
    # The coastlines the globe turns with.
    f = ROOT / 'js' / 'doors.js'
    land = json.dumps([[v for c in ring for v in c] for ring in DATA['land']], separators=(',', ':'))
    f.write_text(re.sub(r'const LAND = .*?; //', lambda m: f'const LAND = {land}; //', f.read_text(), count=1, flags=re.S))
    print('drawings made')


if __name__ == '__main__':
    run()
