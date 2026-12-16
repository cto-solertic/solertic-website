#!/usr/bin/env python3
"""Reads the final website copy (.docx) into source/copy_sides.json, which build_sides.py renders.

Run: python3 -I source/extract_copy.py /path/to/Solertic_Website_Copy_Final.docx
Part 4 (/business) and Part 5 (/development) become audiences, service lines, services,
packages, plans, templates, questions and price rows. The other parts are placed by hand in
the static pages (index.html, about.html, contact.html).
"""
import json, os, re, sys, zipfile
from xml.etree import ElementTree as ET
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'

def docx_lines(path):
    """The document's paragraphs as '[Style] text' lines and tables as '| a | b |' rows."""
    out = []
    z = zipfile.ZipFile(path); root = ET.fromstring(z.read('word/document.xml'))
    body = root.find(W + 'body')
    ptext = lambda p: ''.join(t.text or '' for t in p.iter(W + 't'))
    for el in body:
        if el.tag == W + 'p':
            st = el.find(f'{W}pPr/{W}pStyle'); s = st.get(W + 'val') if st is not None else ''
            t = ptext(el)
            if t.strip(): out.append(f'[{s}] {t}' if s else t)
        elif el.tag == W + 'tbl':
            for tr in el.iter(W + 'tr'):
                out.append('| ' + ' | '.join(ptext(tc) for tc in tr.iter(W + 'tc')) + ' |')
    return out

lines = docx_lines(sys.argv[1])


def tag(l):
    m = re.match(r'^\[(\w+)\] (.*)$', l)
    return (m.group(1), m.group(2).strip()) if m else ('', l.strip())

def part(name_start, name_end):
    out, on = [], False
    for l in lines:
        t, s = tag(l)
        if t == 'Heading1':
            on = s.startswith(name_start)
            if not on and out: break
            continue
        if on and s: out.append((t, s))
    return out

FIELDS = {'Tagline', 'Short description', 'Full description', 'Best for', 'Timeline', 'Price', 'Button',
          'One line', 'Description', 'Good next steps', 'For', 'Included', 'Note', 'What makes it different',
          'Headline', 'Supporting text', 'Buttons', 'Good starting points', 'Short', 'Full'}

def side(p):
    d = {'hero': {}, 'who': [], 'lines': [], 'plans': {'intro': '', 'items': []}, 'templates': {'intro': '', 'items': []},
         'faq': [], 'prices': []}
    h2 = None; cur = None; listkey = None; line = None
    for t, s in p:
        if t == 'Heading2':
            h2 = s; cur = None; listkey = None
            if s in ('Hero', 'Who we work with', 'Questions', 'Templates', 'Price list for this page') or s.startswith('Monthly plans'):
                if s.startswith('Monthly plans'): d['plans']['title'] = s
                line = None
            else:
                line = {'name': s, 'services': [], 'packages': []}; d['lines'].append(line)
            continue
        if t == 'Heading3':
            listkey = None
            if h2 == 'Who we work with': cur = {'name': s}; d['who'].append(cur)
            elif h2 == 'Questions': cur = {'q': s, 'a': ''}; d['faq'].append(cur)
            elif h2 == 'Templates': cur = {'name': s}; d['templates']['items'].append(cur)
            elif h2 and h2.startswith('Monthly plans'): cur = {'name': s}; d['plans']['items'].append(cur)
            elif line is not None:
                if s.startswith('Package: '): cur = {'name': s[9:], 'included': [], 'excluded': []}; line['packages'].append(cur)
                else: cur = {'name': s, 'get': []}; line['services'].append(cur)
            continue
        if t == 'Heading4':
            listkey = {'What you get': 'get', 'Included': 'included', 'Not included': 'excluded'}[s]; continue
        if t == 'ListBullet' and cur is not None and listkey:
            cur[listkey].append(s); continue
        if s.startswith('| '):
            cells = [c.strip() for c in s.strip('|').split('|')]
            if cells[0] != 'Service line': d['prices'].append(cells)
            continue
        m = re.match(r'^([A-Z][A-Za-z ]+?): (.*)$', s)
        key, val = (m.group(1), m.group(2)) if m and m.group(1) in FIELDS else (None, s)
        target = cur if cur is not None else (d['hero'] if h2 == 'Hero' else line if line is not None else None)
        if h2 == 'Questions' and cur is not None and key is None: cur['a'] = s; continue
        if h2 == 'Templates' and cur is None: d['templates']['intro'] = s; continue
        if h2 and h2.startswith('Monthly plans') and cur is None: d['plans']['intro'] = s; continue
        if target is None: continue
        if key is None: target.setdefault('text', []).append(s)
        else: target[key.lower().replace(' ', '_')] = val
    return d

out = {'business': side(part('Part 4', '')), 'development': side(part('Part 5', ''))}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'copy_sides.json'), 'w'), indent=1, ensure_ascii=False)
for k, v in out.items():
    print(k, 'who', len(v['who']), 'lines', [(l['name'], len(l['services']), len(l['packages'])) for l in v['lines']],
          'plans', len(v['plans']['items']), 'templates', len(v['templates']['items']), 'faq', len(v['faq']), 'prices', len(v['prices']))
