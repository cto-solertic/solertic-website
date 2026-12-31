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
    'ohw-dashboard': [('09', 'data web'), ('12', 'data'), ('04', 'data'), ('08', 'data')],
    'kebabco-brand': [('27', 'brand'), ('25', 'ai web'), ('33', 'web'), ('24', 'ai web'), ('29', 'brand'), ('26', 'ai web')],
    'purplebird-brand': [('11', 'web'), ('13', 'brand'), ('14', 'web'), ('12', 'brand')],
    'zaytoun-brand': [('26', 'brand'), ('23', 'web'), ('29', 'brand'), ('24', 'web'), ('25', 'brand'), ('08', 'brand')],
    'snapsolutions-platform': [('09', 'web'), ('11', 'brand'), ('01', 'web'), ('10', 'brand')],
    'cei-brand': [('10', 'brand'), ('06', 'web'), ('09', 'brand'), ('08', 'brand web')],
    'adroit-templates': [('10', 'brand'), ('11', 'brand'), ('12', 'brand')],
    'ohw-brand': [('11', 'brand'), ('10', 'brand'), ('12', 'brand')],
    'ipas-booklet': [('09', 'brand data'), ('08', 'brand'), ('10', 'brand data')],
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
