#!/usr/bin/env python3
"""The pictures along the bottom of the two We Work With cards on the homepage (index.html, .mx-door__scene).

Each is a wide, flat drawing, 1200 x 300, standing on the bottom edge of its card. A card shows as much of the
middle as its width allows, so the main things stand between x = 280 and x = 920 and the rest is extra.
Four colours, set in css/mix.css, so a card can turn blue and the drawing can follow:
a = far away, b = behind, c = in front, d = light (windows, doors).
Run it, then source/seo.py.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
G = 282  # the ground


def r(x, y, w, h, rx=0):
    return f'M{x} {y}h{w}v{h}h{-w}z' if not rx else f'M{x+rx} {y}h{w-2*rx}q{rx} 0 {rx} {rx}v{h-rx}h{-w}v{-(h-rx)}q0 {-rx} {rx} {-rx}z'


def disc(x, y, q):
    return f'M{x-q} {y}a{q} {q} 0 1 0 {2*q} 0a{q} {q} 0 1 0 {-2*q} 0z'


def grid(x, y, cols, rows, w, h, gx, gy):
    return ''.join(r(x + i * (w + gx), y + j * (h + gy), w, h) for i in range(cols) for j in range(rows))


def p(k, *d):
    return f'<path class="{k}" d="{"".join(d)}"/>'


def group(depth, *paths):
    return f'<g class="mx-scene__{depth}">' + ''.join(paths) + '</g>'


def tree(x, h=62, q=20):
    """A round-topped tree: a trunk and three discs."""
    return r(x - 2.5, G - h + q, 5, h - q) + disc(x, G - h + 4, q) + disc(x - q * .62, G - h + q * .85, q * .72) + disc(x + q * .62, G - h + q * .85, q * .72)


def lamp(x):
    return r(x - 1.5, G - 74, 3, 74) + r(x - 1.5, G - 74, 20, 3) + r(x + 11, G - 71, 10, 5)


def shop(x, w, h, stripes):
    """A shop: wall, sign, striped awning, window and door."""
    n, s, top = stripes, w / stripes, G - h
    wall = r(x, top, w, h) + r(x - 4, top - 6, w + 8, 8)
    aw = G - 78
    dark = ''.join(f'M{x+i*s:.1f} {aw}h{s:.1f}v20a{s/2:.1f} {s/2:.1f} 0 0 1 {-s:.1f} 0z' for i in range(0, n, 2))
    light = ''.join(f'M{x+i*s:.1f} {aw}h{s:.1f}v20a{s/2:.1f} {s/2:.1f} 0 0 1 {-s:.1f} 0z' for i in range(1, n, 2))
    front = r(x + 10, G - 42, w - 52, 30) + r(x + w - 32, G - 46, 22, 46)
    up = grid(x + 14, top + 9, 3, 1, 14, h - 98, (w - 70) / 2, 0)
    return wall, dark, light + front + up


def business():
    far = [(0, 120, 70), (66, 168, 54), (150, 104, 62), (206, 190, 48), (262, 140, 60), (330, 214, 56), (392, 168, 70), (470, 246, 52),
           (528, 196, 62), (596, 150, 50), (700, 176, 60), (846, 232, 58), (910, 178, 66), (984, 214, 50), (1040, 142, 74), (1120, 186, 80)]
    a = ''.join(r(x, G - h, w, h) for x, h, w in far) + r(494, 18, 4, 20) + r(873, 32, 4, 20)
    # Offices behind the street.
    b = r(236, G - 150, 66, 150) + r(430, G - 186, 84, 186) + r(560, G - 128, 60, 128) + r(918, G - 156, 80, 156) + r(1096, G - 126, 104, 126) + r(0, G - 96, 80, 96)
    bw = grid(248, G - 138, 3, 5, 8, 12, 9, 12) + grid(444, G - 172, 4, 4, 8, 14, 8, 14) + grid(932, G - 142, 4, 4, 8, 12, 7, 12) + grid(1110, G - 112, 5, 3, 9, 12, 8, 14) + grid(12, G - 82, 3, 2, 10, 14, 13, 14)
    shops = [shop(296, 124, 128, 7), shop(428, 104, 112, 6), shop(96, 118, 118, 7)]
    c = d = aw = ''
    for wall, dark, light in shops:
        c += wall; aw += dark; d += light
    # The town hall: steps, columns, a pediment, and a clock tower with a flag.
    hx, hw = 610, 236
    mid = hx + hw / 2
    c += r(hx - 14, G - 8, hw + 28, 8) + r(hx - 6, G - 16, hw + 12, 8) + r(hx, G - 96, hw, 80) + r(hx - 6, G - 104, hw + 12, 8)
    c += f'M{mid-62} {G-104}L{mid} {G-138}L{mid+62} {G-104}z' + r(mid - 21, G - 196, 42, 80) + r(mid - 26, G - 202, 52, 7)
    c += f'M{mid-21} {G-202}Q{mid-19} {G-230} {mid} {G-234}Q{mid+19} {G-230} {mid+21} {G-202}z' + r(mid - 1.5, G - 268, 3, 36)
    flag = f'M{mid+1.5} {G-268}q9 -5 17 0t17 0v17q-8 5 -17 0t-17 0z'
    d += disc(mid, G - 174, 12) + r(mid - 50, G - 90, 100, 74)
    cols = ''.join(r(mid - 50 + i * 22.75, G - 90, 9, 74) for i in range(5)) + r(mid - 9.5, G - 56, 19, 40)
    hands = r(mid - 1, G - 183, 2.4, 10) + r(mid - 1, G - 175.2, 8, 2.4)
    d += grid(hx + 12, G - 80, 2, 2, 13, 20, 11, 12) + grid(hx + hw - 49, G - 80, 2, 2, 13, 20, 11, 12)
    # A clinic on the right, a delivery van on the street.
    c += r(1010, G - 84, 92, 84) + r(1006, G - 90, 100, 8)
    d += grid(1022, G - 70, 3, 1, 16, 18, 10, 0) + r(1046, G - 36, 20, 36)
    van = f'M916 {G-10}v-34h58l16 17v17z'
    vl = f'M962 {G-39}h9l11 12h-20z' + disc(930, G - 9, 3.4) + disc(975, G - 9, 3.4)
    wheels = disc(930, G - 9, 9) + disc(975, G - 9, 9)
    trees = tree(272, 58, 17) + tree(574, 66, 19) + tree(1150, 70, 21) + tree(232, 46, 14) + tree(60, 64, 20)
    return (group('far', p('a', a)) + group('mid', p('b', b), p('d', bw))
            + group('near', p('b', trees), p('c', c), p('d', d), p('c', aw, cols, hands, flag, lamp(560)),
                    p('c', van, wheels), p('d', vl)))


def development():
    # Hills, far to near.
    a = f'M0 {G}V168L92 112L158 152L286 58L372 128L430 96L540 172L650 92L728 146L842 44L952 136L1032 100L1120 158L1200 118V{G}z'
    b = f'M0 {G}V214Q110 176 236 210T470 206T700 212T930 196T1200 214V{G}z'
    # Rows of a field on the near hill.
    rows = ''.join(f'M{x} {G}Q{x+dx*.45:.0f} 246 {x+dx} 222h3Q{x+dx*.45+8:.0f} 246 {x+9} {G}z' for x, dx in ((40, 60), (66, 48), (92, 36), (118, 24), (144, 12), (170, 0), (196, -12), (222, -24), (248, -36)))
    # The school: a long roof, windows, a door, a flag.
    sx = 306
    c = f'M{sx-14} {G-74}L{sx+14} {G-108}H{sx+182}L{sx+210} {G-74}z' + r(sx, G - 74, 196, 74)
    c += r(sx + 236, G - 150, 3.4, 150)
    flag = f'M{sx+239} {G-150}q10 -5 19 0t19 0v20q-9 5 -19 0t-19 0z'
    d = grid(sx + 14, G - 56, 2, 1, 24, 24, 12, 0) + grid(sx + 122, G - 56, 2, 1, 24, 24, 12, 0) + r(sx + 86, G - 50, 24, 50)
    bars = ''.join(r(x + 11, G - 56, 2, 24) + r(x, G - 45, 24, 2) for x in (sx + 14, sx + 50, sx + 122, sx + 158))
    # The water tower and its tap.
    wx = 604
    c += r(wx, G - 172, 66, 48) + f'M{wx-5} {G-172}L{wx+33} {G-192}L{wx+71} {G-172}z' + r(wx - 4, G - 126, 74, 6)
    legs = r(wx + 4, G - 122, 5, 122) + r(wx + 57, G - 122, 5, 122) + r(wx + 4, G - 64, 58, 4) + r(wx + 31, G - 122, 4, 122)
    legs += f'M{wx+9} {G-120}l48 58h-5l-48 -58z' + f'M{wx+57} {G-120}l-48 58h5l48 -58z' + r(wx + 33, G - 22, 58, 4) + r(wx + 87, G - 22, 4, 9)
    d += r(wx + 8, G - 160, 50, 5) + r(wx + 8, G - 146, 50, 5)
    # A field clinic: two tents.
    def tent(x, w, h):
        return (f'M{x} {G}V{G-h*.55:.0f}L{x+w/2} {G-h}L{x+w} {G-h*.55:.0f}V{G}z', f'M{x+w/2-13} {G}V{G-h*.5:.0f}h26V{G}z',
                f'M{x+w/2} {G}V{G-h*.5:.0f}h13z')
    for x, w, h in ((722, 104, 84), (818, 84, 66)):
        t, door, flap = tent(x, w, h)
        c += t; d += door; bars += flap
    # A four by four with a roof rack.
    cx = 930
    car = f'M{cx} {G-10}v-20q0 -4 4 -4h10l6 -20h44l14 20l20 4q4 1 4 5v15z' + r(cx + 20, G - 60, 44, 3)
    wheels = disc(cx + 22, G - 10, 10) + disc(cx + 80, G - 10, 10)
    cl = f'M{cx+20} {G-34}l4 -14h14v14z' + f'M{cx+43} {G-34}v-14h18l9 14z' + disc(cx + 22, G - 10, 3.8) + disc(cx + 80, G - 10, 3.8)
    # Solar panels on the left, a radio mast on the right.
    panels = ''.join(f'M{x} {G-16}l14 -34h46l-14 34z' + r(x + 26, G - 18, 4, 18) for x in (182, 236))
    lines = ''.join(f'M{x+15} {G-16}l14 -34h2l-14 34z' + f'M{x+31} {G-16}l14 -34h2l-14 34z' + f'M{x+7} {G-34}h46l-.8 2h-46z' for x in (182, 236))
    m = 1092
    mast = f'M{m-20} {G}L{m-3} {G-200}h6L{m+20} {G}h-5L{m+1} {G-176}h-2L{m-15} {G}z' + ''.join(r(m - w / 2, y, w, 3) for y, w in ((G - 30, 34), (G - 66, 28), (G - 102, 22), (G - 138, 16)))
    mast += r(m - 14, G - 196, 5, 22) + r(m + 9, G - 196, 5, 22) + r(m - 12, G - 187, 24, 3) + r(m - 1, G - 216, 2, 18)
    trees = tree(286, 70, 20) + tree(566, 78, 24) + tree(698, 60, 18) + tree(912, 74, 22) + tree(1050, 56, 17) + tree(1150, 72, 22) + tree(24, 66, 20) + tree(150, 52, 15)
    return (group('far', p('a', a)) + group('mid', p('b', b), p('a', rows))
            + group('near', p('b2', trees), p('c', c, legs, flag, panels, mast), p('d', d), p('c', bars), p('d', lines), p('c', car, wheels), p('d', cl)))


def svg(body):
    s = f'<svg class="mx-door__scene" viewBox="0 0 1200 300" preserveAspectRatio="xMidYMax slice" aria-hidden="true">{body}{p("c", r(-10, G, 1220, 30))}</svg>'
    return re.sub(r'(\d)\.0(?=\D)', r'\1', s)


def run():
    f = ROOT / 'index.html'
    s = f.read_text()
    for key, body in (('business', business()), ('development', development())):
        pat = rf'(<a class="mx-door mx-door--{key}".*?)<svg class="mx-door__(?:letter|scene)".*?</svg>'
        s, n = re.subn(pat, lambda m: m.group(1) + svg(body), s, count=1, flags=re.S)
        assert n == 1, key
    f.write_text(s)
    print('scenes drawn')


if __name__ == '__main__':
    run()
