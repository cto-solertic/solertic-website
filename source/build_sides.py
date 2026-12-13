#!/usr/bin/env python3
"""Builds the two audience pages, business/index.html and development/index.html.

The text is from the draft Website Copy 2 (December 12, 2026). Services, packages
and prices are left out until the content is final. Run:

    python3 source/build_sides.py
"""
import os, html
from build_work import ROOT, head, header, footer

E = lambda s: html.escape(s, quote=True)

SIDES = {
  'business': {
    'title': 'Business and public sector',
    'menu': 'Business',
    'meta_title': 'Design, web, data and AI for business and the public sector: Solertic',
    'desc': 'Design, web, data and AI services for small and mid-sized organizations, municipalities and public agencies in Ontario and Ohio.',
    'lead': 'Design, web, data and AI services for small and mid-sized organizations, municipalities and public agencies in Ontario and Ohio.',
    'note': 'Prices in CAD and USD, before tax',
    'other': ('development', 'Working in international development?', 'See our development services'),
    'who': [
      ('Small and mid-sized businesses', 'You run the business. We handle the website, the brand, the reports and the AI setup.',
       'Owners rarely have spare hours for a website rebuild or a new reporting system. Our work has a fixed scope, so you know the cost and the date before you start, and we do the setup for you.'),
      ('Non-profits and associations', 'Clear communication and reliable reporting on a non-profit budget.',
       'Boards and funders want clear reports and a credible website. We offer small fixed scopes, templates your staff can reuse and training at handover, so the work keeps its value after we leave.'),
      ('Municipalities and public agencies', 'Small, quotable scopes for websites, accessibility, public dashboards and documents.',
       'We provide written fixed-price quotes sized for low-value purchasing rules. Ask your purchasing office which rule applies to your purchase.'),
    ],
    'lines': [
      ('Brand and Design', 'Your brand is used most by people who are not designers. We build identities and templates for them: a logo and guide that are easy to follow, documents that look consistent, and design support when you need it.'),
      ('Websites and Managed Care', 'A website is only useful if someone keeps it current. We build sites and stores your staff can edit, and look after them every month.'),
      ('Data Systems and Dashboards', 'Most organizations already have the data. It sits in separate tools and reaches decision makers late. We connect and clean it, build one dashboard people use and automate the report that eats staff time.'),
      ('AI Integration and Automation', 'We keep AI practical. Start with one workflow, one website assistant or one trained team, with written rules for safe use, so you know what the tool does and where a person stays in charge.'),
    ],
  },
  'development': {
    'title': 'International development',
    'menu': 'NGOs and development',
    'meta_title': 'Design, web and data for NGOs and development: Solertic',
    'desc': 'Design, web, data and AI services for UN agencies, international and local NGOs, foundations and donor-funded projects.',
    'lead': 'Design, web, data and AI services for UN agencies, international and local NGOs, foundations and donor-funded projects.',
    'note': 'Prices in USD, before tax',
    'other': ('business', 'Working with a business or public body?', 'See our business services'),
    'who': [
      ('UN agencies and country offices', 'Design, web and data support by quotation or day rate.',
       'We respond to requests for quotations. Scopes are small and fixed, with files, admin rights and training handed over at the end.'),
      ('International NGOs', 'Reports, dashboards and websites delivered to your donor\'s rules and your deadline.',
       'Smaller teams still owe donors the same reports. We take on the design, data and web tasks that do not need a full-time hire, and we document everything so country offices can carry on.'),
      ('Local and national NGOs', 'A clear website, clean reports and data you control, at a price a small organization can plan for.',
       'We build on tools you already use, in accounts you own, and train your team. Prices are fixed, so they can go straight into a budget line.'),
      ('Foundations and donor-funded projects', 'Start-up visibility, a project website and a results dashboard, ready early in the project.',
       'New projects need a visibility kit, a website and a way to show results. We deliver each as a fixed scope and hand over the files, so the project team is not dependent on us.'),
    ],
    'lines': [
      ('Brand and Design', 'Donors set visibility rules and readers have little time. We produce branding that follows the donor\'s published guidance, reports and factsheets that people finish reading, and layouts in every language you publish in, including right-to-left scripts.'),
      ('Websites and Managed Care', 'Partners and donors check your website before they fund or join you, and many of your users are on slow, costly connections. We build light, multilingual sites and resource portals, train your team and keep them online for the life of the project.'),
      ('Data Systems and Dashboards', 'Terms of reference ask for the same things: a dashboard, training, a guide and a clean handover. We build MEAL dashboards and data collection systems in accounts you own, so the system stays when the consultant leaves.'),
      ('AI Integration and Automation', 'Staff already use AI. Few organizations have rules for it. We start with a policy and training, then automate routine reporting and build assistants that answer from your own documents and show their sources.'),
    ],
  },
}

def page(key):
    d = SIDES[key]
    base = '../'
    other_key, other_q, other_link = d['other']
    who = ''.join(f'''
        <article class="sd-who__item" data-draw>
          <h3>{E(name)}</h3>
          <p class="sd-who__head">{E(headline)}</p>
          <p>{E(text)}</p>
        </article>''' for name, headline, text in d['who'])
    lines = ''.join(f'''
        <div class="sd-line" data-draw>
          <h3><i class="sq" data-dot aria-hidden="true"></i>{E(name)}</h3>
          <p>{E(text)}</p>
        </div>''' for name, text in d['lines'])
    out = head(base, d['meta_title'], d['desc'], 'img/work/cei-brand/cei-brand_card.jpg') + header(base, d['menu']) + f'''

<main id="main">
  <section class="pg-hero sd-hero" data-tone="light" aria-labelledby="page-title">
    <div class="ed-wrap">
      <h1 class="pg-title sd-title" id="page-title">{E(d['title'])}<span class="mx-stop" data-dot data-dot-at="0.42"></span></h1>
      <div class="cs-hero__foot">
        <p class="cs-lead">{E(d['lead'])}</p>
        <p class="cs-labels">{E(d['note'])}</p>
      </div>
      <p class="sd-other">{E(other_q)} <a href="{base}{other_key}/" data-side-pick="{other_key}">{E(other_link)} <span aria-hidden="true">→</span></a></p>
    </div>
  </section>

  <section class="ed-section pg-tight" data-tone="light" aria-labelledby="who-title">
    <div class="ed-wrap">
      <h2 class="pg-h2 pg-h2--spaced" id="who-title">Who we work with<span class="mx-stop" data-dot></span></h2>
      <div class="sd-who sd-who--{len(d['who'])}">{who}
      </div>
    </div>
  </section>

  <section class="ed-section" data-tone="light" aria-labelledby="lines-title">
    <div class="ed-wrap">
      <h2 class="pg-h2 pg-h2--spaced" id="lines-title">What we do<span class="mx-stop" data-dot></span></h2>
      <div class="sd-lines">{lines}
      </div>
      <p class="sd-soon">Services, packages and prices for this page are being finalized. Tell us what you need and we reply with a fixed scope and price.</p>
    </div>
  </section>

  <section class="pg-band" data-dot="section" data-tone="orange" aria-labelledby="band-title">
    <div class="ed-wrap">
      <h2 id="band-title">Tell us what you need<span class="mx-stop"></span></h2>
      <p>Send us your deadline and what you have. We reply with a fixed scope, a price and a start date.</p>
      <a class="pg-btn" href="{base}contact.html?for={key}#brief">Request a quote <span aria-hidden="true">→</span></a>
    </div>
  </section>
</main>

{footer(base)}
</body>
</html>
'''
    # Mark the page's side on <html>, so the site remembers it (js/site.js).
    return out.replace('<html lang="en" class="no-js pg">', f'<html lang="en" class="no-js pg" data-side="{key}">', 1)

for key in SIDES:
    os.makedirs(os.path.join(ROOT, key), exist_ok=True)
    open(os.path.join(ROOT, key, 'index.html'), 'w').write(page(key))
print('built business/ and development/')
