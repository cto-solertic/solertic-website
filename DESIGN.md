# Solertic website design system

The brand is **Sky Light**: white space, one smooth sky, and letters cropped from the wordmark.

## Files

| File | What it holds |
| --- | --- |
| `css/tokens.css` | Palette, role tokens, surfaces, type scale, space, motion. The only place raw values live. |
| `css/base.css` | Fonts, reset, type classes, layout primitives. |
| `css/site.css` | What every page shares: header, menu, sky, buttons, questions, closing section, footer. |
| `css/home.css`, `js/home.js` | The homepage and its opening. |
| `css/pages.css` | Inner pages: page openings, section titles, fields, About, Insights, legal pages. |
| `css/work.css`, `css/contact.css` | Work, case studies and the two audience pages; Contact. |
| `js/motion.js` | Movement on every page: titles, blocks, drifting pictures, moving columns, the footer wordmark, the motion switch. |
| `js/page.js`, `js/extras.js` | Inner pages: pictures opening, the quote form. Every page: menu, cards that turn, price rows, drawings. |
| `img/brand.svg` | Wordmark, S and single letters as symbols. They take their colour from the surface. |

Load order: `tokens.css`, `base.css`, `site.css`, then the page's own styles; scripts with `defer`.

## Colour

| Token | Value | Use |
| --- | --- | --- |
| `--blue` | `#0A5CE6` | The dot, buttons, big letters, one full section |
| `--light-blue` | `#5CB8FF` | The dot and the closing underline on navy, nowhere else |
| `--navy` | `#0B1F45` | Logo, text, the closing section and footer |
| `--mist` | `#F3FAFF` | Quiet panels |
| `--sky` | `#A9D9FF` to `#CDE9FF` to `#EAF6FF` | One panel per page, with white around it |

Use roles (`--surface`, `--text`, `--text-muted`, `--line`), and change a section's colours with
`data-surface="mist | blue | navy"`.

## Rules

1. **The sky is smooth and appears once per page.** No patterns, squares or glows on it.
2. **The dot belongs to the i.** Never beside the S, after a title, or loose. On blue the logo is all white.
3. **Big letters are cropped by the edge of their panel.** Use the `#letter-*` symbols, one per page:
   i on the homepage, S on About, e on Work, c on Contact, t on Not Found.
4. **One navy block per page:** the closing section and footer together. Blue is the other strong section.
5. **Titles in Allo Sharp Medium, text in Allo Regular.** One `h1` per page, headings in order, no small
   label above a heading.
6. **Square corners on panels and pictures.** Buttons and fields use `--radius-control` (6px).
7. **Motion is light, quick and tied to something.** Titles rise line by line, blocks rise as they arrive,
   pictures drift inside their frame, and the opening of a page has columns of work that keep moving. Only
   transforms and opacity move, with `--ease-out`; nothing runs off screen. Every page is complete without it.
8. **Accessibility:** real alt text (or `alt=""` when decorative), visible focus, touch targets of 44px, a pause
   button on anything that keeps moving (`js/motion.js` adds it), and the motion switch in the footer.
9. **Logo in markup:** with `<use href="img/brand.svg#wordmark"/>` the outer `<svg>` takes
   `viewBox="0 0 3310 702"`, because the symbol carries its own `0 14` offset.

## The homepage

`js/home.js` runs it:

- **Opening.** The dot on the big i is a window. Scrolling opens it until the work fills the screen, then the
  projects in `.hm-win` take turns every three seconds.
- **What We Do.** Each service shows itself, with real material only: Zaytoun's packs, this page's own code, the
  prices and times from Popular Starting Points, and answers read from the Questions on the page. If a price
  or a time changes, change it in the chart (`.d-chart`) and in the cards (`.hm-pack`).
- **How We Work** is a flight of stairs whose line fills with the scroll. **Popular Starting Points** has a switch.

## Adding a page

1. Copy `about.html` and replace its `<main>`. Keep the sky opening with one letter.
2. Set the title and description, then run `python3 -B source/seo.py`: it writes the closing section,
   footer, sharing tags and sitemap.
3. Build it from the parts above before making a new one.
4. Check it at 390x844, 820x1100 and 1440x900, and in Safari's engine at 390x664.
