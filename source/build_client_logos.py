#!/usr/bin/env python3
"""One-color client logos for What Our Clients Say (img/clients/*.webp), made from the clients' own logo files.

    python3 -B source/build_client_logos.py <folder with the files named below>

Only the transparency is kept: css/mix.css fills the shape with the color of the words. The shapes are never redrawn:
purplebird.svg, snapsolutions.png (the SVG on white), cei.png and zaytoun.png come from the clients' websites, drawn large;
kebabco.png is the logo on white; ohw.png is the seal on the green card from the brand files.
"""
import os, sys
import numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'img', 'clients')


def on_white(im):  # any ink on white is solid, white is clear
    return np.clip((235 - np.asarray(im.convert('RGB')).min(2).astype(float)) / 110, 0, 1)


def seal(im):  # three tones, as in the seal: words solid, disc pale, lines clear
    a = np.asarray(im.convert('RGB')).astype(float); h, w = a.shape[:2]; cx, cy, rx, ry = .5003 * w, .5035 * h, .1755 * w, .2825 * h
    words = np.clip((125 - a.max(2)) / 45, 0, 1); lines = np.clip((a[..., 2] - 130) / 70, 0, 1)
    y, x = np.mgrid[:h, :w]; r = np.hypot((x - cx) / rx, (y - cy) / ry); inside = np.clip((1 - r) * rx, 0, 1)
    al = np.maximum(words, .3 * (1 - lines)) * inside
    b = tuple(int(v) for v in (cx - rx, cy - ry, cx + rx, cy + ry))
    return np.asarray(Image.fromarray((al * 255).astype('uint8')).crop(b).resize((1200, 1200), Image.LANCZOS)) / 255


def save(name, al, height):
    ys, xs = np.where(al > .1); al = al[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    m = Image.fromarray((al * 255).astype('uint8')); m = m.resize((round(m.width * height / m.height), height), Image.LANCZOS)
    im = Image.new('RGBA', m.size, (11, 31, 69, 0)); im.putalpha(m); im.save(os.path.join(OUT, name + '.webp'), lossless=True, method=6)
    print(name, m.size, os.path.getsize(os.path.join(OUT, name + '.webp')))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); src = lambda f: Image.open(os.path.join(sys.argv[1], f))
    alpha = lambda f: np.asarray(src(f).convert('RGBA'))[..., 3] / 255
    save('purplebird', alpha('purplebird.png'), 160)
    k = src('kebabco.png'); save('kebabco', on_white(k.crop((0, 0, k.width, int(k.height * .68)))), 160)  # without the line under it, as on their card
    save('ohw', seal(src('ohw.png')), 260)
    save('zaytoun', alpha('zaytoun.png'), 200)
    save('snapsolutions', on_white(src('snapsolutions.png')), 180)
    save('cei', alpha('cei.png'), 260)
