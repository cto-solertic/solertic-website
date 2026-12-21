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
        if p.startswith(('source/', 'preview/')) or p == '404.html':
            continue
        keep.append(p)
    # New pages not yet committed count too (never the private index-gradient.html).
    for p in [*ROOT.glob('*.html'), *ROOT.glob('work/*.html')]:
        if p.name in ('index-gradient.html', '404.html'):
            continue
        rel = p.relative_to(ROOT).as_posix()
        if rel not in keep:
            keep.append(rel)
    return sorted(keep)


def meta(s, attr, name):
    m = re.search(rf'<meta {attr}="{re.escape(name)}" content="([^"]*)">', s)
    return html.unescape(m.group(1)) if m else None


def lastmod(page):
    """The day the page last changed: today if it differs from the last commit, else that commit's date."""
    dirty = subprocess.run(['git', 'diff', '--quiet', 'HEAD', '--', page], cwd=ROOT).returncode != 0
    tracked = subprocess.run(['git', 'ls-files', '--error-unmatch', page], cwd=ROOT, capture_output=True).returncode == 0
    if dirty or not tracked:
        return date.today().isoformat()
    return subprocess.check_output(['git', 'log', '-1', '--format=%cs', '--', page], cwd=ROOT, text=True).strip()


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


def write_llms():
    """llms.txt: a plain summary for AI engines, made only from each page's own title and description."""
    def info(p):
        s = (ROOT / p).read_text()
        t = html.unescape(re.search(r'<title>(.*?)</title>', s, re.S).group(1)).strip()
        return t.replace(' | Solertic', '').replace('Solertic | ', ''), meta(s, 'name', 'description') or ''
    home_t, home_d = info('index.html')
    groups = [('Main pages', [p for p in pages() if not p.startswith('work/')]),
              ('Case studies', [p for p in pages() if p.startswith('work/')])]
    out = ['# Solertic', '', f'> {home_d}', '',
           'Solertic is one team for brand, websites, data and AI. Every service has a published scope and a fixed price. '
           'Contact: hello@solertic.com. Quotes: https://solertic.com/contact', '']
    for name, ps in groups:
        out += [f'## {name}', '']
        out += [f'- [{info(p)[0]}]({url_for(p)}): {info(p)[1]}' for p in ps if p != 'index.html']
        out.append('')
    (ROOT / 'llms.txt').write_text('\n'.join(out))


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
        kind = 'article' if page.startswith('work/') else 'website'
        block = '\n'.join([
            '<!-- seo -->',
            f'<link rel="canonical" href="{url_for(page)}">',
            f'<meta property="og:type" content="{kind}">',
            '<meta property="og:site_name" content="Solertic">',
            '<meta property="og:locale" content="en_CA">',
            f'<meta property="og:url" content="{url_for(page)}">',
            f'<meta property="og:title" content="{e(title)}">',
            f'<meta property="og:description" content="{e(desc)}">',
            f'<meta property="og:image" content="{img_url}">',
            '<meta name="twitter:card" content="summary_large_image">',
            f'<meta name="twitter:title" content="{e(title)}">',
            f'<meta name="twitter:description" content="{e(desc)}">',
            '<!-- /seo -->',
        ])
        anchor = re.search(r'<meta name="description" content="[^"]*">', s) or re.search(r'</title>', s)
        s = s[:anchor.end()] + '\n' + block + s[anchor.end():]
        f.write_text(s)

    for page in [*pages(), '404.html']:
        add_icons(ROOT / page)
        clean_links(ROOT / page)
        version_assets(ROOT / page)

    urls = '\n'.join(f'  <url><loc>{url_for(p)}</loc><lastmod>{lastmod(p)}</lastmod></url>' for p in pages())
    (ROOT / 'sitemap.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '\n</urlset>\n')
    write_llms()
    print(f'{len(pages())} pages tagged, sitemap.xml and llms.txt written')


if __name__ == '__main__':
    run()
