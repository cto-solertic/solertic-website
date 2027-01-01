#!/usr/bin/env python3
"""What Our Clients Say on the homepage (index.html, between the voices markers).

    python3 -B source/build_voices.py   then source/seo.py

The words are the clients' own, as they gave them to us: never change them. Two rows of three, all in view. A blue
panel goes from one to the next (css/mix.css, js/mix.js): it is a window on a second, white copy of the list, so the
words change color exactly where it passes. On phones they are a strip to swipe.
"""
import os, re, sys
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


def voice(client, slug, words, name, role):
    t = lambda s: E(s).replace('&#x27;', '’')
    return f"""        <li class="mx-voice"><figure>
          <h3><a href="work/{slug}.html">{E(client)}</a></h3>
          <blockquote><p>{t(words)}</p></blockquote>
          <figcaption><b>{E(name)}</b> <span>{E(role)}</span></figcaption>
        </figure></li>
"""


if __name__ == '__main__':
    p = os.path.join(ROOT, 'index.html'); s = open(p).read()
    icons = re.search(r'<button class="mx-works__pause".*?>(<svg.*?)</button>', s, re.S).group(1)
    new = f"""<!-- voices:start -->
  <section class="mx-voices ed-section" data-tone="light" data-pill="Clients" aria-labelledby="voices-title">
    <div class="ed-wrap">
      <h2 class="mx-h2" id="voices-title">What Our Clients Say<span class="mx-stop" data-dot="stop"></span></h2>
      <button class="mx-works__pause mx-voices__pause" type="button" aria-pressed="false" aria-label="Pause the moving panel">{icons}</button>
    </div>
    <div class="mx-voices__stage">
      <ul class="mx-voices__list" role="list">
{''.join(voice(*v) for v in VOICES)}      </ul>
    </div>
  </section>
  <!-- voices:end -->"""
    if '<!-- voices:start -->' in s: s, n = re.subn(r'<!-- voices:start -->.*?<!-- voices:end -->', lambda _: new, s, flags=re.S)
    else: s, n = re.subn(r'<!-- works:end -->', lambda m: m.group() + '\n\n  ' + new, s)
    assert n == 1
    open(p, 'w').write(s); print(len(VOICES), 'clients')
