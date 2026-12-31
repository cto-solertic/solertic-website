# The picture studio

Makes the close-ups, stacks, device pictures and films on the project pages. Everything on a surface is real
client work: artwork from `img/work`, or screenshots of the live websites.

It works in `/tmp/studio` (scripts), `/tmp/art` (textures) and `/tmp/web` (filmed pages), so copy these scripts there first.
The textures are not in the repo; they are in the project's shared files, under `image-update`.
Needs `pip install bpy opencv-python scikit-image scipy pillow`, `ffmpeg` and Playwright.

- `studio.py`: the camera, lights and objects (booklet, open spread, sheet, pouch, box, cards, phone, laptop, raised logo).
- `shots.py`: one function per picture (set `REPO` to the website folder). `DRAFT=1 python3 shots.py k_boxes` for a quick look, without `DRAFT` for the final one.
- `scroll.js`: films a live page as it scrolls. `dash.js`: draws the OHW analysis screen sharply, with the same words and numbers, and its bars filling in.
- `logos_exact.py`: two client marks redrawn cleanly from their artwork.
- `film.py`: sets a filmed page into a laptop's screen. `motion.py`: films with a moving camera or moving parts. `join.py`: turns their frames into a loop.
- `export.py <repo>`: writes the pictures and films into `img/work`. Then number new ones in `source/pictures.py` and run the builds (see the main README).

Do not run the sharpening model on faces: it redraws them.
