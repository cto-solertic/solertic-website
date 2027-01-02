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

- `work.html`, `work/*`, `business/`, `development/`, `quote.html`, `talk.html`, `insights.html`, `insights/*`, `privacy.html`, `ai-use.html` and `accessibility.html` are generated.
  Change the text in `source/`, not the pages.
- After changing any page, CSS or JS, run `python3 -B source/seo.py` last. It writes what every page
  shares: the header button, closing section, footer, clean links, sharing tags, structured data,
  analytics, `sitemap.xml`, `llms.txt`, and the `?v=` tags that make browsers pick up new CSS and JS.
  Commit all the pages it changes.
- `source/build_wall.py` picks the pictures on the homepage's open wall (`js/wall.js`) and the services each one shows.
- Links have no `.html`, so a plain file server cannot follow them. `npx wrangler dev` can.
- Pictures and data in `img/` are cached for a week. `seo.py` puts a `?v=` tag on the `.json` files that JS fetches; a picture that changes needs a new file name.
- A changed font needs a new file name: fonts are cached for a year.

## Checking

Look at every visual change at 1440x900 and 390x844 before showing it, and with reduced motion on for
anything that moves. On the homepage, also check the opening: the wall of work fills the screen from
the start, drags, filters and opens a piece, one scroll lands on We Work With, and scrolling up goes back the same way.

Chrome's phone mode is not an iPhone. Check layout changes in WebKit (Safari's engine) as well, at
390x664, the screen left once Safari's bars show: `apt-get install webkit2gtk-driver xvfb` gives one here.
A grid of pictures at `height: 100%` needs a set height on the grid, or Safari stretches every picture.

## Design rules

- Titles in Allo Sharp, text in Allo. Keep it minimal.
- The colors are Sky Light: blue #0A5CE6, navy #0B1F45 (logo, text, dark sections), white, pale blue panels, and
  light blue #5CB8FF for the dot on navy only. Text and the logo on blue are white. No gold, no round glows.
- The S stands alone: no dot beside it.
- Headings and the header button in Title Case; other buttons in sentence case.
- No small label above a heading.
- Small icons come from Hugeicons only, as inline SVG. Big arrows and the FAQ + and − are type characters.
- Navy words turn white while the big dot is behind them (`.on-dot`, `js/site.js`).
- The blue dot travels through the page. Do not change how it moves unless asked.
- Line drawings have no white fills.
- The open wall has the sky behind the pictures and a smooth navy shade (#0B1F45) over them, with white words on it, lined up with
  the logo. Keep every word there at 4.5:1 or more over the lightest picture.
- On the homepage every section fills one screen and one scroll, swipe or key moves one page: the next section, or the
  next step of What We Do, How We Work and (phones) Why Solertic. Layouts are in `css/screens.css`; the pages are `L.pages`
  in `js/mix.js`, and the paging itself is `js/paging.js`, which About uses too. A section must stay exactly one screen tall (check 1280x640, 1024x768, 768x1024 and 390x664 too).
  The move is a spring (`glide` in `js/paging.js`) that a second scroll can carry on. Keep it light: nothing big may be redrawn on each frame.
  On touch screens the page stays under the finger (`grab`), then the spring carries on at the finger's speed.
  Reduced motion and phones held sideways scroll normally. The bar with the section name and Next is hidden for now (top of `css/screens.css`).
- What We Do: pictures fill the right half of the screen, edge to edge and top to bottom, with a little sky under the menu;
  the services are on the left, well apart, and the line about the one in view opens under its title (on phones too, where
  the pictures sit under the list).
- The titles in What We Do and How We Work are buttons too: pressing one goes to its step (`toStep` in `js/paging.js`).
- About uses the homepage's sizes: the same title and text sizes, and each section fills one screen, one scroll at a time (`.pg-about` in `css/pages.css`).
- About goes: the opening, The Team, Where We Are. What We Stand For was removed: it repeated Why Solertic from the homepage.
- The Team on About: the portrait chosen opens out within the row, never as a card floating over the page (`js/extras.js`).
- Where We Are has small blue jays that circle the CN Tower (`js/birds.js`). No pause button there: removed on request.
- The wall's columns stay about 4 to a desktop screen, so no picture is enlarged and blurry.
- We Work With is two halves, edge to edge, both on the same sky: the words, the button under them, and a drawing across
  the whole bottom: fine navy lines, light blue tints, one solid blue. They are infographics of familiar symbols, no scenes of
  places. In each, symbols circle something in the middle, and the two must look different: a public building on a square track
  with square frames for one, a turning globe with round ones for the other. The symbols are our own, drawn in fine lines with small details (`ICONS`); no extra line outside the dotted track. They draw themselves in, then keep moving gently
  (`source/build_doors.py`, `js/doors.js`). Pointed at, a half fills with the dot's blue and its words and lines turn white.
- No portraits beside Talk to Solertic in the closing section (`CLOSING` in `source/seo.py`): removed on request.
- Why Solertic is four columns side by side on one screen, edge to edge, in our blues from pale to navy, with short text. Sheets that took four scrolls
  were too much. On phones one opens at a time and the next slides up over it (`deck` in `js/mix.js`). Each has a line drawing
  in the style of How We Work (sharp outlines, one weight, small solid marks), in the color of the words, drawn in once (`source/build_why.py`). Keep the drawings of all
  the sections one family: tinted scenes, single icons and abstract shapes were all turned down here.
- The AI filter on the wall shows only work with AI in it, and the case study must say so. Today that is Kaka Kebab.
- From Solertic is two rows that go round, the top one right and the bottom one left (`source/build_gallery.py`, `js/mix.js`).
  They keep moving under the pointer, and stop with the pause button.
- What Our Clients Say comes right after From Solertic (`source/build_voices.py`), in the layout asked for: one client at a time, all on pale blue, the title at the top left,
  the words large and set to the right, and under them the count, two round arrows and the name. The client's logo is large in the left column, in navy (`source/build_client_logos.py`), and links to the project.
  It goes to the next by itself, waits under the pointer and stops once an arrow is used. No pause button there: removed on request. Grids with all six at once were turned down.
  The words are the clients' own: never change them. Packages, Solutions and Services was removed from the homepage: do not bring it back.
- The business and development pages follow the homepage too (`source/build_sides.py`, `css/sides.css`, `js/sides.js`): one screen and one scroll per
  section, edge to edge, in the same blues. Pricing stays calm: three offers per service line and three monthly ones, each a row with its name, one line
  and one small price (CAD for businesses, USD for development). What is offered is in `source/offers.py`; the words and prices are in `source/copy_sides.json`.
  Two offers never cover the same work, and no price is shown twice: there is no price list. Pressing a row opens a blue panel with what is in it, the
  other currency and any smaller or larger option. Their own menu sits under the header from the first service to Questions;
  the header is solid white while that menu shows and clear before it.
  A panel grows out of its row and folds back into it, with the name traveling between the two (CSS transitions, so it can turn round half way; from the keyboard it is instant).
- The Work page opens in two halves, asked for: on the left, on pale blue, a large sentence with two menus, "We [design] [Packaging] for [Everyone]"; on the right a picture
  that changes with it, edge to edge. Under the sentence are the project in the picture, the count and two round arrows, as in What Our Clients Say. On phones the picture sits under the sentence.
  A small bar in the middle of a full-screen picture was turned down: it copied pentagram.com. The verb goes with what is chosen (`MAKES`).
  Pictures are `SLIDES` in `source/build_work.py`: say what each shows and the part to keep in view; its industry comes from the case study.
  Options we have no published work for together are paler, and choosing one sets the other menu back. Pictures change by themselves until someone picks one; no pause button.
  Add an industry to `SECTORS` when a project in a new one is published.
- Then What We Make, one screen: a row for each project type (`TYPES`) with three pictures. Pressing one goes to Select Work and shows only those projects;
  from there on the page scrolls as usual (`data-free`, `js/paging.js`).
- The header slides away when the footer takes over the screen, on every page (`at-footer`, `js/site.js`), and comes back above it.
- Every page but Contact, Instant Quote and Talk to Solertic ends with the same closing section (`CLOSING` in `source/seo.py`): the first question of the instant quote,
  at the size of the other section titles, edge to edge and at the same height everywhere (`.mx-contact` in `css/mix.css`: no page sets its own). It says “I am with a…”, not “Who is it for?”, which was confusing; the quote uses the same words.
- Instant Quote (`quote.html`, `source/build_quote.py`, `css/quote.css`, `js/quote.js`) is one small white sheet on the sky (on phones, the whole screen), with one question at a time
  at reading size. No drawings, no pictures and no running price there: full-screen tiles with drawings that built up beside a running price were too big and too much.
  Each answer has one small Hugeicon on a white tile (`ICON` in `source/build_quote.py`), and the price shows the same one beside what was picked. Keep them that small.
  Most answers are one tap; there are never more than five, plus "Not sure yet?". The price comes once, at the end, with what is in it, next to a form with a name and an email.
  The answers say what people need in plain words (`NEEDS`); names, prices, times and contents come from `source/offers.py`, so a changed price needs no change there, and the build
  stops if an offer is missing. Quote links go there: `quote?for=business&service=Launch%20Kit` has that one picked and asks when. Each question must fit its screen without scrolling.
- Quotes go to `/api/quote`, which emails the team and files them in a SharePoint list (`worker/sharepoint.js`; set up once with `source/connect_sharepoint.mjs`,
  key in the `SHAREPOINT` secret on the Worker, never in the repo). Either one working is enough. Previews send nothing and say so.
- Talk to Solertic (`talk.html`) is only a booking page: the title and the Microsoft Bookings calendar, once its address is in `BOOKINGS_URL` (`source/build_quote.py`).
  It books 30 minutes with the CEO or CTO. No portraits, links or forms there: removed on request. Until the address is in, it says that booking opens soon.
- The header menu is `NAV` in `source/seo.py`. Up to 1160px wide it is the quote button and Menu.
- Project photos are chosen for the shape of each place, computers and phones apart: `CARDS` in `source/build_reel.py` (write them with `--cards`), `hero` and `LINE_PICKS`
  in `source/build_sides.py`, `TYPES` and `SLIDES` in `source/build_work.py`. Give the part to keep in view. Do not use the nearly empty screen (`ohw-dashboard` `ch03_01`).
- The nine projects open with pictures made in our own 3D studio (`source/studio`): close-ups, stacks, rows of screens. They show real work only:
  every surface is the client's own artwork or their live website, never invented. `COVER` and `LEADS_WITH` in `source/build_work.py` say what each page opens and each chapter leads with.
  Films come first: a project that has them opens with them (`OPENS_WITH`), full width, or side by side when there are two.
  An `.mp4` beside a picture of the same name is shown as a film: silent, in view only, with a pause button, and only the picture under reduced motion.
  Never sharpen or redraw faces.
- The footer has the address with the copyright under it on the left, and the links in columns (`FOOT_LINKS` in `source/seo.py`), between the menu and the big wordmark, a little nearer the wordmark.
- The footer fills the whole screen on every page, so at the end there is nothing but navy.
- Change only the section that was asked about; ask before redesigning anything else.

## Content rules

- Never invent facts, numbers, quotes, clients or links. Plain, direct English.
- Write "Kebab & Co", "KoboToolbox" and "KoboCollect".
- Insights is one screen: one line that says what it is, then two rows named by what they help with (`GROUPS`), three pieces each: title, one line, what you get and a small
  line drawing (`ART`, in the style of Why Solertic). Large pictures of documents full of small text and a different layout per group were confusing. On phones each row is a screen.
- AI Integration and Automation shows Kaka Kebab, the chat on the Kebab & Co website (`ch04_07` to `ch04_09`): real answers on the live site, set into our device photos.
- Insights pieces are `PIECES` in `source/build_insights.py`; the free files come from `source/build_downloads.py`. General advice only: no invented numbers or cases.
- `accessibility.html` is the record of a real test (`ACCESS` in `source/build_legal.py`). Test again before changing it.
- The Privacy and How We Use AI pages are drafts in use, not yet reviewed by a lawyer.
