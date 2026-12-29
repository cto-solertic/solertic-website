#!/usr/bin/env python3
"""The four drawings of Why Solertic on the homepage (index.html, .mx-why__art).

One family, plain geometry: a few hairlines that repeat a shape, and one solid piece they lead to, all in the color
of the words beside them.
  team      four circles that overlap, and the part all four share
  scope     frames set one inside the other, down to the piece that is agreed
  proof     a tick, checked again and again
  handover  arches that lead to an open door
They draw themselves in once and then stay still (css/mix.css). Run it, then source/seo.py.
"""
import math
import re

from build_doors import ROOT, disc

R = 99  # each is 200 x 200, round (100, 100)


def tick(y, x=82):
    """A tick with its point at (x, y), its arms cut off by the circle: the two ends and the point."""
    def end(way):  # up from the point at 45 degrees, to the circle
        dx, dy = x - 100, y - 100
        b = way * dx - dy
        t = -b / 2 + math.sqrt(b * b / 4 - (dx * dx + dy * dy - R * R) / 2)
        return f'{x + way * t:.2f} {y - t:.2f}'
    return end(-1), f'{x} {y:g}', end(1)


def team():
    r, d, c = 57, 42, 100
    t = (-d + math.sqrt(2 * r * r - d * d)) / 2
    a, b = f'{c-t:.2f}', f'{c+t:.2f}'
    arc = f'A{r} {r} 0 0 1 '
    return ([disc(c, c - d, r), disc(c + d, c, r), disc(c, c + d, r), disc(c - d, c, r)],
            f'M{a} {a}{arc}{b} {a}{arc}{b} {b}{arc}{a} {b}{arc}{a} {a}z')


def scope():
    sides = (198, 162, 126, 90)
    return ['M1 1H199V199H1z'] + [f'M1 {199-s}H{1+s}V199' for s in sides[1:]], 'M1 145H55V199H1z'


def proof():
    lines = [disc(100, 100, R)]
    for y in (76, 100, 124, 164, 188):
        a, p, b = tick(y)
        lines.append(f'M{a}L{p}L{b}')
    (a, p, b), (c, q, d) = tick(137), tick(151)
    return lines, f'M{a}L{p}L{b}A{R} {R} 0 0 1 {d}L{q}L{c}A{R} {R} 0 0 1 {a}z'


def handover():
    arch = lambda w: f'M{100-w} 199V100a{w} {w} 0 0 1 {2*w} 0V199'
    return ['M1 199H199'] + [arch(w) for w in (99, 79, 59, 39)], arch(19) + 'z'


def run():
    f = ROOT / 'index.html'
    s = f.read_text()
    for name, (lines, solid) in (('team', team()), ('scope', scope()), ('proof', proof()), ('handover', handover())):
        body = ''.join(f'<path pathLength="1" style="--i:{i}" d="{d}"/>' for i, d in enumerate(lines))
        art = f'<svg class="mx-why__art mx-why__art--{name}" viewBox="0 0 200 200" aria-hidden="true">{body}<path class="k" d="{solid}"/></svg>'
        s, n = re.subn(rf'<svg class="mx-why__art mx-why__art--{name}".*?</svg>', lambda m: art, s, count=1, flags=re.S)
        assert n == 1, name
    f.write_text(s)
    print('Why Solertic drawn')


if __name__ == '__main__':
    run()
