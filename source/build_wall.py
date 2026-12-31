#!/usr/bin/env python3
"""Writes img/reel/wall.json: the pictures on the homepage's open wall (js/wall.js), in order, with the
services each one shows, and what the wall says about each project when a picture is opened.

    python3 -B source/build_wall.py

To change the wall, edit WALL: project: [(picture, 'services it shows')], best picture first.
Pictures are img/reel/<project>/NN.webp (made by source/build_reel.py). Words come from source/projects.json.
"""
import json, os
from PIL import Image
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

WALL = {
    'ohw-dashboard': [('04', 'data ai web'), ('07', 'data ai'), ('08', 'data'), ('05', 'data')],
    'kebabco-brand': [('21', 'web'), ('15', 'brand'), ('13', 'brand'), ('03', 'brand'), ('01', 'brand')],
    'zaytoun-brand': [('23', 'web'), ('25', 'brand'), ('08', 'brand'), ('24', 'web'), ('12', 'brand'), ('19', 'brand')],
    'snapsolutions-platform': [('08', 'web ai'), ('01', 'web ai'), ('03', 'brand'), ('06', 'brand')],
    'purplebird-brand': [('06', 'web'), ('05', 'web'), ('07', 'web'), ('02', 'brand')],
    'cei-brand': [('06', 'web'), ('08', 'brand web'), ('01', 'brand'), ('07', 'brand')],
    'adroit-templates': [('07', 'brand'), ('04', 'brand')],
    'ohw-brand': [('01', 'brand'), ('03', 'brand')],
    'ipas-booklet': [('02', 'brand data'), ('01', 'brand'), ('06', 'brand data')],
}
projects = {p['slug']: p for p in json.load(open('source/projects.json'))}
tiles = []
for k in range(max(map(len, WALL.values()))):  # one picture of each project in turn, so neighbours differ
    for slug, pics in WALL.items():
        if k < len(pics):
            n, shows = pics[k]
            w, h = Image.open(f'img/reel/{slug}/{n}.webp').size
            tiles.append({'slug': slug, 'pic': n, 'shows': shows.split(), 'ratio': round(h / w, 4)})
info = {s: {'title': projects[s]['title'], 'what': projects[s]['descriptor'], 'idea': projects[s]['idea_line']} for s in WALL}
json.dump({'tiles': tiles, 'projects': info}, open('img/reel/wall.json', 'w'), ensure_ascii=False, indent=1)
print(len(tiles), 'pictures from', len(WALL), 'projects')
