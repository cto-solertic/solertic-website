# Solertic website

The site for solertic.com: static HTML, CSS and JavaScript, served by one Cloudflare Worker that also
sends the quote form. No framework and no build step for the pages themselves.

## Pages

| Page | File |
| --- | --- |
| Home | `index.html` |
| About | `about.html` |
| Work, and each case study | `work.html`, `work/*.html` (built by `source/build_work.py`) |
| Business, NGOs and development | `business/index.html`, `development/index.html` (built by `source/build_sides.py`) |
| Contact and the quote form | `contact.html` |
| Not found | `404.html` |

## Editing the words

Hand-written pages (`index.html`, `about.html`, `contact.html`) can be edited directly: change only the
words between the tags. The work, business and development pages are generated: change the text in
`source/`, then rebuild:

    python3 -B source/build_work.py
    python3 -B source/build_sides.py
    python3 -B source/seo.py

`seo.py` writes each page's address on solertic.com, its sharing tags (Open Graph, Twitter) and
`sitemap.xml`. Run it after any build or new page.

## Run it locally

    python3 -m http.server 8800

Then open http://localhost:8800. The quote form needs the Worker; locally it falls back to opening
the brief as an email draft.

## Deploying

`wrangler.jsonc` describes the Worker `solertic-site` in the Adroit Associates Cloudflare account,
where the solertic.com zone lives:

- every file in the repo except those in `.assetsignore` is served as-is; missing pages get `404.html`
- `www.solertic.com` redirects to `solertic.com`
- `POST /api/quote` (`worker/index.js`) emails the brief to hello@solertic.com from
  website@mail.solertic.com, with the visitor's address as Reply-To

Deploy by hand with `npx wrangler deploy`, or connect the repo in Cloudflare (Workers Builds) so each
push to `main` deploys.

The quote email needs, once: `mail.solertic.com` onboarded in Cloudflare Email Service (Email Sending),
and hello@solertic.com verified as a destination address. Mail for solertic.com itself stays on
Microsoft 365; nothing here changes its MX records.

## How it is put together

Tokens, base styles and the logo symbols are shared (`css/tokens.css`, `css/base.css`,
`img/brand.svg`). The homepage uses `css/mix.css` and `js/mix.js`; inner pages use `css/pages.css`,
`js/page.js` and `js/extras.js`. The rules are in [DESIGN.md](DESIGN.md).

## Images

Everything in `img/` was made from the brand files or from client work cleared to show. `source/` has
the HTML some images were drawn from; `python3 shot.py` in `source/` redraws them (it needs Playwright).
