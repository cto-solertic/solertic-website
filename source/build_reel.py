"""Light copies of every work picture for the landing reel, one slide per project.

img/reel/<project>/m/NN.jpg  480px long side
img/reel/<project>/NN.jpg    960px long side
img/reel/<project>/l/NN.jpg  1600px long side
The page picks, for each picture, the smallest copy that is still sharp at the size it is drawn
on that screen (js/mix.js, picUrl), so a phone loads small files and a large or high-density
screen gets the big ones.
img/reel/reel.json           the projects in site order, each picture's width and height,
                             so the page can lay a project out as a grid without cropping

Run: python3 source/build_reel.py
"""
import glob, json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'source'))
from build_work import ORDER  # the site's project order

OUT = os.path.join(ROOT, 'img', 'reel')


def size(path):
    out = subprocess.run(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', path], check=True,
                         capture_output=True, text=True).stdout
    return int(re.search(r'pixelWidth: (\d+)', out).group(1)), int(re.search(r'pixelHeight: (\d+)', out).group(1))


shutil.rmtree(OUT, ignore_errors=True)
slides = []
for slug in ORDER:
    srcs = [p for p in sorted(glob.glob(os.path.join(ROOT, 'img', 'work', slug, '*.jpg')))
            if not re.search(r'_(card|m)\.jpg$', p)]
    os.makedirs(os.path.join(OUT, slug, 'm')); os.makedirs(os.path.join(OUT, slug, 'l'))
    pics = []
    for i, src in enumerate(srcs, 1):
        for px, q, dest in ((1600, 76, os.path.join(OUT, slug, 'l')), (960, 74, os.path.join(OUT, slug)), (480, 70, os.path.join(OUT, slug, 'm'))):
            subprocess.run(['sips', '-Z', str(px), '-s', 'format', 'jpeg', '-s', 'formatOptions', str(q),
                            src, '--out', os.path.join(dest, f'{i:02d}.jpg')], check=True, capture_output=True)
        w, h = size(os.path.join(OUT, slug, 'l', f'{i:02d}.jpg'))
        pics.append([w, h])
    slides.append({'slug': slug, 'pics': pics})

with open(os.path.join(OUT, 'reel.json'), 'w') as f:
    json.dump(slides, f, separators=(',', ':'))
print(len(slides), 'slides,', sum(len(s['pics']) for s in slides), 'pictures')
