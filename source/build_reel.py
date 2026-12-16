"""Light copies of every work picture for the landing reel, one slide per project.

img/reel/<project>/m/NN.jpg  480px long side
img/reel/<project>/NN.jpg    960px long side
img/reel/<project>/l/NN.jpg  1600px long side
The page picks, for each picture, the smallest copy that is still sharp at the size it is drawn
on that screen (js/mix.js, picUrl), so a phone loads small files and a large or high-density
screen gets the big ones.
img/reel/reel.json           the slides in reel order (website screens first), each picture's width
                             and height, plus the picture sets for the What we do cards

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


# The reel leads with the digital work: a slide of every website and store screen first, then the
# dashboard and the platform, then the rest. Branding still comes through, after.
REEL_ORDER = ['ohw-dashboard', 'snapsolutions-platform', 'purplebird-brand', 'cei-brand', 'kebabco-brand',
              'zaytoun-brand', 'adroit-templates', 'ohw-brand', 'ipas-booklet']
assert sorted(REEL_ORDER) == sorted(ORDER)

# Sets drawn from several projects (by picture key), the first pictures shown big:
#   web      the reel's first slide, and the Websites card beside "What we do"
#   svc-*    the other cards beside "What we do", one per service line
SETS = {
  'web': [('zaytoun-brand', 'ch04_02'), ('purplebird-brand', 'cover'), ('cei-brand', 'ch04_01'), ('kebabco-brand', 'ch04_01'),
          ('purplebird-brand', 'ch03_01'), ('zaytoun-brand', 'ch04_03'), ('cei-brand', 'ch04_02'), ('purplebird-brand', 'ch03_02'),
          ('snapsolutions-platform', 'cover')],
  'svc-brand': [('kebabco-brand', 'cover'), ('ohw-brand', 'cover'), ('zaytoun-brand', 'cover'), ('kebabco-brand', 'ch01_01'),
                ('cei-brand', 'ch02_01'), ('purplebird-brand', 'ch01_01'), ('adroit-templates', 'cover'), ('zaytoun-brand', 'ch01_01'),
                ('kebabco-brand', 'ch02_01'), ('ipas-booklet', 'cover'), ('ohw-brand', 'ch02_01'), ('zaytoun-brand', 'ch03_01'),
                ('cei-brand', 'ch03_02'), ('kebabco-brand', 'ch03_07'), ('adroit-templates', 'ch02_01'), ('purplebird-brand', 'ch02_01')],
  'svc-data': [('ohw-dashboard', 'cover'), ('ohw-dashboard', 'ch03_03'), ('ohw-dashboard', 'ch04_01'), ('ohw-dashboard', 'ch02_01'),
               ('ohw-dashboard', 'ch03_01'), ('ohw-dashboard', 'ch03_02'), ('ohw-dashboard', 'ch04_03'), ('ohw-dashboard', 'ch04_04')],
  'svc-ai': [('snapsolutions-platform', 'cover'), ('snapsolutions-platform', 'ch03_01'), ('ohw-dashboard', 'ch03_03'),
             ('ohw-dashboard', 'ch03_01'), ('ohw-dashboard', 'ch04_03')],
}

shutil.rmtree(OUT, ignore_errors=True)
slides, nn = [], {}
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
        nn[(slug, re.sub(rf'^{slug}_', '', os.path.splitext(os.path.basename(src))[0]))] = (f'{i:02d}', [w, h])
    slides.append({'slug': slug, 'pics': pics})
slides.sort(key=lambda x: REEL_ORDER.index(x['slug']))
# A set lists the copies it uses ("<project>/<NN>"); "card": true keeps it out of the reel.
for name, picks in SETS.items():
    entry = {'slug': name, 'files': [f'{s}/{nn[(s, k)][0]}' for s, k in picks], 'pics': [nn[(s, k)][1] for s, k in picks]}
    if name != 'web': entry['card'] = True
    slides.insert(0, entry) if name == 'web' else slides.append(entry)

with open(os.path.join(OUT, 'reel.json'), 'w') as f:
    json.dump(slides, f, separators=(',', ':'))
print(sum(not s.get('card') for s in slides), 'slides,', sum(1 for s in slides if s.get('card')), 'card sets')
