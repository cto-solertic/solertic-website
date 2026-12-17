"""Title Case for every heading and title on the site.

Rewrites the words inside <h1>–<h4>, the floating section labels (data-pill) and elements marked
data-title, on every page. Words keep any capitals they already have (AI, WCAG, OHW, PurpleBird);
small words (a, an, and, of, to, in, for…) stay lowercase unless they open or close the title or
follow a colon. Tags inside a heading (the dot's square, <br>, <sup>) are left alone.

Runs from seo.py after every build, or alone:  python3 -B source/titlecase.py [--dry]
"""
import re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SMALL = {'a', 'an', 'the', 'and', 'but', 'or', 'nor', 'for', 'so', 'yet', 'as', 'at', 'by', 'in', 'of', 'on',
         'to', 'up', 'via', 'per', 'vs', 'from', 'into', 'with', 'off', 'over'}
# Kept as written wherever they appear.
KEEP = {'iPhone', 'eCommerce', 'e.g.', 'i.e.'}
WORD = re.compile(r"[A-Za-z][A-Za-z’'.\-]*")


def cap(w):
    return w[0].upper() + w[1:]


def title_case(parts):
    """parts: list of (is_tag, text). Returns the parts with the text pieces in Title Case."""
    # Words across all text pieces, in order, with what comes before each (to spot a colon).
    words, flat = [], ''
    for i, (tag, t) in enumerate(parts):
        if tag:
            continue
        for m in WORD.finditer(t):
            words.append((i, m, flat + t[:m.start()]))
        flat += t
    edits = {}
    for k, (i, m, before) in enumerate(words):
        w = m.group(0)
        if w in KEEP or w.isupper() or any(c.isupper() for c in w[1:]):
            continue
        edge = k == 0 or k == len(words) - 1 or re.search(r'[:—–]\s*$', before)
        if w.lower() in SMALL and not edge:
            new = w.lower()
        else:
            new = '-'.join(cap(x) if x else x for x in w.split('-'))
        if new != w:
            edits.setdefault(i, []).append((m.start(), m.end(), new))
    out = [list(p) for p in parts]
    for i, es in edits.items():
        t = out[i][1]
        for x, y, new in sorted(es, reverse=True):
            t = t[:x] + new + t[y:]
        out[i][1] = t
    return [tuple(p) for p in out]


def fix_inner(inner):
    # An encoded apostrophe becomes a typographic one, so "what's" stays one word; other entities
    # (&amp;) are kept whole and treated like tags.
    inner = re.sub(r"&#x27;|&#39;|&apos;", '’', inner)
    parts = [(bool(re.fullmatch(r'<[^>]*>|&[#\w]+;', p)), p) for p in re.split(r'(<[^>]*>|&[#\w]+;)', inner) if p]
    # Text inside <sup> (counts) and visually hidden helpers stay as they are.
    return ''.join(t for _, t in title_case(parts))


def pages():
    out = subprocess.check_output(['git', 'ls-files', '*.html'], cwd=ROOT, text=True).split()
    extra = [p.relative_to(ROOT).as_posix() for p in ROOT.glob('*.html')] + [p.relative_to(ROOT).as_posix() for p in ROOT.glob('*/*.html')]
    return sorted({p for p in out + extra if not p.startswith(('source/', 'preview/')) and p != 'index-gradient.html'})


def run(dry=False):
    changes = []
    for page in pages():
        f = ROOT / page
        s = f.read_text()
        orig = s
        # Statements (the big sentence headings, class ed-statement) stay sentences.
        s = re.sub(r'(<(h[1-4])\b[^>]*>)(.*?)(</\2>)', lambda m: m.group(0) if 'ed-statement' in m.group(1) else m.group(1) + fix_inner_logged(m.group(3), page, changes) + m.group(4), s, flags=re.S)
        s = re.sub(r'(<[^>]+\bdata-title\b[^>]*>)(.*?)(</[a-z0-9]+>)', lambda m: m.group(1) + fix_inner_logged(m.group(2), page, changes) + m.group(3), s, flags=re.S)
        s = re.sub(r'(data-pill=")([^"]*)(")', lambda m: m.group(1) + fix_inner_logged(m.group(2), page, changes) + m.group(3), s)
        if s != orig and not dry:
            f.write_text(s)
    return changes


def fix_inner_logged(inner, page, changes):
    new = fix_inner(inner)
    if new != inner:
        changes.append((page, re.sub(r'<[^>]+>', '', inner).strip(), re.sub(r'<[^>]+>', '', new).strip()))
    return new


if __name__ == '__main__':
    dry = '--dry' in sys.argv
    ch = run(dry)
    seen = set()
    for page, a, b in ch:
        if (a, b) in seen: continue
        seen.add((a, b)); print(f'{a!r:60} -> {b!r}')
    print(len(ch), 'titles', 'would change' if dry else 'changed')
