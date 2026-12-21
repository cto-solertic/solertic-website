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
        s = re.sub(r'<meta property="og:(?:title|description|image|url|type|site_name)" content="[^"]*">\n?', '', s)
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
            f'<meta property="og:url" content="{url_for(page)}">',
            f'<meta property="og:title" content="{e(title)}">',
            f'<meta property="og:description" content="{e(desc)}">',
            f'<meta property="og:image" content="{img_url}">',
            '<meta name="twitter:card" content="summary_large_image">',
            '<!-- /seo -->',
        ])
        anchor = re.search(r'<meta name="description" content="[^"]*">', s) or re.search(r'</title>', s)
        s = s[:anchor.end()] + '\n' + block + s[anchor.end():]
        f.write_text(s)

    today = date.today().isoformat()
    urls = '\n'.join(f'  <url><loc>{url_for(p)}</loc><lastmod>{today}</lastmod></url>' for p in pages())
    (ROOT / 'sitemap.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '\n</urlset>\n')
    print(f'{len(pages())} pages tagged, sitemap.xml written')


if __name__ == '__main__':
    run()
