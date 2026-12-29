#!/usr/bin/env python3
"""The drawings along the bottom of the two We Work With cards on the homepage (index.html, .mx-door__scene).

Both are infographics made of familiar symbols that circle something in the middle, and they must not look like each other:
- Businesses and Government: a public building on a square plate. A shop, a briefcase, an office, a charity and a growing
  chart go round it on a square track, in square frames.
- International Development: a turning globe. Health, education, water, farming and community go round it in circles.

Fine navy lines, light blue tints, and one solid blue for accents. Each is 1200 x 300 and stands on the bottom of its
card. A card shows as much of the middle as its width allows, so what matters stands between x = 300 and x = 900.
js/doors.js turns the globe, moves the symbols and starts the motion; css/mix.css has the colours, so a card can turn blue and the drawing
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


def g(cls, *paths):
    return f'<g class="{cls}">' + ''.join(paths) + '</g>'


# --- What goes round ------------------------------------------------------------------------------------------
CX, CY, ORBIT, RIM, CORNER = 600, 330, 268, 212, 90  # js/doors.js has the same numbers


def on_circle(s):
    """Where a symbol is after s along the track, clockwise from the top: x, y, and the angle of its line to the middle."""
    a = s / ORBIT
    return CX + ORBIT * math.sin(a), CY - ORBIT * math.cos(a), math.degrees(a)


def on_square(s):
    """The same on a square with round corners."""
    half, quarter = ORBIT - CORNER, 2 * (ORBIT - CORNER) + math.pi * CORNER / 2
    k, v = divmod((s + half) % (4 * quarter), quarter)
    f = max(0, (v - 2 * half) / CORNER)
    x, y = (v - half, -ORBIT) if not f else (half + CORNER * math.sin(f), -(half + CORNER * math.cos(f)))
    for _ in range(int(k)):
        x, y = -y, x
    return CX + x, CY + y, math.degrees(f) + 90 * k


def symbols(where, length, frame, keys):
    """Each symbol twice, so about five are always in view. A line ties each one to the thing in the middle."""
    out, n = '', len(keys) * 2
    for i in range(n):
        x, y, a = where(length * i / n)
        icon = ''.join(p('kl', d, x) for d in DATA['icons'][keys[i % len(keys)]])
        out += (f'<g class="orb" transform="translate({x:.1f} {y:.1f})"><g transform="rotate({a:.1f})">'
                + p('l', f'M0 20V{ORBIT-RIM}', x) + p('k', disc(0, ORBIT - RIM, 4), x) + '</g>'
                + p('t1', frame, x) + f'<g transform="translate(-14.4 -14.4) scale(1.2)">{icon}</g></g>')
    return out


def tracks(shape, dots):
    """Wide, faint bands to the sides of the card, the dotted track, and an outer line that goes the other way.
    pathLength is a whole number of dashes, so there is no seam where the line meets itself."""
    bands = ''.join(f'<path class="ring" d="{shape(q)}"/>' for q in (660, 540, 420, 320))
    return g('mx-scene__far', bands), f'<path class="mv-orbit" pathLength="{dots*11}" d="{shape(ORBIT)}"/><path class="mv-arc" pathLength="2100" d="{shape(312)}"/>'


# --- Businesses and Government ---------------------------------------------------------------------------
def square(q):
    """A square round the middle, q from it, its corners round enough to run beside the track."""
    c = max(34, CORNER + q - ORBIT)
    h = q - c
    return f'M{CX} {CY-q}h{h}' + ''.join(f'a{c} {c} 0 0 1 {dx*c} {dy*c}{t}' for dx, dy, t in ((1, 1, f'v{2*h}'), (-1, 1, f'h{-2*h}'), (-1, -1, f'v{-2*h}'), (1, -1, f'h{h}'))) + 'z'


def building():
    """A public building: steps, columns, a pediment with a clock."""
    m = CX
    out = p('t2', f'M{m-164} 206L{m-7} 146q7 -3 14 0L{m+164} 206z', 440) + p('t1', rr(m - 170, 206, 340, 11, 4) + rr(m - 156, 217, 312, 9, 2), 430)
    out += ''.join(p('t1', rr(m + v - 13, 226, 26, 7, 2) + rr(m + v - 9, 233, 18, 56, 1), m + v) + f'<path class="col" style="--n:{n}" d="{rr(m+v-8.4, 233.6, 16.8, 54.8, 1)}"/>'
                   for n, v in enumerate((-138, -90, -46, 46, 90, 138)))
    out += p('t3', top(m - 20, 240, 40, 49, 20), 600) + p('l', f'M{m} 240v49', 600)
    out += p('t1', rr(m - 166, 289, 332, 9, 3) + rr(m - 180, 298, 360, 40, 3), 420)
    out += p('t1', disc(m, 181, 17), 600) + p('l', f'M{m} 181h7', 600) + f'<g class="hand">{p("kl", f"M{m} 181v-11", 600)}</g>'
    return out


def business():
    far, track = tracks(square, 181)
    plate = p('t1', square(RIM), 390)
    length = 8 * (ORBIT - CORNER) + 2 * math.pi * CORNER
    return far + track + plate + building() + g('orbs orbs--square', symbols(on_square, length, rr(-25, -25, 50, 50, 12), ('shop', 'briefcase', 'office', 'nonprofit', 'growth')))


# --- International Development -----------------------------------------------------------------------------
R, TILT, START = RIM, -20, 18  # js/doors.js has the same numbers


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
    far, track = tracks(lambda q: f'M{CX} {CY-q}a{q} {q} 0 0 1 0 {2*q}a{q} {q} 0 0 1 0 {-2*q}z', 153)
    ball = p('t1', disc(CX, CY, R), 390) + p('f globe__lines', meridians(START), 420) + p('f', parallels(), 400)
    ball += p('t3 globe__land', globe_land(START), 430) + p('l', disc(CX, CY, R), 390)
    return far + track + ball + g('orbs', symbols(on_circle, 2 * math.pi * ORBIT, disc(0, 0, 26), ('health', 'education', 'water', 'farming', 'community')))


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
