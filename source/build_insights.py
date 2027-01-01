"""insights.html and insights/*.html: articles, templates and free resources.

    python3 -B source/build_insights.py   then source/seo.py

To add a piece, add it at the top of PIECES (newest first), to a group in GROUPS, a drawing in ART, and its picture
for its own page (1600 x 1000) in img/insights/ (named after the slug, or 'pic'). go is what its link says.
kind is article, video, template or resource. A video has 'video' (an embed address) and needs its host in _headers.
Downloads are made by source/build_downloads.py.
"""
import os, re, sys
from datetime import date
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_work import E, ROOT, footer, head, header
from build_why import draw

LABEL = {'article': 'Guide', 'video': 'Video', 'template': 'Template', 'resource': 'Checklist'}

PIECES = [
    dict(slug='website-accessibility-check', go='Read the guide', art='check', pic='website-accessibility-check-aa', kind='article', day='2026-12-30', note='2 min read', title='Check Your Website’s Accessibility in 20 Minutes',
         sum='Six quick tests you can do yourself, with no tools to buy.', alt='The letters Aa in navy on pale blue and in white on blue',
         more=('Accessibility Check and Fix', 'business', 'Accessibility Check and Fix'), body="""
<p>You do not need to be a developer to find the most common accessibility problems. Open your homepage and one important page, such as a form, and try these six tests.</p>
<h2>1. Put the Mouse Away</h2>
<p>Press Tab to move through the page and Enter to open things. You should always see where you are, reach every link, button and field, and never get stuck. If the outline that marks your place is missing, people who use a keyboard are lost.</p>
<h2>2. Make Everything Bigger</h2>
<p>Hold Ctrl (or Cmd on a Mac) and press + until the browser shows 200%. Text should grow, and nothing should be cut off, covered or pushed out of reach.</p>
<h2>3. Check the Contrast</h2>
<p>Normal text needs a contrast of at least 4.5 to 1 with its background, and large text at least 3 to 1. Chrome shows the number when you inspect a piece of text. Look first at gray text, text on photos and button labels.</p>
<h2>4. Read the Pictures</h2>
<p>Every picture that carries information needs a short description, called alt text. Describe what matters: “Volunteers hand out food at the market”, not “image1”. A picture that is only decoration should have an empty description, so screen readers skip it.</p>
<h2>5. Fill in a Form Wrong</h2>
<p>Every field needs a label that stays visible while you type. Send the form with a mistake in it: the message should say in words which field to fix and how, and not only turn the field red.</p>
<h2>6. Play a Video With No Sound</h2>
<p>Videos with speech need captions, and automatic captions need a person to correct them. Sound should not start by itself.</p>
<h2>What to Do With What You Find</h2>
<p>Write down the page, the problem and who it affects. Fix the problems that stop someone from finishing a task first: forms, menus and payments. These six tests find common problems, not all of them. A full check goes through the <a href="https://www.w3.org/WAI/standards-guidelines/wcag/">Web Content Accessibility Guidelines (WCAG)</a> one by one, with a screen reader as well.</p>"""),
    dict(slug='website-brief-template', go='Word template', art='brief', kind='template', day='2026-12-30', note='Word, 2 pages', title='Website Brief Template', files=[('website-brief-template.docx', 'Download for Word')],
         sum='The questions to answer before you ask anyone for a price.', alt='The first page of the website brief template',
         more=('Starter Website + Care', 'business', 'Starter Website + Care'), body="""
<p>Website projects often run late because of questions nobody answered at the start. This template asks them in six short parts: your organization, why now, your visitors, the pages and content, what the site must do, and the budget.</p>
<h2>How to Use It</h2>
<ul><li>Fill it in with the person who will approve the website, in one sitting.</li><li>Leave a line blank if you do not know. A blank is useful: it shows what to talk about first.</li><li>Send the same brief to everyone you ask, so the prices can be compared.</li></ul>
<h2>The Three Answers That Matter Most</h2>
<p><strong>What visitors come to do.</strong> “Book a table” or “find the application form” leads to a better site than “learn about us”.</p>
<p><strong>Who will update it.</strong> The answer decides how the site is built and how much training you need.</p>
<p><strong>A budget range.</strong> With a range, a team can tell you what fits. Without one, you get a guess.</p>"""),
    dict(slug='ai-policy-template', go='Word template', art='policy', kind='template', day='2026-12-30', note='Word, 1 page', title='AI Policy Template for Teams', files=[('ai-policy-template.docx', 'Download for Word')],
         sum='One page that tells your team what is fine and what is not.', alt='The first page of the AI policy template',
         more=('AI Team Kickstart', 'business', 'AI Team Kickstart'), body="""
<p>If your team already uses AI tools without written rules, everyone is deciding alone what is safe to paste into them. A one-page policy fixes that. This one has the parts most teams need, with the choices left in brackets.</p>
<h2>How to Use It</h2>
<ul><li>Ask your team which tools they use today, and for what. Start from the real list.</li><li>Fill in the table: each tool, what it is for and what may go into it.</li><li>Name one person to ask, and one person to tell when something goes wrong.</li><li>Have the people responsible for privacy and legal matters review it before you adopt it.</li></ul>
<h2>Keep It Alive</h2>
<p>Tools and their terms change often. Put the review date in your calendar, and go over the page whenever you add a tool. This template is a starting point, not legal advice.</p>"""),
    dict(slug='indicator-tracker', go='Excel template', art='tracker', at='4% 0', kind='template', day='2026-12-30', note='Excel', title='Indicator Tracker', files=[('indicator-tracker.xlsx', 'Download for Excel')],
         sum='Baselines, targets and quarterly results on one sheet that adds itself up.', alt='The indicator tracker spreadsheet with three example indicators',
         more=('Dashboard in 15 Days', 'development', 'Dashboard in 15 Days'), body="""
<p>A plain spreadsheet for project teams that report on indicators. You enter the baseline, the target and what was added each quarter. It works out the result so far, the progress to target and whether you are on track.</p>
<h2>How to Use It</h2>
<ul><li>Replace the three example rows with your own indicators.</li><li>In each quarter, enter only what was added in that quarter, not the running total.</li><li>Write the source of every number in the last column. You will need it at reporting time.</li></ul>
<h2>What “On Track” Means Here</h2>
<p>The sheet expects a quarter of the target for each quarter filled in. If your work comes in seasons, read the status with that in mind, or change the formula. It is made for indicators that add up. For percentages and averages, enter the result by hand.</p>"""),
    dict(slug='report-design-checklist', go='Get the checklist', art='report', kind='resource', day='2026-12-30', note='PDF and Word, 1 page', title='Before Your Report Goes to Design', files=[('report-design-checklist.pdf', 'Download the PDF'), ('report-design-checklist.docx', 'Download for Word')],
         sum='A one-page checklist that saves a round of changes.', alt='The report design checklist',
         more=('Report Design Sprint', 'development', 'Report Design Sprint'), body="""
<p>Design goes fastest when the text is final. This checklist covers what to settle before you send a report to a designer: text, charts, photos, logos and format.</p>
<h2>Why It Matters</h2>
<p>A changed sentence on page 4 can move every page after it. A chart sent as a picture has to be drawn again from numbers somebody must find. A logo copied from a website prints badly. Each of these is quick to fix before design starts and slow to fix after it.</p>
<h2>How to Use It</h2>
<ul><li>Go through it with the person who approves the report.</li><li>If something cannot be settled in time, tell the designer which part will change.</li><li>Collect everyone’s comments in one list, and send them together.</li></ul>"""),
    dict(slug='compare-website-quotes', go='Read the guide', art='quotes', kind='article', day='2026-12-30', note='2 min read', title='How to Compare Two Website Quotes', pic='compare-website-quotes-tablet',
         sum='Why two prices for the same website can be far apart, and what to ask.', alt='A website open on a tablet',
         more=('Starter Website + Care', 'business', 'Starter Website + Care'), body="""
<p>Two teams read the same brief, and one price is twice the other. Usually neither is wrong. They are pricing different things. These questions show you what is in each one.</p>
<h2>What Is Included?</h2>
<p>Look for the parts that are easy to leave out: writing or editing the text, photos, moving content from the old site, accessibility, basic search settings, testing on phones, and training. Make a table with one row for each, and mark who does it: them, you or nobody.</p>
<h2>What Happens When Something Changes?</h2>
<p>Ask how many rounds of changes are included, and what an extra page or feature costs. A clear answer now is worth more than a low price.</p>
<h2>What Will It Cost After Launch?</h2>
<p>Add up the first three years: hosting, the domain name, paid plugins or subscriptions, updates and support. A cheaper site with higher yearly costs may not be cheaper.</p>
<h2>Who Owns It?</h2>
<p>You should own the domain name, the content and the design, and have your own administrator account. Ask what you would receive if you moved to another team.</p>
<h2>Who Will Do the Work?</h2>
<p>Ask to meet the people who will design and build it, and to see a live site they made. Then use that site on your own phone for five minutes.</p>
<h2>Make the Quotes Comparable</h2>
<p>The simplest way is to send everyone the same brief. Our <a href="website-brief-template.html">Website Brief Template</a> has the questions to answer.</p>"""),
]
long_date = lambda d: (lambda x: f'{x:%B} {x.day}, {x.year}')(date.fromisoformat(d))


def picture(base, p, eager=False):
    f = f'{base}img/insights/{p.get("pic", p["slug"])}'
    return f'<img src="{f}.webp" srcset="{f}-800.webp 800w, {f}.webp 1600w" sizes="(max-width: 700px) 100vw, (max-width: 1100px) 50vw, 34vw" alt="{E(p["alt"])}" width="1600" height="1000"{f' style="object-position: {p["at"]}"' if p.get("at") else ""} loading="{"eager" if eager else "lazy"}" decoding="async">'


# The drawings, in the style of Why Solertic (source/build_why.py): 240 x 150, in the order the lines are drawn, 'fill:' is a solid mark.
ART = {
    # A page of questions, and the pencil that fills it in.
    'brief': ['M1 2 H94 L116 24 V148 H1 Z', 'M94 2 V24 H116', 'M16 22 H66', 'M16 42 H101 V64 H16 Z', 'M24 53 H62', 'M16 76 H101 V98 H16 Z', 'M24 87 H78', 'M16 110 H101 V132 H16 Z', 'fill:M24 117 H32 V125 H24 Z',
              'M146 112 L214 44 L234 64 L166 132 L140 138 Z', 'M200 58 L220 78', 'M146 112 L166 132'],
    # Two quotes side by side: what one leaves out, and their prices.
    'quotes': ['M1 2 H108 V148 H1 Z', 'M132 2 H239 V148 H132 Z', 'M16 22 H58', 'M147 22 H189', 'M16 48 L22 54 L33 41', 'M46 48 H92', 'M16 70 L22 76 L33 63', 'M46 70 H84', 'M16 92 L22 98 L33 85', 'M46 92 H90',
               'M147 48 L153 54 L164 41', 'M177 48 H223', 'M148 64 L161 77', 'M161 64 L148 77', 'M177 70 H215', 'M148 86 L161 99', 'M161 86 L148 99', 'M177 92 H221',
               'M16 112 H93 V134 H16 Z', 'fill:M24 119 H32 V127 H24 Z', 'M147 112 H224 V134 H147 Z', 'fill:M155 119 H163 V127 H155 Z'],
    # A page with its letters, and the sign that it passes.
    'check': ['M1 2 H176 V136 H1 Z', 'M1 24 H176', 'fill:M10 9 H18 V17 H10 Z', 'M28 13 H70', 'M30 112 L56 46 L82 112', 'M39 89 H73', 'M100 91 A20 20 0 1 0 140 91 A20 20 0 1 0 100 91', 'M140 70 V112',
              'M178 116 A30 30 0 1 0 238 116 A30 30 0 1 0 178 116', 'M194 117 L204 127 L223 105'],
    # A sheet of numbers, and the target.
    'tracker': ['M1 2 H150 V148 H1 Z', 'M1 31 H150', 'M1 60 H150', 'M1 89 H150', 'M1 118 H150', 'M56 2 V148', 'M103 2 V148', 'M12 17 H44', 'M12 46 H40', 'M12 75 H46', 'M12 104 H36', 'M12 133 H42', 'fill:M64 41 H94 V51 H64 Z', 'fill:M64 70 H82 V80 H64 Z', 'fill:M64 99 H90 V109 H64 Z',
                'M172 76 A33 33 0 1 0 238 76 A33 33 0 1 0 172 76', 'M187 76 A18 18 0 1 0 223 76 A18 18 0 1 0 187 76', 'fill:M200 71 H210 V81 H200 Z'],
    # The ticked list, and what goes with the text: a photo and a chart.
    'report': ['M1 2 H116 V148 H1 Z', 'M16 22 H66', 'M16 48 L22 54 L33 41', 'M46 48 H100', 'M16 74 L22 80 L33 67', 'M46 74 H90', 'M16 100 L22 106 L33 93', 'M46 100 H97', 'M16 126 L22 132 L33 119', 'M46 126 H84',
               'M140 2 H239 V66 H140 Z', 'M140 58 L170 30 L190 48 L206 36 L239 60', 'M206 18 A6 6 0 1 0 218 18 A6 6 0 1 0 206 18', 'M140 84 H239 V148 H140 Z', 'M154 136 V118 H170 V136', 'M180 136 V108 H196 V136', 'fill:M206 97 H222 V136 H206 Z', 'M150 136 H229'],
    # What is fine and what is not, and the shield.
    'policy': ['M1 2 H94 L116 24 V148 H1 Z', 'M94 2 V24 H116', 'M16 16 H74 V42 H40 L28 54 V42 H16 Z', 'fill:M26 25 H34 V33 H26 Z', 'M42 29 H64', 'M16 78 L22 84 L33 71', 'M46 78 H100', 'M16 102 L22 108 L33 95', 'M46 102 H90', 'M18 120 L31 133', 'M31 120 L18 133', 'M46 126 H97',
               'M144 38 L191 20 L238 38 V78 Q238 116 191 138 Q144 116 144 78 Z', 'M170 78 L185 93 L213 62'],
}


def card(base, p, level=3):
    return f"""        <li class="in-card"><a href="{base}insights/{p['slug']}.html">
          <h{level}>{E(p['title'])}</h{level}>
          <p class="in-card__sum">{E(p['sum'])}</p>
          <p class="in-card__go">{E(p['go'])} <span aria-hidden="true">→</span></p>
          <svg class="mx-why__art in-card__art" viewBox="0 0 240 150" aria-hidden="true">{draw(ART[p['art']])}</svg>
        </a></li>"""


def page(base, title, desc, image, body, current=''):
    top = head(base, title, desc, image, '').replace('css/work.css', 'css/insights.css').replace('class="no-js pg"', 'class="no-js pg pg-insights"')
    return top + header(base, current) + f'\n\n<main id="main">\n{body}\n</main>\n\n{footer(base)}\n</body>\n</html>\n'


# The index: everything on one screen. A line that says what this is, then a row for each thing a reader may be busy with.
# Each row names itself and holds three pieces; a fourth starts a new line, and the page grows.
GROUPS = [('websites', 'Planning a Website', ('website-brief-template', 'compare-website-quotes', 'website-accessibility-check')),
          ('reports-data-ai', 'Reports, Data and AI', ('report-design-checklist', 'indicator-tracker', 'ai-policy-template'))]


def index():
    by = {p['slug']: p for p in PIECES}
    left = set(by) - {s for _, _, ss in GROUPS for s in ss}
    assert not left, f'not in any group: {left}'
    rows = ''.join(f"""
      <section class="in-group" id="{gid}" data-page aria-labelledby="{gid}-title">
        <h2 id="{gid}-title">{name}</h2>
        <ul class="in-row" role="list">
{chr(10).join(card('', by[s]) for s in slugs)}
        </ul>
      </section>""" for gid, name, slugs in GROUPS)
    top = page('', 'Insights: Guides, Templates and Checklists | Solertic', 'Short guides, free templates and checklists on websites, reports, data and AI, from the Solertic team.', 'img/feature.jpg', f"""  <section class="in-all" data-tone="light" aria-labelledby="page-title">
    <div class="in-all__head">
      <h1 id="page-title">Insights<span class="mx-stop" data-dot data-dot-at="page"></span></h1>
      <p>Short guides to read and free templates to download. No sign-up.</p>
    </div>
    <div class="in-all__rows">{rows}
    </div>
  </section>""")
    return top.replace('pg-insights"', 'pg-insights pg-reads"', 1).replace('<script src="js/page.js"', '<script src="js/paging.js" defer></script>\n<script src="js/page.js"', 1)


def piece(p):
    files = ''.join(f'<a class="{"pg-btn" if i == 0 else "in-more"}" href="files/{f}" download>{E(t)}{" <span aria-hidden=" + chr(34) + "true" + chr(34) + ">↓</span>" if i == 0 else ""}</a>' for i, (f, t) in enumerate(p.get('files', [])))
    name, side, service = p['more']
    others = [q for q in PIECES if q is not p]; others.sort(key=lambda q: q['kind'] != p['kind'])
    from urllib.parse import quote
    media = f'<div class="in-video"><iframe src="{E(p["video"])}" title="{E(p["title"])}" allowfullscreen loading="lazy"></iframe></div>' if p.get('video') else f'<figure class="in-lead">{picture("../", p, True)}</figure>'
    return page('../', f'{p["title"]} | Solertic', p['sum'], f'img/insights/{p.get("pic", p["slug"])}.webp', f"""  <article class="in-piece" data-tone="light" aria-labelledby="page-title">
    <header class="in-piece__top">
      <div><h1 id="page-title">{E(p['title'])}</h1>
      <p class="in-piece__sum">{E(p['sum'])}</p>
      <p class="in-piece__meta">{LABEL[p['kind']]}, {E(p['note'])}. <time datetime="{p['day']}">{long_date(p['day'])}</time></p>
      {f'<p class="in-piece__get">{files}</p>' if files else ''}</div>
      {media}
    </header>
    <div class="in-text">{p['body']}
    <p class="in-help">Want us to do it for you? <a href="../quote.html?for={side}&amp;service={quote(service)}">See the price of {E(name)}</a></p></div>
  </article>
  <section class="in-next" data-tone="light" aria-labelledby="next-title">
    <h2 id="next-title">More to Use</h2>
    <ul class="in-row" role="list">
{chr(10).join(card('../', q) for q in others[:3])}
    </ul>
  </section>""")


if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, 'insights'), exist_ok=True)
    open(os.path.join(ROOT, 'insights.html'), 'w').write(index())
    for p in PIECES: open(os.path.join(ROOT, 'insights', p['slug'] + '.html'), 'w').write(piece(p))
    print(f'built insights.html and {len(PIECES)} pieces')
