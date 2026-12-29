#!/usr/bin/env python3
"""The drawings along the bottom of the two We Work With cards on the homepage (index.html, .mx-door__scene).

Both are infographics made of familiar symbols that circle something in the middle, and they must not look like each other:
- Businesses and Government: a public building on a square plate. A shop, a briefcase, an office, a charity and a growing
  chart go round it on a square track, in square frames.
- International Development: a turning globe. Health, education, water, farming and community go round it in circles.

Fine navy lines, light blue tints, and one solid blue for accents. Each is 1200 x 300 and stands on the bottom of its
card. A card shows as much of the middle as its width allows, so what matters stands between x = 300 and x = 900.
js/doors.js turns the globe, moves the symbols and starts the motion; css/mix.css has the colours, so a card can turn blue and the drawing
can follow. doors.json holds the coastlines (Natural Earth, public domain, simplified). The icons are drawn here, in the
style of the drawings: fine lines, a tint or two, and one solid blue detail each.

Classes: t1, t2, t3 = a tint with a line round it; l = a line; f = a fine, lighter line; k = solid blue; kl = a blue line; d = a small detail (left out on phones).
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


# --- The icons, about 34 wide, each round (0, 0) -------------------------------------------------------------
def scallops(turns):
    return ''.join(f'M{-16+i*6.4:.1f} -6h6.4v2.800a3.2 3.2 0 0 1 -6.4 0z' for i in turns)


PERSON = lambda x, y, k: f'M{x-9*k:g} {y}v{-4.500*k:g}a{9*k:g} {9*k:g} 0 0 1 {18*k:g} 0v{4.500*k:g}z'
ICONS = {
    'shop': [('t2', 'M-13 -1V14.500H13V-1z'), ('t1', 'M-12.500 -15.500h25L16 -6H-16z'), ('d', 'M-7.500 -15.500L-9.600 -6M-2.500 -15.500L-3.200 -6M2.500 -15.500L3.200 -6M7.500 -15.500L9.600 -6'),
             ('t1', scallops((1, 3))), ('k', scallops((0, 2, 4))), ('t3', top(2.5, 3, 7.5, 11.5, 1.5)), ('t1', rr(-10, 3, 9, 6.5, 1)), ('d', 'M-5.500 3v6.500M8 8.500v1.500'), ('l', 'M-16 14.500H16')],
    'briefcase': [('l', 'M-6 -9v-2.500q0 -3 3 -3h6q3 0 3 3v2.500'), ('t2', rr(-16, -9, 32, 23, 4)), ('t3', 'M-16 -1v-4q0 -4 4 -4h24q4 0 4 4v4Q8 4 0 4T-16 -1z'),
                  ('k', rr(-3, 1, 6, 5.5, 1.5)), ('d', 'M-12 10.500h24M-11 -9v2.500M11 -9v2.500')],
    'office': [('t3', top(2, -5, 12, 19.5, 2)), ('t2', top(-13, -16, 17, 30.5, 2.5)), ('l', ''.join(rr(x, y, 3.4, 3.4, .6) for x in (-9.6, -2.8) for y in (-12, -5.6, .8))),
               ('k', top(-7, 8, 5, 6.5, 1.5)), ('d', 'M7 -1h4M7 3h4M7 7h4M-4.500 -16v-2.500'), ('l', 'M-16.500 14.500H16.500')],
    'nonprofit': [('k', 'M2 0C-6 -5.500 -6.500 -12.500 -2.300 -14.200C0 -15 1.500 -13.500 2 -12C2.500 -13.500 4 -15 6.300 -14.200C10.500 -12.500 10 -5.500 2 0z'),
                  ('t2', 'M-11 4.500C-7 1.500 -4 2 -1 4.500H4.500C7.500 4.500 7.500 8.500 4.500 8.500H8L13.500 5.300C16.500 3.800 18.200 7 15.700 8.900L7.500 14.500C5.500 15.700 3 15.700 1 15.200L-6 13.200H-11z'),
                  ('l', 'M4.500 8.500H-1.500'), ('t3', rr(-16.5, 3, 5.5, 12, 1.2)), ('d', 'M-14 11.800v.6')],
    'growth': [('d', 'M-14 -9H15M-14 -2.500H15M-14 4H15'), ('t2', top(-11, 5, 5.2, 9, 1) + top(-3.4, 1, 5.2, 13, 1)), ('t3', top(4.2, -3.5, 5.2, 17.5, 1)),
               ('kl', 'M-11.500 -.500L-3.500 -6L2.500 -4L13 -14'), ('kl', 'M8 -14.500H13.500V-9'), ('l', 'M-15.500 -15.500V14H16')],
    'health': [('t3', 'M0 15C-21 2 -18 -13.500 -8.500 -13.500C-4.500 -13.500 -1.500 -11.500 0 -8.500C1.500 -11.500 4.500 -13.500 8.500 -13.500C18 -13.500 21 2 0 15z'),
               ('d', 'M-12 -5.500C-11.800 -8 -10.500 -9.300 -8.500 -9.600'), ('kl', 'M-13.500 1.500H-6L-3 -4L1 7L4 -1L5.500 1.500H13.500')],
    'education': [('t1', 'M-17 -8.500V13C-11 11 -4 11.500 0 14.500C4 11.500 11 11 17 13V-8.500'), ('t2', 'M0 -9C-4 -12.500 -10 -13 -15 -11.500V10C-10 8.500 -4 9 0 12.500z'), ('t3', 'M0 -9C4 -12.500 10 -13 15 -11.500V10C10 8.500 4 9 0 12.500z'),
                  ('d', 'M-11.500 -6.500C-8.500 -7 -6 -6.500 -3.500 -5M-11.500 -2C-8.500 -2.500 -6 -2 -3.500 -.500M-11.500 2.500C-8.500 2 -6 2.500 -3.500 4M3.500 4C6 2.500 8.500 2 11.500 2.500'), ('k', 'M7 -12V-2.500L9.500 -4.700L12 -2.500V-12.200C10.300 -12.500 8.700 -12.400 7 -12z')],
    'water': [('t2', 'M-2 -16.500C5 -8 10 -2 10 4.500A12 12 0 0 1 -14 4.500C-14 -2 -9 -8 -2 -16.500z'), ('t3', 'M-13.900 3Q-10.900 .500 -8 3T-2 3T4 3T9.900 3A12 12 0 1 1 -13.900 3z'),
              ('d', 'M-9.500 8.500A8.500 8.500 0 0 0 -5 12.300M-6.500 -5.500L-4.500 -8.500'), ('k', 'M12 -14.500C14.500 -11.300 16 -9.500 16 -7.500A4 4 0 0 1 8 -7.500C8 -9.500 9.500 -11.300 12 -14.500z')],
    'farming': [('l', 'M0 10.500V-4'), ('t3', 'M0 3C-10 4 -15 -2 -15.500 -9C-7 -10 0 -6.500 0 3z'), ('t2', 'M0 -4C0 -12 6 -16.500 15 -16C15.500 -8 10 -3 0 -4z'),
                ('d', 'M-11.500 -5.500C-7 -4.500 -3 -1.500 0 3M11 -12.500C7 -11 3 -8 0 -4'), ('k', 'M-14 15C-10 9 10 9 14 15z'), ('l', 'M-16.500 15H16.500')],
    'community': [('t2', disc(-11.5, -5, 3.7) + disc(11.5, -5, 3.7) + PERSON(-10.5, 13, .72) + PERSON(10.5, 13, .72)), ('t3', PERSON(0, 14, 1)), ('t1', disc(0, -8.5, 5.4)),
                  ('k', 'M0 11.500C-4.500 8.500 -4.700 5 -2.200 4.500C-1.200 4.300 -.400 4.900 0 5.700C.4 4.900 1.200 4.300 2.200 4.500C4.700 5 4.500 8.500 0 11.500z')],
}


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
        icon = ''.join(p(k, d, x) for k, d in ICONS[keys[i % len(keys)]])
        out += (f'<g class="orb" transform="translate({x:.1f} {y:.1f})"><g transform="rotate({a:.1f})">'
                + p('l', f'M0 20V{ORBIT-RIM}', x) + p('k', disc(0, ORBIT - RIM, 4), x) + '</g>'
                + p('t1', frame, x) + f'<g class="icon">{icon}</g></g>')
    return out


def tracks(shape, dots):
    """Wide, faint bands to the sides of the card, and the dotted track.
    pathLength is a whole number of dashes, so there is no seam where the line meets itself."""
    bands = ''.join(f'<path class="ring" d="{shape(q)}"/>' for q in (660, 540, 420, 320))
    return g('mx-scene__far', bands), f'<path class="mv-orbit" pathLength="{dots*11}" d="{shape(ORBIT)}"/>'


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
    return far + track + plate + building() + g('orbs orbs--square', symbols(on_square, length, rr(-27, -27, 54, 54, 13), ('shop', 'briefcase', 'office', 'nonprofit', 'growth')))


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
    return far + track + ball + g('orbs', symbols(on_circle, 2 * math.pi * ORBIT, disc(0, 0, 28), ('health', 'education', 'water', 'farming', 'community')))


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
