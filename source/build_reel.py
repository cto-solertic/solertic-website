"""Light copies of every work picture for the landing reel, one slide per project.

img/reel/<project>/m/NN.jpg  480px long side
img/reel/<project>/NN.jpg    960px long side
img/reel/<project>/l/NN.jpg  1600px long side
The page picks, for each picture, the smallest copy that is still sharp at the size it is drawn
on that screen (js/mix.js, picUrl), so a phone loads small files and a large or high-density
screen gets the big ones.
img/reel/reel.json           the slides in reel order (website screens first), each picture's width
                             and height, plus the picture sets for the What we do cards

Run: python3 source/build_reel.py  (on a Mac: it uses sips)
After changing the pictures of one or more projects, on any computer: python3 -B source/build_reel.py --project kebabco-brand [cei-brand ...]
"""
import glob, json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'source'))
from build_work import ORDER  # the site's project order
import pictures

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
  'web': [('purplebird-brand', 'ch03_05'), ('kebabco-brand', 'ch04_06'), ('zaytoun-brand', 'ch04_02'),
          ('cei-brand', 'ch04_01'), ('purplebird-brand', 'cover2'), ('snapsolutions-platform', 'cover2')],
}
# The cards beside "What we do": three large pictures each, chosen for the shape of their place.
#   wide   computers: the first is wide, across the top; the two under it are tall, so their subject is tall or stands alone
#   phone  the first is about square, on the left; the two beside it are small, so each shows one clear thing
# The last value is the part of the picture to keep in view. No screen that is nearly empty (ohw-dashboard ch03_01).
CARDS = {
  'svc-brand': {'wide': [('zaytoun-brand', 'cover2', '50% 55%'), ('kebabco-brand', 'ch01_03', '66% 50%'), ('cei-brand', 'ch01_01', '40% 50%')],
                'phone': [('kebabco-brand', 'ch01_03', '74% 50%'), ('cei-brand', 'ch01_01', '50% 50%'), ('zaytoun-brand', 'ch03_11', '50% 50%')]},
  'web': {'wide': [('purplebird-brand', 'ch03_05', '50% 50%'), ('kebabco-brand', 'ch04_11', '50% 50%'), ('zaytoun-brand', 'ch04_03', '58% 50%')],
          'phone': [('purplebird-brand', 'cover2', '50% 50%'), ('snapsolutions-platform', 'cover2', '50% 50%'), ('kebabco-brand', 'ch04_05', '50% 50%')]},
  'svc-data': {'wide': [('ohw-dashboard', 'cover2', '50% 50%'), ('ohw-dashboard', 'ch03_05', '55% 50%'), ('ipas-booklet', 'ch02_05', '50% 50%')],
               'phone': [('ohw-dashboard', 'cover2', '50% 50%'), ('ohw-dashboard', 'ch03_05', '55% 50%'), ('ipas-booklet', 'ch02_05', '50% 50%')]},
  'svc-ai': {'wide': [('kebabco-brand', 'ch04_07', '50% 12%'), ('kebabco-brand', 'ch04_08', '44% 50%'), ('kebabco-brand', 'ch04_09', '62% 50%')],
             'phone': [('kebabco-brand', 'ch04_08', '46% 50%'), ('kebabco-brand', 'ch04_09', '50% 50%'), ('kebabco-brand', 'ch04_07', '56% 50%')]},
}


def cards():
    """Only the choices above, written into reel.json: python3 -B source/build_reel.py --cards (works on any computer)."""
    p = os.path.join(OUT, 'reel.json'); slides = json.load(open(p)); by = {x['slug']: x for x in slides}
    def one(slug, key, pos):
        n = pictures.keys(slug).index(key)
        return {'file': f'{slug}/{pictures.numbers(slug)[n]}', 'size': by[slug]['pics'][n], 'pos': pos}
    slides = [x for x in slides if not x.get('card')]
    for name, plan in CARDS.items():
        made = {k: [one(*x) for x in v] for k, v in plan.items()}
        if name in by and not by[name].get('card'): by[name]['plan'] = made
        else: slides.append({'slug': name, 'card': True, 'plan': made})
    json.dump(slides, open(p, 'w'), separators=(',', ':')); print('cards beside What We Do written')


def project(slug, slides):
    """One project's copies and its place in reel.json; the other projects stay as they are. Makes only the copies
    that are missing, removes those of deleted pictures, and makes the .webp files beside the full-size pictures."""
    from PIL import Image
    nn = pictures.numbers(slug); pics = []
    for src, n in zip(pictures.files(slug), nn):
        im = Image.open(src).convert('RGB')
        for px, dest in ((im.width, src[:-4] + '.webp'), (1000, src[:-4] + '-1000.webp')):
            if not os.path.exists(dest): im.resize((px, round(im.height * px / im.width)), Image.LANCZOS).save(dest, quality=82, method=6)
        for px, q, sub in ((1600, 76, 'l'), (960, 74, ''), (480, 70, 'm')):
            small = im.copy(); small.thumbnail((px, px), Image.LANCZOS)
            for ext, how in (('jpg', {'quality': q, 'progressive': True}), ('webp', {'quality': q + 2, 'method': 6})):
                dest = os.path.join(OUT, slug, sub, f'{n}.{ext}')
                if not os.path.exists(dest): small.save(dest, **how)
        pics.append(list(Image.open(os.path.join(OUT, slug, 'l', f'{n}.jpg')).size))
    for f in glob.glob(os.path.join(OUT, slug, '**', '*.*'), recursive=True):
        if os.path.splitext(os.path.basename(f))[0] not in nn: os.remove(f)
    next(x for x in slides if x['slug'] == slug).update(nn=nn, pics=pics); print(slug, len(nn), 'pictures')


def projects(slugs):
    p = os.path.join(OUT, 'reel.json'); slides = json.load(open(p))
    for slug in slugs: project(slug, slides)
    by = {x['slug']: x for x in slides}
    for name, picks in SETS.items():
        at = [(s, pictures.keys(s).index(k)) for s, k in picks]
        by[name].update(files=[f'{s}/{pictures.numbers(s)[i]}' for s, i in at], pics=[by[s]['pics'][i] for s, i in at])
    json.dump(slides, open(p, 'w'), separators=(',', ':'))
    cards()


if '--cards' in sys.argv:
    cards(); sys.exit()
if '--project' in sys.argv:
    projects(sys.argv[sys.argv.index('--project') + 1:]); sys.exit()

shutil.rmtree(OUT, ignore_errors=True)
slides, nn = [], {}
for slug in ORDER:
    srcs = pictures.files(slug)
    os.makedirs(os.path.join(OUT, slug, 'm')); os.makedirs(os.path.join(OUT, slug, 'l'))
    pics = []
    for i, src in zip(pictures.numbers(slug), srcs):
        for px, q, dest in ((1600, 76, os.path.join(OUT, slug, 'l')), (960, 74, os.path.join(OUT, slug)), (480, 70, os.path.join(OUT, slug, 'm'))):
            subprocess.run(['sips', '-Z', str(px), '-s', 'format', 'jpeg', '-s', 'formatOptions', str(q),
                            src, '--out', os.path.join(dest, f'{i}.jpg')], check=True, capture_output=True)
        w, h = size(os.path.join(OUT, slug, 'l', f'{i}.jpg'))
        pics.append([w, h])
        nn[(slug, re.sub(rf'^{slug}_', '', os.path.splitext(os.path.basename(src))[0]))] = (i, [w, h])
    slides.append({'slug': slug, 'nn': pictures.numbers(slug), 'pics': pics})
slides.sort(key=lambda x: REEL_ORDER.index(x['slug']))
# A set lists the copies it uses ("<project>/<NN>"); "card": true keeps it out of the reel.
for name, picks in SETS.items():
    entry = {'slug': name, 'files': [f'{s}/{nn[(s, k)][0]}' for s, k in picks], 'pics': [nn[(s, k)][1] for s, k in picks]}
    if name != 'web': entry['card'] = True
    slides.insert(0, entry) if name == 'web' else slides.append(entry)

with open(os.path.join(OUT, 'reel.json'), 'w') as f:
    json.dump(slides, f, separators=(',', ':'))
print(sum(not s.get('card') for s in slides), 'slides,', len(CARDS), 'cards')
cards()
