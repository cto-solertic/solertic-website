"""The number of each project picture's light copy: img/reel/<project>/NN is picture <key> of img/work/<project>/.

Pictures are numbered in file order. A picture's address must never start showing something else, because
browsers keep pictures for a week. So when a project's pictures change, new ones get the next free number,
and the number of a deleted one stays unused: write those down in FIXED.
"""
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXED = {
    # 14 was the website before December 2026.
    'kebabco-brand': {'ch03_12': 13, 'cover': 15, 'ch03_09': 16, 'ch03_10': 17, 'ch03_11': 18,
                      'ch04_02': 19, 'ch04_03': 20, 'ch04_04': 21, 'ch04_05': 22, 'ch04_06': 23,
                      'ch04_07': 24, 'ch04_08': 25, 'ch04_09': 26},
    # 05, 06 and 07 were the website before December 2026.
    'purplebird-brand': {'ch03_03': 8, 'ch03_04': 9, 'cover': 10},
}


def files(slug):
    """The project's pictures in order, without the card."""
    return [p for p in sorted(glob.glob(os.path.join(ROOT, 'img', 'work', slug, '*.jpg'))) if not re.search(r'_(card|m)\.jpg$', p)]


def keys(slug):
    return [re.sub(rf'^{slug}_', '', os.path.splitext(os.path.basename(p))[0]) for p in files(slug)]


def numbers(slug):
    """The number of each picture, as 'NN', in the order of keys()."""
    out = [f"{FIXED.get(slug, {}).get(k, i):02d}" for i, k in enumerate(keys(slug), 1)]
    assert len(set(out)) == len(out), f'{slug}: two pictures share a number, see FIXED in source/pictures.py'
    return out
