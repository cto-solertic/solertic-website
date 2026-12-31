# Solertic website

The site for solertic.com: static HTML, CSS and JavaScript, served by one Cloudflare Worker that also
sends the quote form. No framework and no build step for the pages themselves.

## Pages

| Page | File |
| --- | --- |
| Home | `index.html` |
| About | `about.html` |
| Work, and each case study | `work.html`, `work/*.html` (built by `source/build_work.py`) |
| Business, NGOs and development | `business/index.html`, `development/index.html` (built by `source/build_sides.py`; what is offered is in `source/offers.py`) |
| Instant Quote, Talk to Solertic | `quote.html`, `talk.html` (from `source/build_quote.py`) |
| Insights (articles, videos, templates, free resources) | `insights.html`, `insights/` (from `source/build_insights.py`) |
| Contact and the quote form | `contact.html` |
| Not found | `404.html` |

## Editing the words

Hand-written pages (`index.html`, `about.html`, `contact.html`) can be edited directly: change only the
words between the tags. The work, business and development pages are generated: change the text in
`source/`, then rebuild:

    python3 -B source/build_work.py
    python3 -B source/build_sides.py
    python3 -B source/build_gallery.py   (the homepage's From Solertic grid; picks in the file)
    python3 -B source/seo.py

`seo.py` puts every heading in Title Case (`source/titlecase.py`), then writes each page's address
on solertic.com, its sharing tags (Open Graph, Twitter) and `sitemap.xml`. Run it after any build or
new page. The picture sets beside "What we do" and on the side pages are in `source/build_reel.py`
(five or six strong pieces each, best first); run it, then the steps above, after changing them.

The studio pictures and films (3D scenes of the clients' own artwork) come from `source/studio`; its README says how to make one.

New or replaced project pictures: put the .jpg (2000px wide) in `img/work/<project>/` under a file name that was
never used, give it a number in `source/pictures.py`, run `python3 -B source/build_reel.py --project <project>`,
then the builds above. Browsers keep pictures for a week, so an old address must not show a new picture.

Insights: add a piece to `PIECES` in `source/build_insights.py` (newest first), then run it and `source/seo.py`.

Quotes in SharePoint: run `node source/connect_sharepoint.mjs` once, signed in as a Microsoft 365 admin.

## Run it locally

    python3 -m http.server 8800

Then open http://localhost:8800. The quote form needs the Worker; locally it falls back to opening
the brief as an email draft.

## Deploying

`wrangler.jsonc` describes the Worker `solertic-site` in the Adroit Associates Cloudflare account,
where the solertic.com zone lives:

- every committed file except those in `.assetsignore` is served as-is, without running the Worker
  (free and unlimited); missing pages get `404.html`
- `www.solertic.com` redirects to `solertic.com` through a Redirect Rule on the zone
- only `POST /api/quote` runs the Worker (`worker/index.js`): it emails the brief to hello@solertic.com
  from website@mail.solertic.com, with the visitor's address as Reply-To

Cloudflare deploys it from GitHub (Workers Builds, set on the Worker under Settings > Builds):

- a push to `main` goes live on solertic.com, usually within a couple of minutes
- a push to any other branch makes a preview at a workers.dev address, never indexed by search engines;
  its quote form cannot send email

So keep unfinished work on a branch and merge it into `main` when it is ready to go live. To undo a bad
deploy, use Rollback on the Worker's Deployments tab, then revert the commit so the next push does not
bring it back.

If the connection is ever down, deploy by hand from a clean copy of the committed files, so nothing
private in the working folder goes out:

    git archive HEAD | tar -x -C /path/to/empty/folder
    cd /path/to/empty/folder && npx wrangler deploy

The quote form is protected by, in order: a hidden field and timing check, a per-visitor rate limit
(3 a minute), Cloudflare Turnstile (invisible; site key in `contact.html`, secret set once with
`npx wrangler secret put TURNSTILE_SECRET --name solertic-site`), and a daily cap (`DAILY_CAP`,
counted in the `solertic-quote-cap` KV namespace). Over the cap, or if sending fails, the page opens
the brief as an email draft instead. Mail for solertic.com itself stays on Microsoft 365; nothing
here changes its MX records.

## How it is put together

Tokens, base styles and the logo symbols are shared (`css/tokens.css`, `css/base.css`,
`img/brand.svg`). The homepage uses `css/mix.css` and `js/mix.js`; inner pages use `css/pages.css`,
`js/page.js` and `js/extras.js`, and the business and development pages in `css/sides.css` and `js/sides.js`. The rules are in [DESIGN.md](DESIGN.md).

## Images

Everything in `img/` was made from the brand files or from client work cleared to show. `source/` has
the HTML some images were drawn from; `python3 shot.py` in `source/` redraws them (it needs Playwright).
