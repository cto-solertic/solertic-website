"""The number of each project picture's light copy: img/reel/<project>/NN is picture <key> of img/work/<project>/.

Pictures are numbered in file order. A picture's address must never start showing something else, because
browsers keep pictures for a week. So when a project's pictures change, new ones get the next free number,
and the number of a deleted one stays unused: write those down in FIXED.
"""
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXED = {
    # Every picture up to December 2026. A new one gets the next free number.
    'ohw-dashboard': {'ch02_01': 1, 'ch03_01': 2, 'ch03_02': 3, 'ch03_03': 4, 'ch04_01': 5, 'ch04_03': 6,
        'ch04_04': 7, 'cover': 8, 'cover2': 9, 'ch01_01': 10, 'ch03_04': 11, 'ch03_05': 12, 'ch03_06': 13},
    # 14 was the website before December 2026.
    'kebabco-brand': {'ch01_01': 1, 'ch02_01': 2, 'ch02_02': 3, 'ch02_03': 4, 'ch02_04': 5, 'ch03_01': 6,
        'ch03_02': 7, 'ch03_03': 8, 'ch03_04': 9, 'ch03_05': 10, 'ch03_06': 11, 'ch03_07': 12,
        'ch03_12': 13, 'cover': 15, 'ch03_09': 16, 'ch03_10': 17, 'ch03_11': 18, 'ch04_02': 19,
        'ch04_03': 20, 'ch04_04': 21, 'ch04_05': 22, 'ch04_06': 23, 'ch04_07': 24, 'ch04_08': 25,
        'ch04_09': 26, 'cover2': 27, 'ch01_02': 28, 'ch01_03': 29, 'ch02_05': 30, 'ch03_13': 31,
        'ch04_10': 32, 'ch04_11': 33},
    'zaytoun-brand': {'ch01_01': 1, 'ch01_02': 2, 'ch01_03': 3, 'ch01_04': 4, 'ch01_05': 5, 'ch01_06': 6,
        'ch01_07': 7, 'ch02_01': 8, 'ch02_02': 9, 'ch02_03': 10, 'ch02_04': 11, 'ch02_05': 12,
        'ch03_01': 13, 'ch03_02': 14, 'ch03_03': 15, 'ch03_04': 16, 'ch03_05': 17, 'ch03_06': 18,
        'ch03_07': 19, 'ch03_08': 20, 'ch03_09': 21, 'ch04_01': 22, 'ch04_02': 23, 'ch04_03': 24,
        'cover': 25, 'cover2': 26, 'ch01_08': 27, 'ch03_10': 28, 'ch03_11': 29, 'ch04_04': 30},
    'snapsolutions-platform': {'ch03_01': 1, 'ch04_01': 2, 'ch04_02': 3, 'ch04_03': 4, 'ch04_04': 5, 'ch04_05': 6,
        'ch04_06': 7, 'cover': 8, 'cover2': 9, 'ch01_01': 10, 'ch04_07': 11, 'ch02_01': 12},
    # 05, 06 and 07 were the website before December 2026.
    'purplebird-brand': {'ch01_01': 1, 'ch02_01': 2, 'ch02_02': 3, 'ch02_03': 4, 'ch03_03': 8, 'ch03_04': 9,
        'cover': 10, 'cover2': 11, 'ch01_02': 12, 'ch02_04': 13, 'ch03_05': 14, 'ch03_06': 15},
    'cei-brand': {'ch02_01': 1, 'ch03_01': 2, 'ch03_02': 3, 'ch03_03': 4, 'ch03_04': 5, 'ch04_01': 6,
        'ch04_02': 7, 'cover': 8, 'cover2': 9, 'ch01_01': 10, 'ch01_02': 11, 'ch04_03': 12},
    'adroit-templates': {'ch01_01': 1, 'ch01_02': 2, 'ch02_01': 3, 'ch02_02': 4, 'ch03_01': 5, 'ch03_02': 6,
        'ch03_03': 7, 'ch04_01': 8, 'cover': 9, 'cover2': 10, 'ch03_04': 11, 'ch04_02': 12},
    'ohw-brand': {'ch01_01': 1, 'ch02_01': 2, 'ch03_01': 3, 'ch04_01': 4, 'ch04_02': 5, 'ch04_03': 6,
        'ch04_04': 7, 'ch04_05': 8, 'cover': 9, 'cover2': 10, 'ch01_02': 11, 'ch04_06': 12},
    'ipas-booklet': {'ch01_01': 1, 'ch02_01': 2, 'ch02_02': 3, 'ch02_03': 4, 'ch02_04': 5, 'ch03_01': 6,
        'cover': 7, 'cover2': 8, 'ch02_05': 9, 'ch03_02': 10, 'ch02_06': 11},
}


def files(slug):
    """The project's pictures in order, without the card."""
    return [p for p in sorted(glob.glob(os.path.join(ROOT, 'img', 'work', slug, '*.jpg'))) if not re.search(r'_(card2?|m)\.jpg$', p)]


def keys(slug):
    return [re.sub(rf'^{slug}_', '', os.path.splitext(os.path.basename(p))[0]) for p in files(slug)]


def numbers(slug):
    """The number of each picture, as 'NN', in the order of keys()."""
    out = [f"{FIXED.get(slug, {}).get(k, i):02d}" for i, k in enumerate(keys(slug), 1)]
    assert len(set(out)) == len(out), f'{slug}: two pictures share a number, see FIXED in source/pictures.py'
    return out
