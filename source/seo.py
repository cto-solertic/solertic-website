"""Search and sharing tags for every public page, plus sitemap.xml.

Run after build_work.py and build_sides.py (which rewrite their pages' heads):

    python3 -B source/seo.py   (also applies Title Case to every heading: source/titlecase.py)

For each page it keeps the page's own title and description, and writes one block between
<!-- seo --> and <!-- /seo -->: the canonical address on solertic.com, Open Graph and Twitter
tags with absolute image addresses. Running it again replaces the block, so it is safe to repeat.
"""
import html, re, subprocess
from datetime import date
from pathlib import Path

SITE = 'https://solertic.com'
ROOT = Path(__file__).resolve().parent.parent
DEFAULT_IMAGE = 'img/feature.jpg'


def url_for(path):
    """The page's clean address: /about for about.html, /business/ for business/index.html."""
    if path == 'index.html':
        return SITE + '/'
    if path.endswith('/index.html'):
        return f'{SITE}/{path[:-len("index.html")]}'
    return f'{SITE}/{path[:-len(".html")]}'


def pages():
    out = subprocess.check_output(['git', 'ls-files', '*.html'], cwd=ROOT, text=True).split()
    keep = []
    for p in out:
        if p.startswith(('source/', 'preview/', 'directions/')) or p == '404.html':
            continue
        keep.append(p)
    # New pages not yet committed count too (never the private index-gradient.html).
    for p in [*ROOT.glob('*.html'), *ROOT.glob('work/*.html'), *ROOT.glob('insights/*.html')]:
        if p.name in ('index-gradient.html', '404.html'):
            continue
        rel = p.relative_to(ROOT).as_posix()
        if rel not in keep:
            keep.append(rel)
    return sorted(keep)


def meta(s, attr, name):
    m = re.search(rf'<meta {attr}="{re.escape(name)}" content="([^"]*)">', s)
    return html.unescape(m.group(1)) if m else None


# Review S1, S4: structured data (JSON-LD), made only from what the pages and source/*.json already say.
ORG = {'@type': 'Organization', '@id': SITE + '/#org', 'name': 'Solertic', 'url': SITE + '/',
       'logo': SITE + '/img/icon-512.png', 'email': 'hello@solertic.com',
       'address': {'@type': 'PostalAddress', 'streetAddress': '100 King Street West, Suite 5700', 'addressLocality': 'Toronto',
                   'addressRegion': 'ON', 'postalCode': 'M5X 1C7', 'addressCountry': 'CA'}}


def offers(price):
    """'From CAD 1,920 / USD 1,360, before tax.' -> one Offer per currency, with the published starting price."""
    out = []
    for cur, amt in re.findall(r'(CAD|USD) ([\d,]+)', price):
        spec = {'@type': 'PriceSpecification', 'priceCurrency': cur, 'valueAddedTaxIncluded': False}
        spec['minPrice' if 'From' in price else 'price'] = amt.replace(',', '')
        out.append({'@type': 'Offer', 'priceCurrency': cur, 'price': amt.replace(',', ''), 'priceSpecification': spec,
                    'description': price.strip()})
    return out


def answer(name, lead, price, timeline, best_for=''):
    """Review S4: one plain sentence first: what it is, who it is for, the price and the time."""
    parts = [f'{name}: {lead.strip().rstrip(".")}.']
    if best_for:
        parts.append(f'Best for: {best_for.strip().rstrip(".")}.')
    parts.append(price.strip())
    parts.append(f'Timeline: {timeline.strip().rstrip(".")}.')
    return ' '.join(parts)


def service_items(key):
    """The offers on the page (source/offers.py), so search engines read the same short list people see."""
    from offers import COPY, line_offers, monthly
    area = ['CA', 'US'] if key == 'business' else 'Worldwide'
    items = []
    def add(name, category, text, price):
        items.append({'@type': 'Service', 'name': name, 'category': category, 'provider': {'@id': ORG['@id']}, 'areaServed': area, 'description': text, 'offers': offers(price)})
    for ln in COPY[key]['lines']:
        for x, is_package, _ in line_offers(key, ln):
            lead = re.split(r'(?<=\.)\s', x['description'])[0] if is_package else x['tagline']
            add(x['name'], ln['name'], answer(x['name'], lead, x['price'], x['timeline'], x.get('best_for', '')), x['price'])
    for m in monthly(key):
        add(m['name'], 'Every month', f"{m['name']}: {m['lead']} {m['price']}, before tax.", m['price'])
    return items


def structured(page, s, title, desc, img_url):
    import json
    graph = [ORG]
    name = re.sub(r'\s*\|\s*Solertic$', '', title)
    if page == 'index.html':
        graph.append({'@type': 'WebSite', '@id': SITE + '/#site', 'name': 'Solertic', 'url': SITE + '/', 'publisher': {'@id': ORG['@id']}})
    else:
        crumbs = [('Home', SITE + '/')]
        if page.startswith('work/'):
            crumbs.append(('Work', SITE + '/work'))
        crumbs.append((name, url_for(page)))
        graph.append({'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(crumbs)]})
    faqs = re.findall(r'<details class="mx-faq"><summary>(.*?)</summary>\s*<p>(.*?)</p>', s, re.S)
    if faqs:
        clean = lambda v: html.unescape(re.sub(r'<[^>]+>', '', v)).strip()
        graph.append({'@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': clean(q), 'acceptedAnswer': {'@type': 'Answer', 'text': clean(a)}} for q, a in faqs]})
    if page in ('business/index.html', 'development/index.html'):
        graph.extend(service_items(page.split('/')[0]))
    if page.startswith('work/'):
        graph.append({'@type': 'CreativeWork', 'name': name, 'description': desc, 'image': img_url, 'url': url_for(page),
                      'creator': {'@id': ORG['@id']}})
    if page == 'about.html':
        for n, role in re.findall(r'class="ab-member__name">([^<]+)</span>\s*<span class="ab-member__role">([^<]+)<', s):
            graph.append({'@type': 'Person', 'name': html.unescape(n).strip(), 'jobTitle': html.unescape(role).strip(), 'worksFor': {'@id': ORG['@id']}})
    data = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('</', '<\\/')
    return f'<script type="application/ld+json">{data}</script>'


ICONS = ('<link rel="icon" href="{b}favicon.ico" sizes="32x32">\n'
         '<link rel="apple-touch-icon" href="{b}apple-touch-icon.png">\n'
         '<link rel="manifest" href="{b}site.webmanifest">')


def add_icons(f):
    """favicon.ico, the Apple touch icon and the web manifest, beside the SVG icon (same base path)."""
    s = f.read_text()
    s = re.sub(r'\n<link rel="icon" href="[^"]*favicon\.ico"[^>]*>|\n<link rel="apple-touch-icon"[^>]*>|\n<link rel="manifest"[^>]*>', '', s)
    m = re.search(r'<link rel="icon" href="([^"]*)img/logomark\.svg"[^>]*>', s)
    if not m:
        return
    s = s[:m.end()] + '\n' + ICONS.format(b=m.group(1)) + s[m.end():]
    f.write_text(s)


def clean_links(f):
    """Review G1: link to the clean addresses (about, work/ohw-dashboard, business/) the server answers with,
    not to the .html files it redirects from."""
    s = f.read_text()
    def fix(m):
        url = m.group(2)
        if '://' in url or url.startswith(('mailto:', 'tel:')):
            return m.group(0)
        path, rest = re.match(r'([^?#]*)(.*)', url).groups()
        if path.endswith('index.html'):
            path = path[:-len('index.html')] or './'
        elif path.endswith('.html'):
            path = path[:-len('.html')]
        return f'{m.group(1)}{path}{rest}"'
    s = re.sub(r'(<a\b[^>]*?\shref=")([^"]*)"', fix, s)
    f.write_text(s)


def version_assets(f):
    """Review P3: CSS and JS addresses carry a hash of the file (?v=...), so browsers can keep them for a year
    (see _headers) and still get a changed file at once."""
    import hashlib
    s = f.read_text()
    def tag(m):
        url = m.group(2).split('?')[0]
        local = (f.parent / url).resolve() if not url.startswith('/') else ROOT / url.lstrip('/')
        if not local.is_file():
            return m.group(0)
        v = hashlib.sha1(local.read_bytes()).hexdigest()[:8]
        return f'{m.group(1)}{url}?v={v}"'
    s = re.sub(r'(<link rel="stylesheet" href=")([^"]+\.css(?:\?v=[0-9a-f]+)?)"', tag, s)
    s = re.sub(r'(<script src=")([^"]+\.js(?:\?v=[0-9a-f]+)?)"', tag, s)
    f.write_text(s)


RESHOT = r'purplebird-brand/purplebird-brand_(?:cover|card)(?:-1000)?\.(?:webp|jpg)'  # pictures that changed under the same name


def version_pictures(f):
    """Browsers keep pictures for a week, so the ones in RESHOT carry a tag that changes with them."""
    import hashlib
    s = f.read_text()
    t = re.sub(rf'(img/work/{RESHOT})(?:\?v=[0-9a-f]+)?', lambda m: f"{m.group(1)}?v={hashlib.sha1((ROOT / m.group(1)).read_bytes()).hexdigest()[:8]}", s)
    if t != s: f.write_text(t)


def version_data():
    """The .json files that JS fetches are cached like pictures, so their addresses carry a hash too. Without it, a
    returning visitor got the new page with last week's list of pictures. Runs before the pages are tagged."""
    import hashlib
    for f in sorted((ROOT / 'js').glob('*.js')):
        s = f.read_text()
        t = re.sub(r"(fetch\(')(img/[^'?]+\.json)(?:\?v=[0-9a-f]+)?'", lambda m: f"{m.group(1)}{m.group(2)}?v={hashlib.sha1((ROOT / m.group(2)).read_bytes()).hexdigest()[:8]}'", s)
        if t != s: f.write_text(t)


def write_llms():
    """llms.txt: a plain summary for AI engines, made only from each page's own title and description."""
    def info(p):
        s = (ROOT / p).read_text()
        t = html.unescape(re.search(r'<title>(.*?)</title>', s, re.S).group(1)).strip()
        return t.replace(' | Solertic', '').replace('Solertic | ', ''), meta(s, 'name', 'description') or ''
    home_t, home_d = info('index.html')
    groups = [('Main pages', [p for p in pages() if not p.startswith(('work/', 'insights/')) and p not in HIDDEN]),
              ('Insights', [p for p in pages() if p.startswith('insights/')]),
              ('Case studies', [p for p in pages() if p.startswith('work/')])]
    out = ['# Solertic', '', f'> {home_d}', '',
           'Solertic is one team for brand, websites, data and AI. Every service has a published scope and a fixed price. '
           'Contact: hello@solertic.com. Instant quotes: https://solertic.com/quote. To talk: https://solertic.com/talk', '']
    for name, ps in groups:
        out += [f'## {name}', '']
        out += [f'- [{info(p)[0]}]({url_for(p)}): {info(p)[1]}' for p in ps if p != 'index.html']
        out.append('')
    for key, label in (('business', 'Businesses and Government'), ('development', 'International Development')):
        out += [f'## Services and packages: {label}', '']
        out += [f"- {x['description']}" for x in service_items(key)]
        out.append('')
    (ROOT / 'llms.txt').write_text('\n'.join(out))


# The header menu, the same on every page: the links, Talk to Solertic, and the Instant Quote button (its "In About a
# Minute" note is in css/mix.css).
NAV = [('about', 'About', ''), ('work', 'Work', ''), ('business/', 'Businesses and Government', ' data-side="business"'),
       ('development/', 'International Development', ' data-side="development"'), ('insights', 'Insights', ''),
       ('talk', 'Talk to Solertic', ' class="ed-nav__talk"'), ('quote', 'Instant Quote', ' class="ed-nav__cta"')]


def nav(f, page):
    s = f.read_text()
    m = re.search(r'<link rel="icon" href="([^"]*)img/logomark\.svg"', s)
    b = m.group(1) if m else ''
    here = page.split('/')[0].removesuffix('.html') + ('/' if page.startswith(('business/', 'development/')) else '')
    links = ''.join(f'\n    <a{extra} href="{b}{to}"{' aria-current="page"' if to == here else ""}>{name}</a>' for to, name, extra in NAV)
    s, n = re.subn(r'(<nav class="ed-nav"[^>]*>).*?(</nav>)', lambda m: f'{m.group(1)}{links}\n  {m.group(2)}', s, count=1, flags=re.S)
    assert n == 1, page
    f.write_text(s)


# Every page but Contact, Instant Quote and Talk to Solertic ends with the homepage's closing section, the only version of it.
CLOSING = """  <section class="mx-contact" id="contact" data-tone="blue" data-pill="Contact" aria-labelledby="contact-title"{sec}>
    <div class="mx-contact__fill"{fill}></div>
    <div class="ed-wrap mx-contact__body">
      <h2 id="contact-title">See Your Price in About a Minute</h2>
      <p class="mx-contact__lead">I am with a…</p>
      <ul class="mx-contact__who" role="list">
        <li><a href="{b}quote?for=business">Business or Public Agency <span class="mx-contact__arrow" aria-hidden="true">→</span></a></li>
        <li><a href="{b}quote?for=development">Development Organization <span class="mx-contact__arrow" aria-hidden="true">→</span></a></li>
      </ul>
      <div class="mx-contact__or">
        <img src="{b}img/team/anosha-nazari-face.webp" width="144" height="144" alt="" loading="lazy" decoding="async"><img src="{b}img/team/sami-nazari-face.webp" width="144" height="144" alt="" loading="lazy" decoding="async">
        <p>Prefer to talk first? <a href="{b}talk">Talk to Solertic</a><small>Anosha Nazari, CEO, or Sami Nazari, CTO</small></p>
      </div>
    </div>
  </section>
"""


def closing(f, page):
    s = f.read_text()
    s = re.sub(r'\n?  <section class="(?:pg-band|mx-contact)"[^>]*>.*?</section>\n', '\n', s, flags=re.S)
    s = re.sub(r'\n\s*</main>', '\n</main>', s)  # so running this again adds no blank lines
    if page not in ('contact.html', 'quote.html', 'talk.html'):
        m = re.search(r'<link rel="icon" href="([^"]*)img/logomark\.svg"', s)
        b = m.group(1) if m else ''
        home = page == 'index.html'
        block = CLOSING.format(b=b, sec='' if home else ' data-dot="section"', fill=' data-dot="full"' if home else '')
        s = s.replace('</main>', '\n' + block + '</main>', 1)
    f.write_text(s)


# Review K4: Cloudflare Web Analytics (no cookies, no personal data). The token is public by design.
BEACON = ('<!-- Cloudflare Web Analytics --><script defer src="https://static.cloudflareinsights.com/beacon.min.js" '
          'data-cf-beacon=\'{"token": "943f53f4b0b749f0858d7ea09bc33bae"}\'></script><!-- End Cloudflare Web Analytics -->')


def analytics(f):
    s = f.read_text()
    s = re.sub(r'<!-- Cloudflare Web Analytics -->.*?<!-- End Cloudflare Web Analytics -->\n?', '', s, flags=re.S)
    s = s.replace('</body>', BEACON + '\n</body>', 1)
    f.write_text(s)


# Review G3, X6: every page's footer, in columns: the address with the legal name under it, the links, then the email.
FOOT_LINKS = [
    [('about', 'About'), ('work', 'Work'), ('insights', 'Insights'), ('contact', 'Contact')],
    [('business/', 'Businesses and Government'), ('development/', 'International Development'), ('#services', 'Services')],
    [('quote', 'Instant Quote'), ('talk', 'Talk to Solertic'), ('privacy', 'Privacy'), ('ai-use', 'How We Use AI')],
]


def footer(f):
    s = f.read_text()
    m = re.search(r'<link rel="icon" href="([^"]*)img/logomark\.svg"', s)
    b = m.group(1) if m else ''
    home = f == ROOT / 'index.html'
    href = lambda to: (to if home else (b or './') + to) if to[0] == '#' else b + to
    cols = '\n'.join('      <div class="ft__col">' + ''.join(f'<a href="{href(to)}">{name}</a>' for to, name in col) + '</div>' for col in FOOT_LINKS)
    end = re.search(r'<a class="ft__end".*?</a>', s, re.S).group(0)
    row = f'''<div class="ft__row">
    <div class="ft__who">
      <p class="ft__addr">100 King Street West, Suite 5700,<br>Toronto, ON M5X 1C7, Canada.</p>
      <p class="ft__copy">© 2026 Solertic Inc.</p>
    </div>
    <nav class="ft__nav" aria-label="Footer">
{cols}
    </nav>
    <div class="ft__col ft__more"><a href="mailto:hello@solertic.com">hello@solertic.com</a>{end}</div>
  </div>
  '''
    s, n = re.subn(r'<div class="ft__row">.*?(?=<div class="ed-footer__mark)', lambda _: row, s, count=1, flags=re.S)
    assert n == 1, f
    f.write_text(s)


# Pages kept out of the menu, the footer, search and the sitemap.
HIDDEN = set()


def hide_links(f):
    s = f.read_text()
    for p in HIDDEN:
        s = re.sub(rf'\s*<a [^>]*href="[^"]*{p[:-5]}(?:\.html)?"[^>]*>[^<]*</a>', '', s)
    f.write_text(s)


def run():
    import titlecase
    titlecase.run()  # every heading in Title Case, before the tags are read
    for page in pages():
        f = ROOT / page
        s = f.read_text()
        title = html.unescape(re.search(r'<title>(.*?)</title>', s, re.S).group(1)).strip()
        desc = meta(s, 'name', 'description') or ''
        img = meta(s, 'property', 'og:image') or DEFAULT_IMAGE
        # Relative images are relative to the page; "../img/x.jpg" from work/ is /img/x.jpg.
        img_url = img if img.startswith('http') else f'{SITE}/' + str((Path(page).parent / img)).replace('\\', '/')
        img_url = re.sub(r'/[^/]+/\.\./', '/', img_url).replace('/./', '/')
        # Drop the old loose sharing tags; the block below carries them.
        s = re.sub(r'<meta property="og:(?:title|description|image|url|type|site_name|locale)" content="[^"]*">\n?', '', s)
        s = re.sub(r'<meta name="twitter:[a-z]+" content="[^"]*">\n?', '', s)
        s = re.sub(r'<link rel="canonical" href="[^"]*">\n?', '', s)
        s = re.sub(r'<!-- seo -->.*?<!-- /seo -->\n?', '', s, flags=re.S)
        e = lambda v: html.escape(v, quote=True)
        kind = 'article' if page.startswith(('work/', 'insights/')) else 'website'
        block = '\n'.join([
            '<!-- seo -->',
            f'<link rel="canonical" href="{url_for(page)}">',
            f'<meta property="og:type" content="{kind}">',
            '<meta property="og:site_name" content="Solertic">',
            f'<meta property="og:url" content="{url_for(page)}">',
            f'<meta property="og:title" content="{e(title)}">',
            f'<meta property="og:description" content="{e(desc)}">',
            f'<meta property="og:image" content="{img_url}">',
            '<meta name="twitter:card" content="summary_large_image">',
            *(['<meta name="robots" content="noindex">'] if page in HIDDEN else []),
            structured(page, s, title, desc, img_url),
            '<!-- /seo -->',
        ])
        anchor = re.search(r'<meta name="description" content="[^"]*">', s) or re.search(r'</title>', s)
        s = s[:anchor.end()] + '\n' + block + s[anchor.end():]
        f.write_text(s)

    for page in [*pages(), '404.html']:
        add_icons(ROOT / page)
        clean_links(ROOT / page)
        hide_links(ROOT / page)
        nav(ROOT / page, page)
        closing(ROOT / page, page)
        footer(ROOT / page)
        analytics(ROOT / page)
        version_assets(ROOT / page)

    urls = '\n'.join(f'  <url><loc>{url_for(p)}</loc><lastmod>{date.today().isoformat()}</lastmod></url>' for p in pages() if p not in HIDDEN)
    (ROOT / 'sitemap.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '\n</urlset>\n')
    write_llms()
    print(f'{len(pages())} pages tagged, sitemap.xml and llms.txt written')


if __name__ == '__main__':
    version_data()
    for p in pages(): version_pictures(ROOT / p)
    run()
