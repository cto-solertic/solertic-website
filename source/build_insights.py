"""insights.html and insights/*.html: articles, templates and free resources.

    python3 -B source/build_insights.py   then source/seo.py

To add a piece, add it at the top of PIECES (newest first) and its picture (1600 x 1000) in img/insights/
(named after the slug, or 'pic').
kind is article, video, template or resource. A video has 'video' (an embed address) and needs its host in _headers.
Downloads are made by source/build_downloads.py.
"""
import os, re, sys
from datetime import date
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_work import E, ROOT, footer, head, header

KINDS = [('article', 'Articles', 'Article'), ('video', 'Videos', 'Video'), ('template', 'Templates', 'Template'), ('resource', 'Free Resources', 'Free resource')]

PIECES = [
    dict(slug='website-accessibility-check', pic='website-accessibility-check-aa', kind='article', day='2026-12-30', note='2 min read', title='Check Your Website’s Accessibility in 20 Minutes',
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
    dict(slug='website-brief-template', kind='template', day='2026-12-30', note='Word, 2 pages', title='Website Brief Template', files=[('website-brief-template.docx', 'Download for Word')],
         sum='The questions to answer before you ask anyone for a price.', alt='The first page of the website brief template',
         more=('Starter Website + Care', 'business', 'Starter Website + Care'), body="""
<p>Website projects often run late because of questions nobody answered at the start. This template asks them in six short parts: your organization, why now, your visitors, the pages and content, what the site must do, and the budget.</p>
<h2>How to Use It</h2>
<ul><li>Fill it in with the person who will approve the website, in one sitting.</li><li>Leave a line blank if you do not know. A blank is useful: it shows what to talk about first.</li><li>Send the same brief to everyone you ask, so the prices can be compared.</li></ul>
<h2>The Three Answers That Matter Most</h2>
<p><strong>What visitors come to do.</strong> “Book a table” or “find the application form” leads to a better site than “learn about us”.</p>
<p><strong>Who will update it.</strong> The answer decides how the site is built and how much training you need.</p>
<p><strong>A budget range.</strong> With a range, a team can tell you what fits. Without one, you get a guess.</p>"""),
    dict(slug='ai-policy-template', kind='template', day='2026-12-30', note='Word, 1 page', title='AI Policy Template for Teams', files=[('ai-policy-template.docx', 'Download for Word')],
         sum='One page that tells your team what is fine and what is not.', alt='The first page of the AI policy template',
         more=('AI Team Kickstart', 'business', 'AI Team Kickstart'), body="""
<p>If your team already uses AI tools without written rules, everyone is deciding alone what is safe to paste into them. A one-page policy fixes that. This one has the parts most teams need, with the choices left in brackets.</p>
<h2>How to Use It</h2>
<ul><li>Ask your team which tools they use today, and for what. Start from the real list.</li><li>Fill in the table: each tool, what it is for and what may go into it.</li><li>Name one person to ask, and one person to tell when something goes wrong.</li><li>Have the people responsible for privacy and legal matters review it before you adopt it.</li></ul>
<h2>Keep It Alive</h2>
<p>Tools and their terms change often. Put the review date in your calendar, and go over the page whenever you add a tool. This template is a starting point, not legal advice.</p>"""),
    dict(slug='indicator-tracker', at='4% 0', kind='template', day='2026-12-30', note='Excel', title='Indicator Tracker', files=[('indicator-tracker.xlsx', 'Download for Excel')],
         sum='Baselines, targets and quarterly results on one sheet that adds itself up.', alt='The indicator tracker spreadsheet with three example indicators',
         more=('Dashboard in 15 Days', 'development', 'Dashboard in 15 Days'), body="""
<p>A plain spreadsheet for project teams that report on indicators. You enter the baseline, the target and what was added each quarter. It works out the result so far, the progress to target and whether you are on track.</p>
<h2>How to Use It</h2>
<ul><li>Replace the three example rows with your own indicators.</li><li>In each quarter, enter only what was added in that quarter, not the running total.</li><li>Write the source of every number in the last column. You will need it at reporting time.</li></ul>
<h2>What “On Track” Means Here</h2>
<p>The sheet expects a quarter of the target for each quarter filled in. If your work comes in seasons, read the status with that in mind, or change the formula. It is made for indicators that add up. For percentages and averages, enter the result by hand.</p>"""),
    dict(slug='report-design-checklist', kind='resource', day='2026-12-30', note='PDF and Word, 1 page', title='Before Your Report Goes to Design', files=[('report-design-checklist.pdf', 'Download the PDF'), ('report-design-checklist.docx', 'Download for Word')],
         sum='A one-page checklist that saves a round of changes.', alt='The report design checklist',
         more=('Report Design Sprint', 'development', 'Report Design Sprint'), body="""
<p>Design goes fastest when the text is final. This checklist covers what to settle before you send a report to a designer: text, charts, photos, logos and format.</p>
<h2>Why It Matters</h2>
<p>A changed sentence on page 4 can move every page after it. A chart sent as a picture has to be drawn again from numbers somebody must find. A logo copied from a website prints badly. Each of these is quick to fix before design starts and slow to fix after it.</p>
<h2>How to Use It</h2>
<ul><li>Go through it with the person who approves the report.</li><li>If something cannot be settled in time, tell the designer which part will change.</li><li>Collect everyone’s comments in one list, and send them together.</li></ul>"""),
    dict(slug='compare-website-quotes', kind='article', day='2026-12-30', note='2 min read', title='How to Compare Two Website Quotes', pic='compare-website-quotes-tablet',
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
LABEL = {k: one for k, _, one in KINDS}
long_date = lambda d: (lambda x: f'{x:%B} {x.day}, {x.year}')(date.fromisoformat(d))


def picture(base, p, eager=False):
    f = f'{base}img/insights/{p.get("pic", p["slug"])}'
    return f'<img src="{f}.webp" srcset="{f}-800.webp 800w, {f}.webp 1600w" sizes="(max-width: 700px) 100vw, (max-width: 1100px) 50vw, 34vw" alt="{E(p["alt"])}" width="1600" height="1000"{f' style="object-position: {p["at"]}"' if p.get("at") else ""} loading="{"eager" if eager else "lazy"}" decoding="async">'


def card(base, p, level=3):
    return f"""        <li class="in-card"><a href="{base}insights/{p['slug']}.html">
          <figure>{picture(base, p)}</figure>
          <div class="in-card__text"><h{level}>{E(p['title'])}</h{level}>
          <p class="in-card__sum">{E(p['sum'])}</p>
          <p class="in-card__kind">{LABEL[p['kind']]}, {E(p['note'])}</p></div>
        </a></li>"""


def page(base, title, desc, image, body, current=''):
    top = head(base, title, desc, image, '').replace('css/work.css', 'css/insights.css').replace('class="no-js pg"', 'class="no-js pg pg-insights"')
    return top + header(base, current) + f'\n\n<main id="main">\n{body}\n</main>\n\n{footer(base)}\n</body>\n</html>\n'


# The index: one screen each, one scroll each. First the title beside FIRST, then a row per group. A group with
# nothing in it is not shown, so Videos appears with the first video.
FIRST = 'website-brief-template'
GROUPS = [('articles', 'Articles', ('article',)), ('videos', 'Videos', ('video',)), ('templates', 'Templates and Free Resources', ('template', 'resource'))]


def index():
    first = next(p for p in PIECES if p['slug'] == FIRST)
    rows = ''
    for gid, name, kinds in GROUPS:
        ps = [p for p in PIECES if p['kind'] in kinds and p is not first]
        if ps: rows += f"""
  <section class="in-group" id="{gid}" data-tone="light" aria-labelledby="{gid}-title">
    <h2 id="{gid}-title">{name}<span class="mx-stop" data-dot data-dot-at="page"></span></h2>
    <ul class="in-row" style="--n: {min(len(ps), 3)}" role="list">
{chr(10).join(card('', p) for p in ps)}
    </ul>
  </section>"""
    top = page('', 'Insights: Articles, Templates and Free Resources | Solertic', 'Practical articles, templates and free resources on websites, accessibility, reports, data and AI, from the Solertic team.', 'img/feature.jpg', f"""  <section class="in-first" data-tone="light" aria-labelledby="page-title">
    <div class="in-first__head">
      <h1 id="page-title">Insights<span class="mx-stop" data-dot data-dot-at="0.42"></span></h1>
      <p>Articles, templates and checklists you can use today, free and with no sign-up.</p>
    </div>
    <a class="in-first__piece" href="insights/{first['slug']}.html">
      <figure>{picture('', first, True)}</figure>
      <div class="in-first__text"><h2>{E(first['title'])}</h2>
      <p>{E(first['sum'])}</p>
      <span class="in-first__go">Get the {LABEL[first['kind']].lower()} <span aria-hidden="true">→</span></span></div>
    </a>
  </section>{rows}""")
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
    <ul class="in-row" style="--n: 3" role="list">
{chr(10).join(card('../', q) for q in others[:3])}
    </ul>
  </section>""")


if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, 'insights'), exist_ok=True)
    open(os.path.join(ROOT, 'insights.html'), 'w').write(index())
    for p in PIECES: open(os.path.join(ROOT, 'insights', p['slug'] + '.html'), 'w').write(piece(p))
    print(f'built insights.html and {len(PIECES)} pieces')
