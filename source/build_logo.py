"""Bring a revised logo SVG (as the designer exports it) into the site's logo coordinates.

The site measures its wordmark in font units (1,000 per em): the homepage draws its big i from it
and opens a window exactly over the i dot, so js/home.js knows the dot's place in those
units. The single letters (#letter-s and so on) in img/brand.svg are carried over as they are: if a
letter's shape changes, redraw its symbol too. A designer export comes in its own small artboard
units, so this script finds the scale and offset by lining up letters that did not move between
versions (o, e, t, c) and rewrites every path in absolute font-unit coordinates.

Run: python3 source/build_logo.py <revised wordmark.svg> <revised monogram.svg>
It prints the geometry (frame, dot) and writes img/brand.svg, img/wordmark.svg,
img/wordmark-white.svg, img/logomark.svg, img/s-black.svg, img/s-white.svg and
source/wordmark-letters.json (for the homepage's letter-by-letter header).
"""
import json, math, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NUM = r'[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?'


def parse(d):
    """Path data to a list of absolute segments: (cmd, [points...]) with cmd in M L C Q A Z."""
    toks = re.findall(r'[MmLlHhVvCcSsQqTtAaZz]|' + NUM, d)
    out, i, cmd = [], 0, None
    x = y = sx = sy = 0.0
    last_c = last_q = None
    def nums(n):
        nonlocal i
        v = [float(t) for t in toks[i:i + n]]
        i += n
        return v
    while i < len(toks):
        if re.match(r'[A-Za-z]', toks[i]):
            cmd = toks[i]; i += 1
            if cmd in 'Zz':
                out.append(('Z', [])); x, y = sx, sy; last_c = last_q = None
                continue
        rel = cmd.islower(); C = cmd.upper()
        ox, oy = (x, y) if rel else (0.0, 0.0)
        if C == 'M':
            px, py = nums(2); x, y = px + ox, py + oy; sx, sy = x, y
            out.append(('M', [(x, y)])); cmd = 'l' if rel else 'L'; last_c = last_q = None
        elif C == 'L':
            px, py = nums(2); x, y = px + ox, py + oy; out.append(('L', [(x, y)])); last_c = last_q = None
        elif C == 'H':
            (px,) = nums(1); x = px + (x if rel else 0); out.append(('L', [(x, y)])); last_c = last_q = None
        elif C == 'V':
            (py,) = nums(1); y = py + (y if rel else 0); out.append(('L', [(x, y)])); last_c = last_q = None
        elif C == 'C':
            a = nums(6); p1 = (a[0] + ox, a[1] + oy); p2 = (a[2] + ox, a[3] + oy); x, y = a[4] + ox, a[5] + oy
            out.append(('C', [p1, p2, (x, y)])); last_c = p2; last_q = None
        elif C == 'S':
            a = nums(4); p1 = (2 * x - last_c[0], 2 * y - last_c[1]) if last_c else (x, y)
            p2 = (a[0] + ox, a[1] + oy); x, y = a[2] + ox, a[3] + oy
            out.append(('C', [p1, p2, (x, y)])); last_c = p2; last_q = None
        elif C == 'Q':
            a = nums(4); p1 = (a[0] + ox, a[1] + oy); x, y = a[2] + ox, a[3] + oy
            out.append(('Q', [p1, (x, y)])); last_q = p1; last_c = None
        elif C == 'T':
            a = nums(2); p1 = (2 * x - last_q[0], 2 * y - last_q[1]) if last_q else (x, y)
            x, y = a[0] + ox, a[1] + oy; out.append(('Q', [p1, (x, y)])); last_q = p1; last_c = None
        elif C == 'A':
            a = nums(7); x, y = a[5] + ox, a[6] + oy
            out.append(('A', [a[0], a[1], a[2], int(a[3]), int(a[4]), (x, y)])); last_c = last_q = None
    return out


def bbox(segs, n=24):
    """Bounding box by sampling the curves (accurate enough to a fraction of a unit)."""
    xs, ys = [], []
    cur = (0, 0)
    for c, p in segs:
        if c in 'ML':
            cur = p[0]; xs.append(cur[0]); ys.append(cur[1])
        elif c == 'C':
            p0 = cur
            for k in range(n + 1):
                t = k / n; u = 1 - t
                xs.append(u**3*p0[0] + 3*u*u*t*p[0][0] + 3*u*t*t*p[1][0] + t**3*p[2][0])
                ys.append(u**3*p0[1] + 3*u*u*t*p[0][1] + 3*u*t*t*p[1][1] + t**3*p[2][1])
            cur = p[2]
        elif c == 'Q':
            p0 = cur
            for k in range(n + 1):
                t = k / n; u = 1 - t
                xs.append(u*u*p0[0] + 2*u*t*p[0][0] + t*t*p[1][0]); ys.append(u*u*p0[1] + 2*u*t*p[0][1] + t*t*p[1][1])
            cur = p[1]
        elif c == 'A':
            cur = p[5]; xs.append(cur[0]); ys.append(cur[1])
    return min(xs), min(ys), max(xs), max(ys)


def write(segs, k, dx, dy, nd=1):
    f = lambda v: (f'{v:.{nd}f}').rstrip('0').rstrip('.')
    P = lambda p: f'{f(p[0] * k + dx)} {f(p[1] * k + dy)}'
    out = []
    for c, p in segs:
        if c == 'Z': out.append('Z')
        elif c in 'ML': out.append(c + P(p[0]))
        elif c == 'C': out.append('C' + ' '.join(P(q) for q in p))
        elif c == 'Q': out.append('Q' + ' '.join(P(q) for q in p))
        elif c == 'A': out.append(f'A{f(p[0]*k)} {f(p[1]*k)} {f(p[2])} {p[3]} {p[4]} ' + P(p[5]))
    return ''.join(out)


def shapes(svg):
    s = open(svg, encoding='utf-8').read()
    fills = {m.group(1): m.group(2) for m in re.finditer(r'\.(cls-\d+)\s*{[^}]*?fill:\s*([^;]+);', s)}
    res = []
    for m in re.finditer(r'<(path|rect)\b([^>]*)/?>', s):
        tag, attrs = m.groups()
        cls = re.search(r'class="([^"]+)"', attrs)
        fill = fills.get(cls.group(1)) if cls else None
        if tag == 'rect':
            g = {a: float(v) for a, v in re.findall(r'\b(x|y|width|height|rx)="([^"]+)"', attrs)}
            res.append(('rect', g, fill))
        else:
            res.append(('path', parse(re.search(r'\sd="([^"]+)"', attrs).group(1)), fill))
    return res


# Letters of the previous wordmark (img/brand.svg before this revision), in font units:
# the o and e kept their shapes and positions, per the designer's revision notes (the t and c
# were reshaped, so they are only checked, not used for the fit).
OLD = {'S': (30, 22, 492, 718), 'o': (527, 204, 1024, 715), 'l': (1058, -1, 1298, 700), 'e': (1334, 204, 1787, 715),
       'r': (1825, 204, 2227, 700), 't': (2226, 79, 2570, 715), 'i': (2595, 205, 2829, 700), 'c': (2865, 204, 3309, 715),
       'dot': (2644, 5.5, 2785, 146.5)}
FIT = 'oe'

if __name__ == '__main__':
    word_svg, mono_svg = sys.argv[1], sys.argv[2]
    parts = shapes(word_svg)
    letters = [(bbox(p), p, fill) for kind, p, fill in parts if kind == 'path']
    letters.sort(key=lambda t: t[0][0])
    dot = [t for t in letters if t[2] and t[2].lower() in ('#ff3f00', '#0a5ce6')][0]
    ink = [t for t in letters if t is not dot]
    names = ['S', 'o', 'l', 'e', 'r', 't', 'i', 'c']
    assert len(ink) == 8, len(ink)
    named = dict(zip(names, ink))
    # Scale from the widths and heights of the o and e; offset so their centres line up.
    ks = [(OLD[n][2] - OLD[n][0]) / (named[n][0][2] - named[n][0][0]) for n in FIT] + \
         [(OLD[n][3] - OLD[n][1]) / (named[n][0][3] - named[n][0][1]) for n in FIT]
    k = sum(ks) / len(ks)
    dx = sum((OLD[n][0] + OLD[n][2]) / 2 - (named[n][0][0] + named[n][0][2]) / 2 * k for n in FIT) / len(FIT)
    dy = sum((OLD[n][1] + OLD[n][3]) / 2 - (named[n][0][1] + named[n][0][3]) / 2 * k for n in FIT) / len(FIT)
    print('scale', round(k, 4), 'spread', [round(v, 4) for v in ks], 'dx', round(dx, 2), 'dy', round(dy, 2))
    for n in names + ['dot']:
        b = (dot if n == 'dot' else named[n])[0]
        print(f'  {n:>3}: new', [round(v * k + (dx if i % 2 == 0 else dy), 1) for i, v in enumerate(b)], ' old', OLD[n])

    T = lambda b: (b[0] * k + dx, b[1] * k + dy, b[2] * k + dx, b[3] * k + dy)
    allb = [T(t[0]) for t in letters]
    x0 = math.floor(min(b[0] for b in allb)); y0 = math.floor(min(b[1] for b in allb))
    x1 = math.ceil(max(b[2] for b in allb)); y1 = math.ceil(max(b[3] for b in allb))
    W, H = x1 - x0, y1 - y0
    db = T(dot[0])
    size = round(((db[2] - db[0]) + (db[3] - db[1])) / 2, 1)
    geo = {'viewBox': [x0, y0, W, H], 'dot': {'x': round(db[0], 1), 'y': round(db[1], 1), 'size': size}}
    print('frame', geo['viewBox'], 'dot', geo['dot'], 'dot box', [round(v, 1) for v in db])

    ink_d = {n: write(t[1], k, dx, dy) for n, t in named.items()}
    dot_d = write(dot[1], k, dx, dy)
    allink = ''.join(ink_d[n] for n in names)

    # The monogram: square tile with the S; same tile proportions as the designer's file.
    mono = shapes(mono_svg)
    tile = [g for kind, g, f in mono if kind == 'rect'][0]
    s_path = [p for kind, p, f in mono if kind == 'path'][0]
    mk = 1000 / tile['width']  # tile 1000 units wide
    m_rx = round(tile.get('rx', 0) * mk, 1)
    # The designer's S carries a thin outline of its own colour (so it holds at favicon size).
    sw = re.search(r'stroke-width:\s*([\d.]+)', open(mono_svg).read())
    m_sw = round(float(sw.group(1)) * mk, 1) if sw else 0
    S_STROKE = lambda c: f' stroke="{c}" stroke-width="{m_sw}" stroke-linejoin="round"' if m_sw else ''
    s_d = write(s_path, mk, 0, 0)
    sb = bbox(s_path); sb = [v * mk for v in sb]
    s_vb = f'{sb[0]:.1f} {sb[1]:.1f} {sb[2]-sb[0]:.1f} {sb[3]-sb[1]:.1f}'

    vb = f'{x0} {y0} {W} {H}'
    img = os.path.join(ROOT, 'img')
    singles = re.findall(r'<symbol id="letter-.*?</symbol>\n', open(os.path.join(img, 'brand.svg')).read(), re.S)
    open(os.path.join(img, 'brand.svg'), 'w').write(
        '<svg xmlns="http://www.w3.org/2000/svg">\n'
        f'<symbol id="wordmark" viewBox="{vb}"><path fill="currentColor" d="{allink}"/>'
        f'<path style="fill:var(--logo-dot,#0a5ce6)" d="{dot_d}"/></symbol>\n'
        f'<symbol id="logomark" viewBox="0 0 1000 1000"><rect width="1000" height="1000" rx="{m_rx}" style="fill:var(--logo-tile,#0b1f45)"/>'
        f'<path style="fill:var(--logo-s,#ffffff);stroke:var(--logo-s,#ffffff)" stroke-width="{m_sw}" stroke-linejoin="round" d="{s_d}"/></symbol>\n' + ''.join(singles) + '</svg>\n')
    for name, ink_c, dot_c in (('wordmark.svg', '#0b1f45', '#0a5ce6'), ('wordmark-white.svg', '#ffffff', '#5cb8ff')):
        open(os.path.join(img, name), 'w').write(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-label="Solertic">'
            f'<path fill="{ink_c}" d="{allink}"/><path fill="{dot_c}" d="{dot_d}"/></svg>\n')
    open(os.path.join(img, 'logomark.svg'), 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" role="img" aria-label="Solertic">'
        f'<rect width="1000" height="1000" rx="{m_rx}" fill="#0b1f45"/><path fill="#ffffff"{S_STROKE('#ffffff')} d="{s_d}"/></svg>\n')
    for name, c in (('s-black.svg', '#0b1f45'), ('s-white.svg', '#ffffff')):
        open(os.path.join(img, name), 'w').write(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{s_vb}" role="img" aria-label="Solertic"><path fill="{c}"{S_STROKE(c)} d="{s_d}"/></svg>\n')
    json.dump({'viewBox': [x0, y0, W, H], 'dot': geo['dot'], 'letters': [ink_d[n] for n in names], 'dotPath': dot_d},
              open(os.path.join(ROOT, 'source', 'wordmark-letters.json'), 'w'))
    print('wrote img/brand.svg, wordmark.svg, wordmark-white.svg, logomark.svg, s-black.svg, s-white.svg')
