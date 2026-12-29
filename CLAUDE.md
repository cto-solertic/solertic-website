# Working on the Solertic website

This file is public (the repo is). Keep secrets, personal details and client-private notes out of it.
README.md explains the pages and how to build them; DESIGN.md explains the design system.

## Going live

- A push to `main` publishes to solertic.com by itself, in about a minute. Push `main` only when asked
  to ("push to PROD"). Do not run `wrangler deploy` as well.
- Until then, work on a branch. Every branch gets a preview at
  `https://<branch>-solertic-site.adroit-associates.workers.dev`: share that link for review.
- After a push to `main`, check that the build passed (the check on the commit) and look at solertic.com.
- Commit as `cto-solertic <364218080+cto-solertic@users.noreply.github.com>`, never a personal address.
- Never touch the solertic.com mail records (MX, SPF, DKIM): mail runs on Microsoft 365.
- Never write a secret into the repo. `TURNSTILE_SECRET` lives only on the Worker.

## Building

- `work.html`, `work/*`, `business/`, `development/`, `privacy.html` and `ai-use.html` are generated.
  Change the text in `source/`, not the pages.
- After changing any page, CSS or JS, run `python3 -B source/seo.py` last. It writes what every page
  shares: the header button, closing section, footer, clean links, sharing tags, structured data,
  analytics, `sitemap.xml`, `llms.txt`, and the `?v=` tags that make browsers pick up new CSS and JS.
  Commit all the pages it changes.
- Links have no `.html`, so a plain file server cannot follow them. `npx wrangler dev` can.
- A changed font needs a new file name: fonts are cached for a year.

## Checking

Look at every visual change at 1440x900 and 390x844 before showing it, and with reduced motion on for
anything that moves. On the homepage, also check the opening (the dot on the big i opens until the work
fills the screen, projects take turns, and scrolling up closes it) and What We Do (it holds the screen
while four live scenes pass; on phones they follow one another).
Motion is switched by the class `mo` on `<html>`, never by a `prefers-reduced-motion` query in the CSS: the
visitor's system decides, unless they use the footer's switch or a link with `?motion` (or `?motion=off`).

Chrome's phone mode is not an iPhone. Check layout changes in WebKit (Safari's engine) as well, at
390x664, the screen left once Safari's bars show: `apt-get install webkit2gtk-driver xvfb` gives one here.
A grid of pictures at `height: 100%` needs a set height on the grid, or Safari stretches every picture.

## Design rules

- The brand is Sky Light: blue #0A5CE6, light blue #5CB8FF (the dot on navy only), navy #0B1F45, white.
- Titles in Allo Sharp, text in Allo. Keep it minimal, with plenty of white space.
- One smooth sky per page, with white around it. No patterns or squares on it. One navy block per page:
  the closing section and footer.
- The dot stays on the i. Never put it beside the S, after a title or loose on the page.
- Big letters are cropped from the wordmark (`#letter-s` and so on in `img/brand.svg`), never typed.
- Nothing that reads as solar: no gold, no round glows.
- Headings and the header button in Title Case; other buttons in sentence case.
- No small label above a heading.
- Small icons come from Hugeicons only, as inline SVG. Big arrows and the FAQ + and − are type characters.
- Panels and pictures have square corners; only buttons and fields are rounded (6px).
- Line drawings have no white fills.
- Every page but Contact ends with the same closing section (`CLOSING` in `source/seo.py`).
- Change only the section that was asked about; ask before redesigning anything else.

## Content rules

- Never invent facts, numbers, quotes, clients or links. Plain, direct English.
- Write "Kebab & Co", "KoboToolbox" and "KoboCollect".
- Insights stays hidden (`HIDDEN` in `source/seo.py`) until something is published there.
- The Privacy and How We Use AI pages are drafts in use, not yet reviewed by a lawyer.
