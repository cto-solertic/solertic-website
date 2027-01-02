#!/usr/bin/env python3
"""What Our Clients Say on the homepage (index.html, between the voices markers).

    python3 -B source/build_voices.py   then source/seo.py

The words are the clients' own, as they gave them to us: never change them. The six logos fill the left half, and the right
half shows the words of the one chosen. A blue panel goes from logo to logo (css/mix.css, js/mix.js): it is a window on a
second, white copy of the logos, so a logo changes color exactly where it passes. On phones the logos are above the words.
"""
import os, re, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_work import E, ROOT

# (client, project page, words, name, role)
VOICES = [
    ('PurpleBird', 'purplebird-brand', "Solertic built our brand and website from scratch, and they're now helping us with deploying an AI assistant. They took the time to understand how we work with our clients, and it shows. I'm happy to send people to our website - thanks to Solertic team.",
     'Basit Nazari', 'Managing Partner'),
    ('Kebab & Co', 'kebabco-brand', "We've worked with Solertic from brand design stage. They've done our menus, packaging, uniforms and website, and now they're helping us with a Virtual Server, an AI assistant. It's nice not having to explain who we are every time we need something new.",
     'Naim Atarud', 'Partner, Strategy and Growth'),
    ('Organization of Human Welfare (OHW)', 'ohw-dashboard', 'Solertic helped us move our MEAL data out of scattered Excel files and into one dashboard. Our teams can check what is coming in from the field and run the analysis themselves. Solertic also gave us a full brand guideline, so our reports finally look consistent.',
     'Ghulam Sakhi Gulan', 'Senior Director'),
    ('Zaytoun International Market', 'zaytoun-brand', "I needed help with pretty much everything: the logo, store signs, packaging for our dried fruits, and an online store. Solertic handled all of it. The store feels like ours, and I'm proud of how it looks.",
     'Aamir Shirzad', 'Owner'),
    ('SnapSolutions and Adroit', 'snapsolutions-platform', 'The Solertic team helped us turn SnapSolutions from an idea into a website where clients can choose a service and book it. They also set up our Adroit templates, which makes life much easier when a proposal is due.',
     'Shakeel Ahmad Osmani', 'VP Programs and Business Development, Adroit'),
    ('CEI Impact', 'cei-brand', 'Solertic helped us with our logo, brand and website. They listened carefully to what we wanted and what we stand for. Working together, we came up with something we could confidently put in front of donors and communities.',
     'Afzal Masood', 'Director'),
]


# Each client's logo in one color (source/build_client_logos.py): its share of the tile's width, so they all look the same size.
LOGO = {'purplebird': 59, 'kebabco': 66, 'ohw': 34, 'zaytoun': 54, 'snapsolutions': 68, 'cei': 56}


def logo(i, client, slug):
    k = slug.split('-')[0]; w, h = Image.open(os.path.join(ROOT, 'img', 'clients', k + '.webp')).size
    return f"""        <button class="mx-logo" type="button" role="tab" id="voice-tab-{i}" aria-controls="voice-{i}" aria-selected="{'true' if i == 0 else 'false'}" aria-label="{E(client)}"><span style="--w: {LOGO[k]}%; --r: {w} / {h}; -webkit-mask-image: url(img/clients/{k}.webp); mask-image: url(img/clients/{k}.webp)"></span></button>
"""


def voice(i, client, slug, words, name, role):
    t = lambda s: E(s).replace('&#x27;', '’')
    at = '' if 'Adroit' in role else ', ' + E(client)
    return f"""        <div class="mx-voice{' is-on' if i == 0 else ''}" role="tabpanel" id="voice-{i}" aria-labelledby="voice-tab-{i}">
          <blockquote><p>{t(words)}</p></blockquote>
          <div class="mx-voice__who"><b>{E(name)}</b> <span>{E(role)}{at}</span> <a href="work/{slug}.html" aria-label="See the project: {E(client)}">See the project</a></div>
        </div>
"""


if __name__ == '__main__':
    p = os.path.join(ROOT, 'index.html'); s = open(p).read()
    new = f"""<!-- voices:start -->
  <section class="mx-voices ed-section" data-tone="light" data-pill="Clients" aria-labelledby="voices-title">
    <div class="ed-wrap">
      <h2 class="mx-h2" id="voices-title">What Our Clients Say<span class="mx-stop" data-dot="stop"></span></h2>
    </div>
    <div class="mx-voices__stage">
      <div class="mx-voices__logos" role="tablist" aria-label="Clients">
{''.join(logo(i, *v[:2]) for i, v in enumerate(VOICES))}      </div>
      <div class="mx-voices__words">
{''.join(voice(i, *v) for i, v in enumerate(VOICES))}      </div>
    </div>
  </section>
  <!-- voices:end -->"""
    if '<!-- voices:start -->' in s: s, n = re.subn(r'<!-- voices:start -->.*?<!-- voices:end -->', lambda _: new, s, flags=re.S)
    else: s, n = re.subn(r'<!-- works:end -->', lambda m: m.group() + '\n\n  ' + new, s)
    assert n == 1
    open(p, 'w').write(s); print(len(VOICES), 'clients')
