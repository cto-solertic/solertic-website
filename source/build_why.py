#!/usr/bin/env python3
"""The four drawings of Why Solertic on the homepage (index.html, .mx-why__art).

Each shows the reason it stands beside: four services meeting in one lead and one project; a quote with the time and
price of a real package (read from copy_sides.json, so it always says what the site says); a checked report under a
magnifier; and a folder of things to keep, with its key. Calm on purpose: few parts, few words, and one thing that
moves in each. The colours and the motion are in css/mix.css.

Classes: t1, t2, t3 = a tint with a line round it; l = a line; d = a fine, lighter line; k = solid; kl = a line in the
solid colour; c = a mark on the solid colour. Text: b = a label, s = a smaller one.
Run it, then source/seo.py.
"""
import html
import json
import re
from pathlib import Path

from build_doors import ROOT, PERSON, disc, rr, top

EXAMPLE = 'Accessibility Check and Fix'


def package():
    found = []

    def look(o):
        if isinstance(o, dict):
            if o.get('name') == EXAMPLE and 'included' in o:
                found.append(o)
            o = list(o.values())
        if isinstance(o, list):
            for v in o:
                look(v)
    look(json.loads((ROOT / 'source' / 'copy_sides.json').read_text()))
    return found[0]


def p(k, d, i=0, extra=''):
    length = '' if k in ('k', 'fly') else ' pathLength="1"'
    return f'<path class="{k}"{length} style="--i:{i}"{extra} d="{d}"/>'


def t(k, x, y, words, i=0, anchor=''):
    a = f' text-anchor="{anchor}"' if anchor else ''
    return f'<text class="{k}" x="{x}" y="{y}" style="--i:{i}"{a}>{html.escape(words)}</text>'


def g(cls, body, extra=''):
    return f'<g class="{cls}"{extra}>{body}</g>'


def at(x, y, body, cls=''):
    """A group moved into place, with a second one inside it for the motion."""
    return f'<g transform="translate({x} {y})">' + (g(cls, body) if cls else body) + '</g>'


TICK = 'M-6 .500L-2 4.500L6 -4.500'


def team():
    marks = {
        'Brand': p('t3', 'M0 -12L9 5L3 11H-3L-9 5z', 1) + p('l', 'M0 -12V1', 2) + p('k', disc(0, 3, 2.6), 3),
        'Website': p('t3', rr(-13, -10, 26, 20, 3), 1) + p('l', 'M-13 -4.500H13', 2) + p('kl', 'M-4 .500L-7 3L-4 5.500M4 .500L7 3L4 5.500', 3),
        'Data': p('l', 'M-12 -11V11H13', 1) + p('t3', top(-8, 1, 5, 10, 1) + top(-1, -4, 5, 15, 1), 2) + p('k', top(6, -9, 5, 20, 1), 3),
        'AI': p('t3', 'M-2 -12C-1 -4 1 -2 9 -1C1 0 -1 2 -2 10C-3 2 -5 0 -13 -1C-5 -2 -3 -4 -2 -12z', 1) + p('k', 'M9 -13C9.500 -9.500 10.500 -8.500 14 -8C10.500 -7.500 9.500 -6.500 9 -3C8.500 -6.500 7.500 -7.500 4 -8C7.500 -8.500 8.500 -9.500 9 -13z', 3),
    }
    out, flies = '', ''
    for n, mark in enumerate(marks.values()):
        x = 32 + n * 84
        d = f'M{x} 62C{x} 116 158 84 158 124'
        out += p('l', d, 3 + n) + p('t1', rr(x - 30, 2, 60, 60, 13), n) + at(x, 32, mark)
        flies += p('fly', d, n, ' pathLength="1"')
    out += p('l', 'M158 196V226', 7) + flies + p('fly fly--out', 'M158 196V226', 0, ' pathLength="1"')
    # The lead.
    out += p('t1', disc(158, 160, 36), 5) + p('t3', PERSON(158, 181, 1.8), 6) + p('t2', disc(158, 148, 10), 6) + p('k', rr(165, 168, 7, 7, 1.2), 8)
    # The project, put together from what each part brings.
    out += p('t1', rr(48, 226, 220, 112, 12), 7) + p('l', 'M48 246H268', 8) + p('d', 'M60 236h.1M69 236h.1M78 236h.1', 8)
    out += p('t3', rr(62, 258, 92, 66, 6), 8) + p('l', 'M70 314L92 288L108 304L122 290L146 314', 9) + p('k', disc(136, 274, 6), 9)
    out += p('l', 'M168 264H250M168 278H232', 9) + p('t2', top(170, 308, 12, 16, 2) + top(188, 298, 12, 26, 2) + top(206, 290, 12, 34, 2), 10)
    out += at(264, 230, p('k', disc(0, 0, 16), 12) + p('c', TICK, 13))
    return out


def scope():
    pack = package()
    price, weeks = re.search(r'CAD [\d,]+', pack['price'])[0], pack['timeline'].rstrip('.')
    out = p('t1', 'M50 22a12 12 0 0 1 12 -12H226L270 54V316a12 12 0 0 1 -12 12H62a12 12 0 0 1 -12 -12z', 0) + p('t2', 'M226 10V42a12 12 0 0 0 12 12H270z', 1)
    out += t('s', 70, 76, EXAMPLE, 2)
    for n, w in enumerate((112, 88, 124)):
        y = 106 + n * 30
        out += at(86, y, p('k', disc(0, 0, 10), 3 + n) + p('c', 'M-4.500 .500L-1.500 3.500L4.500 -3.500', 4 + n)) + p('l', f'M108 {y}h{w}', 3 + n)
    out += p('l', disc(86, 196, 10), 6) + at(86, 196, p('l', 'M-3.500 -3.500L3.500 3.500M3.500 -3.500L-3.500 3.500', 6)) + p('d', 'M108 196h70', 6)
    out += t('b', 76, 240, weeks, 7)
    return out + g('price', p('k', rr(110, 258, 200, 56, 12), 8) + f'<text class="big" x="210" y="296" text-anchor="middle" style="--i:8">{price}</text>')


def proof():
    out = p('t2', rr(66, 26, 220, 270, 14), 0) + p('t1', rr(40, 10, 220, 270, 14), 1) + p('l', 'M66 46H140', 2)
    for n, w in enumerate((92, 68, 104)):
        y = 96 + n * 56
        out += p('t3', rr(66, y - 15, 30, 30, 7), 2 + n) + at(81, y, p('kl', TICK, 3 + n)) + p('l', f'M112 {y-6}h{w}', 3 + n) + p('d', f'M112 {y+8}h{w-26}', 4 + n)
    glass = p('glass', disc(0, 0, 40), 6) + p('l', disc(0, 0, 40), 6) + p('d', 'M-25 -13A29 29 0 0 1 -9 -27', 7) + p('l', 'M29 29L37 37', 7) + p('k', 'M34 42L42 34L70 62a5.700 5.700 0 0 1 -8 8z', 7)
    return out + at(222, 100, glass, 'search')


def handover():
    out = p('t3', 'M44 196a14 14 0 0 1 14 -14H196q9 0 14 7l14 19H502a14 14 0 0 1 14 14V300H44z', 0)
    file = p('t1', 'M-54 -78a8 8 0 0 1 8 -8H26L54 -58V96H-54z', 2) + p('t2', 'M26 -86V-66a8 8 0 0 0 8 8H54z', 3)
    file += p('t3', rr(-38, -48, 34, 34, 4), 3) + p('l', 'M8 -34H38M8 -20H30', 4) + p('k', disc(-21, -31, 7), 4) + t('b', -38, 20, 'Files', 3)
    guide = p('t2', rr(-58, -104, 116, 210, 10), 3) + p('l', 'M-40 -104V106', 4) + p('t1', rr(-24, -84, 66, 44, 5), 4) + p('l', 'M-14 -68H32M-14 -55H18', 5)
    guide += p('k', 'M30 -104V-88', 5) + t('b', -24, -6, 'Guide', 4)
    train = p('t1', rr(-76, -72, 152, 170, 10), 4) + p('t3', rr(-62, -58, 124, 66, 6), 5) + at(0, -25, p('k', disc(0, 0, 19), 6) + p('c c--fill', 'M-5 -8.500L9 0L-5 8.500z', 7), 'pop') + t('b', -62, 37, 'Training', 5)
    out += at(126, 142, file) + at(400, 142, train) + at(262, 126, guide)
    out += p('t2', 'M22 250a14 14 0 0 1 14 -14H524a14 14 0 0 1 14 14L514 412a16 16 0 0 1 -16 14H62a16 16 0 0 1 -16 -14z', 5)
    out += t('b', 72, 318, 'In your accounts', 6)
    # The lock and its key.
    out += p('t1', disc(424, 332, 52), 7) + p('d', disc(424, 332, 42), 8)
    key = p('k', 'M0 -34a17 17 0 1 1 -.1 0zM0 -24a7 7 0 1 0 .1 0z', 9, ' fill-rule="evenodd"') + p('k', 'M-3.500 -2H3.500V15H12V21H3.500V25H12V31H-3.500z', 9)
    return out + at(424, 332, key, 'key')


def run():
    f = ROOT / 'index.html'
    s = f.read_text()
    for name, box, body in (('team', '0 0 320 340', team()), ('scope', '49 9 264 320', scope()), ('proof', '39 9 264 290', proof()), ('handover', '20 20 520 408', handover())):
        body = re.sub(r'(\.\d*?[1-9])0+(?=\D)|\.0+(?=\D)', lambda m: m.group(1) or '', body)
        art = f'<svg class="mx-why__art mx-why__art--{name}" viewBox="{box}" preserveAspectRatio="xMinYMax" aria-hidden="true">{body}</svg>'
        s, n = re.subn(rf'<svg class="mx-why__art mx-why__art--{name}".*?</svg>', lambda m: art, s, count=1, flags=re.S)
        assert n == 1, name
    f.write_text(s)
    print('Why Solertic drawn')


if __name__ == '__main__':
    run()
