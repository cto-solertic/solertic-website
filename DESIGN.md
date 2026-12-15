# Solertic website design system

Every page is built from the same tokens and components. The live reference is
`system.html` (open it next to this file). Press **G** on any page to show the
12-column grid.

## Files

| File | What it holds |
| --- | --- |
| `css/tokens.css` | Palette, role tokens, surfaces, type scale, space, layout, motion. The only place raw values live. |
| `css/base.css` | Fonts, reset, type classes (`.t-*`), layout primitives (`.container`, `.grid`, `.stack`, `.section`). |
| `css/components.css` | Logo, header, nav, buttons, section head, media frames, cards, marquee, carousel, tile, footer. |
| `js/site.js` | Menu, header hairline, carousels, marquee pause, grid overlay. One script for every page. |
| `css/editorial.css`, `css/mix.css`, `js/mix.js` | The homepage: editorial layout, the travelling orange square, the vertical rolls and the opening. |
| `css/dot.css`, `js/dot.js` | The earlier dot route, kept on `dot.html` for comparison. |
| `img/brand.svg` | Wordmark and logomark as symbols. They take their colour from the surface. |
| `_template.html` | Copy this to start a new page. |

Load order on every page: `tokens.css`, `base.css`, `components.css`, then `js/site.js` with `defer`.

## Rules

1. **No raw values in pages.** Use tokens (`var(--space-6)`, `var(--text-muted)`) and classes. A page's own `<style>` block is for one-off layout only; once a second page needs it, move it to `components.css` and add it to `system.html`.
2. **Colour by role, not by name.** Components use `--surface`, `--text`, `--text-muted`, `--line`, `--accent`, `--on-accent`. To change a section's colours, set `data-surface="white | silver | ink | orange"` on it.
3. **Orange is for fills and big marks.** Never orange text at body size on white (contrast fails). One primary orange button per view.
4. **Type by role.** `.t-display` for page titles, `.t-h1` for section titles, `.t-h2` for card and lead titles, `.t-h3` for small titles. Allo Sharp Medium for titles, Allo Light for text. Keep headings in order (one `h1` per page) and use the class to set the size.
5. **Sections own their spacing, and there is plenty of it.** `.section` (96 → 160px) or `.section--lg` (120 → 240px); screen sections pad 48 → 128px top and bottom. Children don't add outer margins. Use `.stack` for vertical rhythm inside.
   **Sections are sized to the screen.** On landscape windows (761px wide and 560px tall or more), a section should read as one screen under the header:
   - `.section--fit`: exactly one screen. Mark the part that should take the leftover height with `.fill` (an image frame, a carousel). Images inside are cropped, never squashed. Use it for heroes, carousels and image-led calls to action.
   - `.section--screen`: at least one screen, content centred. Add `.section--spread` to pin the first block to the top and the last to the bottom. Use it for text-led sections and single rows of cards.
   - `.section--screens` with one `.screen` block per screen, for a section with more than one screen of content (Branding: one row of cards per screen). The title lives in the first screen; a `.fill` row in a screen stretches its card images to the height left.
   - Content is top-aligned in every screen, never centred. No carousels: show what fits side by side.
   On phones and portrait tablets these fall back to normal flow and images keep their ratios.
6. **Everything sits on the grid.** 12 columns; edges grow to 64px and gutters to 32px on large screens, content up to 1436px. Cards: small = 5 columns, large and half = 6, quarter (`.card-grid--4`) = 3. Under 760px everything is one column.
7. **Most sections open with a section head:** title on 7 columns, one empty column, intro on the last 4. No small labels above titles.
8. **When a frame crops, say what to keep.** If the subject sits in a corner (the wordmark in the hero), add `.media--keep-top-left`.
9. **Media slots have fixed ratios** (`.media--small`, `--large`, `--half`, `--tile`, `--feature`, `--hero`). They match the Case Study Structure brief; export images at 2×.
10. **Logo:** always the `brand.svg` symbol inside `.logo` or `.site-footer__mark`. At least 80px wide; below that use the logomark. On `orange` it turns all black automatically.
11. **Squares round at 14% of their width** (`--radius-square`), never a fixed pixel value. Controls use `--radius-control` (6px).
12. **Motion:** the hero enters once on load; nothing fades in on scroll. Buttons press (`scale(0.97)`), linked cards lift 2px and their image zooms 1.025, hover effects only on real pointers (`@media (hover: hover) and (pointer: fine)`). Interface transitions stay under 300ms with `--ease-out`. Anything moving for more than 5s has a pause button. All motion stops under reduced-motion.
13. **Accessibility:** every image has real alt text (or `alt=""` with `aria-hidden` when decorative), focus rings stay visible, touch targets are 44px or more.

## The dot route (dot.html)

The homepage now uses the mixed route in `js/mix.js`, which keeps the same idea (stops marked `data-dot`, one travelling square) inside the editorial layout. The table below describes the earlier `dot.html` markup.

The orange square from the wordmark is one element that travels the page. Pages mark where it stops with `data-dot`; `js/dot.js` measures the stops and moves a single fixed `.dot` between them as you scroll.

| Stop | Markup | What the dot does |
| --- | --- | --- |
| Hero host | `.dot-hero__host[data-dot="hero"]` | Fills the first screen as a rounded panel; content sits on it. |
| Title stop | `<span class="dot-anchor" data-dot="dot"></span>` as the last thing in a heading | Becomes the heading's full stop. |
| Panel | `.dot-hosted` with a `.dot-stage[data-dot="host"]` inside | Becomes the background behind a row of cards. |
| Steps | `section.dot-pin[data-dot-pin]` > `.dot-pin__frame`, each `.dot-step` holding a `data-dot="step"` anchor | The section holds still while the dot hops step to step; the active step reads full strength. |
| Full section | `section.dot-full` with `.dot-stage[data-dot="full"]` | Fills the section edge to edge. |
| Footer logo | `.site-footer__mark[data-dot="logo"]` | Lands as the wordmark's i-dot. |

Rules for the route:
- Stops go in page order and each section has at most one, except the step pin.
- Content that sits on the dot takes orange-surface colours automatically. Never put an orange image on a panel or full stop.
- Without JavaScript or with reduced motion every stop is drawn in place (static squares and orange panels), so the page still reads.
- The intro (wordmark drop, flight to the header, nav wave) plays once a session; any input skips it, and `?intro` replays it.
- Other pages don't load `dot.css` or `dot.js` unless they get their own route. `classic.html` keeps the first homepage and `dot.html` the dot route, both for reference.

14. **Logo files in markup.** When a page uses `<use href="img/brand.svg#wordmark"/>`, the outer `<svg>` takes `viewBox="0 0 3310 702"`: the symbol carries its own `0 14` offset, so repeating it shifts the logo and clips the letters. Only an inline copy of the paths uses `0 14 3310 702`. The logo is the December 2026 revision; `source/build_logo.py` brings a designer's export into these units (and the i dot to `2639.4, 19.4`, 145.3 square, which `js/mix.js`, `js/page.js` and `js/dot.js` use to land the travelling square on it).
15. **Brand book (Visual Identity, Dec 2026):** the square is 141 units with a 20-unit radius (14% of its width), rounded to a whole pixel on screen. Keep 3x the square clear around the wordmark, except in the footer: there, by design, the wordmark runs edge to edge on pure black (#000), sitting on the bottom edge, as in the Idea Board footer. Dark grounds are near black `#202220`; `#121211` is for the wordmark.

## Inner pages (about.html, contact.html)

Inner pages load `tokens.css`, `base.css`, `editorial.css`, `mix.css`, then `css/pages.css`, and `js/page.js` instead of `js/mix.js`. Put `class="pg"` on `<html>`. The motion is declared in the markup; `js/page.js` lists every attribute at its top. In short:

- **The travelling square:** every `[data-dot]` is a stop, in page order. With no value it is a small square (a title's full stop, a bullet). `data-dot="section"` fills a section, `"panel"` fills a panel such as the contact form, and `"logo"` is the square on the footer wordmark (always last).
- **Pinned stages:** `[data-pin]` holds the screen while its content moves. Stops inside it are held for the whole pin. `[data-roll]` is the vertical roll from the homepage (titles move up through one line, pictures or tiles move down). `data-scrub="pin"` darkens a statement as the pin runs.
- **Stacked cards:** `.pg-stack > .pg-card` cards stick and pile up. A covered card steps back from its bullet. A bullet with `data-dot-sticky` holds the square while its card is stuck.
- **Smaller pieces:** `.pg-odo` (digits roll up to a number), `.pg-do [data-peek]` (a picture under the cursor, real pointers only), `[data-reveal]` (a picture opens from the middle), `.pg-band` (an orange section).
- **Opening:** `.pg-hero--full` with one `.pg-title` ending in its square. The words rise once and the square drops in last.
- **Without motion:** reduced motion or `?static` draws every stop in place (orange squares, orange band and form) and lays rolls out as lists. The form works either way.

## Adding a page

1. Copy `_template.html` to the new page.
2. Set the title, description and Open Graph tags; mark the current nav link with `aria-current="page"`.
3. Build it from sections. Reach for an existing component first.
4. Check it at 375px, 1024×768, 1512×900 and a portrait tablet, and with **G** on. Each section should read as one screen on the landscape sizes.

The header and footer are copied into each page. When a page links back to the homepage, use `./#section` links. If the site grows past a handful of pages, a small build step can include them instead.

## Placeholders still to replace

- `hello@solertic.example` (homepage, template, footer).
- Branding cards show the Solertic identity; swap in client work as it is cleared.
