#!/usr/bin/env python3
"""The four drawings of Why Solertic on the homepage (index.html, .mx-why__art).

Each shows the reason it stands beside: four services meeting in one lead and one project; a quote with a real
package on it (read from copy_sides.json, so it always says what the site says); three kinds of proof under a
magnifier; and a folder of things to keep, with its key. Lines, tints and one solid colour, set for each sheet in
css/mix.css, where the motion is too.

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
CROSS = 'M-4.500 -4.500L4.500 4.500M4.500 -4.500L-4.500 4.500'


def team():
    marks = {
        'Brand': p('t3', 'M0 -12L9 5L3 11H-3L-9 5z', 1) + p('l', 'M0 -12V1', 2) + p('k', disc(0, 3, 2.6), 3),
        'Website': p('t3', rr(-13, -10, 26, 20, 3), 1) + p('l', 'M-13 -4.500H13', 2) + p('kl', 'M-4 .500L-7 3L-4 5.500M4 .500L7 3L4 5.500', 3),
        'Data': p('l', 'M-12 -11V11H13', 1) + p('t3', top(-8, 1, 5, 10, 1) + top(-1, -4, 5, 15, 1), 2) + p('k', top(6, -9, 5, 20, 1), 3),
        'AI': p('t3', 'M-2 -12C-1 -4 1 -2 9 -1C1 0 -1 2 -2 10C-3 2 -5 0 -13 -1C-5 -2 -3 -4 -2 -12z', 1) + p('k', 'M9 -13C9.500 -9.500 10.500 -8.500 14 -8C10.500 -7.500 9.500 -6.500 9 -3C8.500 -6.500 7.500 -7.500 4 -8C7.500 -8.500 8.500 -9.500 9 -13z', 3),
    }
    out, flies = '', ''
    for n, (name, mark) in enumerate(marks.items()):
        y = 58 + n * 108
        d = f'M168 {y}C232 {y} 218 220 262 220'
        out += p('l', d, 3 + n)
        flies += p('fly', d, n, ' pathLength="1"')
        out += p('t1', rr(8, y - 32, 160, 64, 14), n) + at(44, y, mark) + t('b', 72, y + 7, name, n + 1)
    out += p('l', 'M362 220H404', 7) + flies + p('fly fly--out', 'M362 220H404', 0, ' pathLength="1"')
    # The lead.
    out += p('d halo', disc(312, 220, 62), 6) + p('t1', disc(312, 220, 50), 5)
    out += p('t3', PERSON(312, 248, 2.5), 6) + p('t2', disc(312, 203, 14), 6) + p('k', rr(322, 230, 9, 9, 1.4), 8)
    out += t('b', 312, 312, 'One lead', 6, 'middle')
    # The project, put together from what each part brings.
    out += p('t1', rr(404, 112, 148, 216, 12), 7) + p('l', 'M404 138H552', 8) + p('d', 'M417 125.500h.1M427 125.500h.1M437 125.500h.1', 8)
    out += g('part', p('t3', rr(418, 152, 120, 58, 6), 8) + p('l', 'M426 202L448 178L464 194L478 182L498 202', 9) + p('k', disc(518, 170, 6), 9), ' style="--n:0"')
    out += g('part', p('l', 'M418 226H498M418 240H482', 9), ' style="--n:1"')
    out += g('part', p('t2', top(418, 288, 12, 24, 2) + top(436, 276, 12, 36, 2) + top(454, 262, 12, 50, 2), 10), ' style="--n:2"')
    out += g('part', p('t2', 'M484 262h48q6 0 6 6v24q0 6 -6 6h-30l-10 10v-10h-8q-6 0 -6 -6v-24q0 -6 6 -6z', 10) + p('d', 'M488 274h40M488 285h26', 11), ' style="--n:3"')
    out += at(546, 118, p('k', disc(0, 0, 17), 12) + p('c', TICK, 13), 'pop')
    out += t('b', 478, 362, 'Your project', 8, 'middle')
    return out


def scope():
    pack = package()
    price, weeks = re.search(r'CAD [\d,]+', pack['price'])[0], pack['timeline'].rstrip('.')
    inc = [next(x for x in pack['included'] if x.startswith(w)) for w in ('Audit', 'Up to 20', 'Retest')]
    exc = [next(x for x in pack['excluded'] if x.startswith(w)) for w in ('Rebuilds', 'Legal')]
    out = g('back', p('t3', 'M96 34L474 8L502 404L124 430z', 0))
    out += p('t1', 'M60 34a12 12 0 0 1 12 -12H436L484 70V412a12 12 0 0 1 -12 12H72a12 12 0 0 1 -12 -12z', 1) + p('t2', 'M436 22V58a12 12 0 0 0 12 12H484z', 2)
    out += t('b', 88, 62, EXAMPLE, 2) + p('l', 'M88 82H456', 3)
    out += t('s', 88, 112, 'Included', 3)
    for n, words in enumerate(inc):
        y = 138 + n * 30
        out += at(99, y, p('k', disc(0, 0, 10), 4 + n) + p('c', 'M-4.500 .500L-1.500 3.500L4.500 -3.500', 5 + n), 'pop') + t('r', 120, y + 6, words, 4 + n)
    out += p('d', 'M88 220H456', 7) + t('s', 88, 246, 'Not included', 7)
    for n, words in enumerate(exc):
        x = 99 + n * 160
        out += p('t2', disc(x, 270, 10), 8 + n) + at(x, 270, p('l', 'M-3.500 -3.500L3.500 3.500M3.500 -3.500L-3.500 3.500', 8 + n)) + t('r', x + 21, 276, words, 8 + n)
    out += p('d', 'M88 300H456', 9) + t('s', 88, 328, 'Timeline', 9) + t('b', 88, 356, weeks, 9)
    count = int(re.match(r'\d+', weeks)[0])
    step = 128 / count
    for n in range(count):
        out += p('t2', rr(88 + n * step, 376, step - 6, 18, 4), 10) + p('k week', rr(88 + n * step, 376, step - 6, 18, 4), 10, f' data-n="{n}"').replace('style="', f'style="--n:{n};')
    out += g('price', p('k', rr(246, 316, 266, 84, 14), 11) + f'<text class="big" x="379" y="360" text-anchor="middle" style="--i:11">{price}</text>' + '<text class="under" x="379" y="384" text-anchor="middle" style="--i:11">Fixed price, before tax</text>')
    return out


def proof():
    rows = [
        ('Accessibility', 'Dated WCAG test report', p('t3', disc(0, 0, 24), 1) + p('k', 'M0 -24A24 24 0 0 1 0 24z', 2) + p('l', 'M-14 8L-8.500 -8L-3 8M-12 3H-5', 3)),
        ('AI assistant', 'Test log', p('t3', 'M-18 -20h36q7 0 7 7v20q0 7 -7 7h-22l-12 11v-11h-2q-7 0 -7 -7v-20q0 -7 7 -7z', 2) + p('kl', 'M-15 -8l3 3l5 -6M-15 3l3 3l5 -6', 4) + p('l', 'M0 -7H16M0 4H11', 4)),
        ('Low-bandwidth site', 'Measured page weight', p('t3', 'M-25 14A25 25 0 1 1 25 14z', 3) + p('d', 'M-17 6l3 1M-10 -9l2 3M10 -9l-2 3M17 6l-3 1', 4) + g('needle', p('kl', 'M0 10L-12 -4', 5)) + p('k', disc(0, 10, 4), 5)),
    ]
    out = ''
    for n, (name, line, mark) in enumerate(rows):
        x, y = 24 + n * 34, 22 + n * 134
        out += p('t2', rr(x + 10, y + 10, 372, 112, 16), n * 2)
        out += p('t1', rr(x, y, 372, 112, 16), n * 2) + at(x + 52, y + 56, mark)
        out += t('b', x + 100, y + 50, name, n * 2 + 1) + t('r', x + 100, y + 78, line, n * 2 + 1)
        out += f'<g transform="translate({x + 332} {y + 56})">' + p('l', disc(0, 0, 17), n * 2 + 2) + f'<g class="found" style="--n:{n}">' + p('k', disc(0, 0, 17), n * 2 + 3) + p('c', TICK, n * 2 + 4) + '</g></g>'
    glass = p('glass', disc(0, 0, 43), 8) + p('l', disc(0, 0, 43), 8) + p('d', 'M-27 -14A31 31 0 0 1 -10 -29', 9) + p('l', 'M31 31L40 40', 9) + p('k', 'M37 45L45 37L78 70a5.700 5.700 0 0 1 -8 8z', 9)
    return out + at(356, 78, glass, 'search')


def handover():
    out = p('t3', 'M44 196a14 14 0 0 1 14 -14H196q9 0 14 7l14 19H502a14 14 0 0 1 14 14V300H44z', 0)
    file = p('t1', 'M-54 -78a8 8 0 0 1 8 -8H26L54 -58V96H-54z', 2) + p('t2', 'M26 -86V-66a8 8 0 0 0 8 8H54z', 3)
    file += p('t3', rr(-38, -48, 34, 34, 4), 3) + p('l', 'M8 -34H38M8 -20H30', 4) + p('k', disc(-21, -31, 7), 4) + t('b', -38, 20, 'Files', 3)
    guide = p('t2', rr(-58, -104, 116, 210, 10), 3) + p('l', 'M-40 -104V106', 4) + p('t1', rr(-24, -84, 66, 44, 5), 4) + p('l', 'M-14 -68H32M-14 -55H18', 5)
    guide += p('k', 'M30 -104V-88', 5) + t('b', -24, -6, 'Guide', 4)
    train = p('t1', rr(-76, -72, 152, 170, 10), 4) + p('t3', rr(-62, -58, 124, 66, 6), 5) + at(0, -25, p('k', disc(0, 0, 19), 6) + p('c c--fill', 'M-5 -8.500L9 0L-5 8.500z', 7), 'pop') + t('b', -62, 37, 'Training', 5)
    out += at(126, 142, file, 'rise rise--1') + at(400, 142, train, 'rise rise--3') + at(262, 126, guide, 'rise rise--2')
    out += p('t2', 'M22 250a14 14 0 0 1 14 -14H524a14 14 0 0 1 14 14L514 412a16 16 0 0 1 -16 14H62a16 16 0 0 1 -16 -14z', 5)
    out += t('b', 72, 318, 'Your accounts', 6) + p('d', 'M72 344H270M72 366H214', 7)
    # The lock and its key.
    out += p('t1', disc(424, 332, 52), 7) + p('d', disc(424, 332, 42), 8)
    key = p('k', 'M0 -34a17 17 0 1 1 -.1 0zM0 -24a7 7 0 1 0 .1 0z', 9, ' fill-rule="evenodd"') + p('k', 'M-3.500 -2H3.500V15H12V21H3.500V25H12V31H-3.500z', 9)
    return out + at(424, 332, key, 'key')


def run():
    f = ROOT / 'index.html'
    s = f.read_text()
    for name, body in (('team', team()), ('scope', scope()), ('proof', proof()), ('handover', handover())):
        body = re.sub(r'(\.\d*?[1-9])0+(?=\D)|\.0+(?=\D)', lambda m: m.group(1) or '', body)
        art = f'<svg class="mx-why__art mx-why__art--{name}" viewBox="0 0 560 440" aria-hidden="true">{body}</svg>'
        s, n = re.subn(rf'<svg class="mx-why__art mx-why__art--{name}".*?</svg>', lambda m: art, s, count=1, flags=re.S)
        assert n == 1, name
    f.write_text(s)
    print('Why Solertic drawn')


if __name__ == '__main__':
    run()
