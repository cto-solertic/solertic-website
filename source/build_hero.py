"""The landing slides: a few pictures per project, the most valuable first (it gets the big tile).

Writes img/reel/hero.json, read by js/mix.js. Uses the reel copies from build_reel.py.
Run after build_reel.py:  python3 -B source/build_hero.py
"""
import glob, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# In slide order (flagship work first). For each project: 5 to 7 picture keys, most important first.
# The first gets the big tile, the second a medium one, the rest small ones (css/mix.css). Sites,
# screens, the dashboard and brand systems lead; smaller pieces only ever get the small tiles.
PICKS = [
    ('ohw-dashboard', ['ch03_01', 'ch03_03', 'cover', 'ch04_01', 'ch02_01', 'ch03_02', 'ch04_04']),
    ('kebabco-brand', ['ch04_01', 'cover', 'ch03_08', 'ch02_02', 'ch02_01', 'ch01_01', 'ch03_01']),
    ('zaytoun-brand', ['ch04_02', 'cover', 'ch02_01', 'ch04_03', 'ch02_02', 'ch02_05', 'ch03_07']),
    ('snapsolutions-platform', ['cover', 'ch03_01', 'ch04_02', 'ch04_04', 'ch04_05', 'ch04_06']),
    ('purplebird-brand', ['ch03_02', 'ch03_01', 'cover', 'ch02_01', 'ch02_02', 'ch01_01']),
    ('cei-brand', ['ch04_01', 'cover', 'ch02_01', 'ch04_02', 'ch03_02', 'ch03_01']),
    ('adroit-templates', ['ch02_01', 'ch01_01', 'ch02_02', 'cover', 'ch03_01', 'ch04_01']),
    ('ohw-brand', ['cover', 'ch01_01', 'ch02_01', 'ch03_01', 'ch04_04', 'ch04_05']),
    ('ipas-booklet', ['cover', 'ch02_01', 'ch03_01', 'ch01_01', 'ch02_02', 'ch02_04']),
]


def run():
    reel = {s['slug']: s for s in json.load(open(os.path.join(ROOT, 'img', 'reel', 'reel.json'))) if 'files' not in s and not s.get('card')}
    out = []
    for slug, keys in PICKS:
        srcs = [p for p in sorted(glob.glob(os.path.join(ROOT, 'img', 'work', slug, '*.jpg'))) if not re.search(r'_(card|m)\.jpg$', p)]
        order = [re.sub(rf'^{slug}_', '', os.path.splitext(os.path.basename(p))[0]) for p in srcs]
        nn, pics = [], []
        for k in keys:
            i = order.index(k)
            nn.append(f'{i + 1:02d}')
            pics.append(reel[slug]['pics'][i])
        out.append({'slug': slug, 'nn': nn, 'pics': pics})
    with open(os.path.join(ROOT, 'img', 'reel', 'hero.json'), 'w') as f:
        json.dump(out, f, separators=(',', ':'))
    print(len(out), 'slides,', sum(len(s['nn']) for s in out), 'pictures')


if __name__ == '__main__':
    run()
