"""Light copies of every work picture for the landing reel.

img/reel/NN.jpg   1280px long side, for larger screens
img/reel/m/NN.jpg  720px long side, for phones

Projects take turns, so the reel never shows one client for long.
Run: python3 source/build_reel.py
"""
import glob, os, re, shutil, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'img', 'reel')

by_project = {}
for p in sorted(glob.glob(os.path.join(ROOT, 'img', 'work', '*', '*.jpg'))):
    name = os.path.basename(p)
    if re.search(r'_(card|m)\.jpg$', name):
        continue
    by_project.setdefault(os.path.basename(os.path.dirname(p)), []).append(p)

order, lists = [], list(by_project.values())
while any(lists):
    for l in lists:
        if l:
            order.append(l.pop(0))

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(os.path.join(OUT, 'm'))
for i, src in enumerate(order, 1):
    for size, q, dest in ((1280, 55, OUT), (720, 50, os.path.join(OUT, 'm'))):
        subprocess.run(['sips', '-Z', str(size), '-s', 'format', 'jpeg', '-s', 'formatOptions', str(q),
                        src, '--out', os.path.join(dest, f'{i:02d}.jpg')], check=True, capture_output=True)
print(len(order), 'pictures')
