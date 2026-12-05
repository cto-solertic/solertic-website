# Solertic website

A static site: `index.html`, plus `css/`, `js/`, `img/` and `fonts/`. No build step and no dependencies.

## Editing the words (for content writers)

The live site: https://cto-solertic.github.io/solertic-website/

Homepage text is in `index.html`, the About page in `about.html` and the Contact page in `contact.html`. To change it on github.com:

1. Open `index.html` in this repo and click the pencil icon (Edit this file).
2. Use Cmd+F (Ctrl+F on Windows) to find the sentence you want to change, and edit only the words between the tags, for example the text between `<p ...>` and `</p>`.
3. Click **Commit changes**. The live site updates about a minute later.

Where things are on the homepage, top to bottom:

- **Headline**: `Design, software and AI ... for growing organizations` (the `<br>` is the line break).
- **About**: the short note under the S tile, the big statement, and the paragraph about the team.
- **What we do**: one `<li>` per service, each with a title (`<h3>`) and one sentence (`<p>`).
- **From the studio**: picture descriptions (`alt="..."`), read aloud to people who can't see the pictures.
- **How a project runs**: one `<li>` per step, title and paragraph.
- **What we make**: the long line of capabilities, then a paragraph.
- **Start a project**: the call to action and its paragraph.
- **Email**: `hello@solertic.example` is a placeholder; replace every copy with the real address (homepage, About, Contact, and the `data-mailto` and `action` on the Contact form).

On the About page, the partner descriptions and the "Why one team" paragraph are draft copy written from the homepage; please check them. On the Contact page, the form writes the brief as an email in the visitor's own email app (the site has no server), so it needs the real address to be useful.

Keep each title short enough to sit on one line: the big rolling titles do not wrap. If a change looks wrong, the page's **History** button shows every edit, and any one can be undone.

## Run it locally

    python3 -m http.server 8000

Then open http://localhost:8000.

## How it is put together

The site runs on a small design system: tokens, base styles and components in
`css/`, one shared script in `js/site.js`, and the logo as recolourable symbols
in `img/brand.svg`. The homepage (`index.html`) is the mixed route (`css/mix.css` and `js/mix.js`, on top of `css/editorial.css`): an editorial layout with the logo's orange square travelling the page, and pinned sections that roll vertically. Open `index.html?intro` to replay its opening. Earlier versions are kept for comparison and are not indexed: `dot.html` (the dot route, `css/dot.css` and `js/dot.js`), `studio.html` (the editorial version, `js/editorial.js`) and `classic.html` (the first homepage). The rules are in [DESIGN.md](DESIGN.md) and the live
reference is `system.html`. New pages start from `_template.html`.

## Images

Everything in `img/` was made from the brand files. `t*` is the image strip, `b*` the branding cards, `p*` the process grid, `s*` the service tiles, plus `hero` and `feature`.

`source/` has the HTML each image was drawn from. To redraw them:

1. Edit the matching `.html` in `source/`.
2. Set the image name and size in `sizes.json`.
3. Run `python3 shot.py` from `source/` (it needs Playwright). It writes 2x JPEGs into `../img/`.

## Placeholders to replace before launch

- hello@solertic.example, in the Start a project section and the footer
- The branding cards show pieces of the Solertic identity. Swap them for client projects as each one is cleared to show; the card sizes are listed in the case study structure doc.
- Writings, LinkedIn, Instagram and Privacy Policy are in the Figma frame but are left out here until they have somewhere to link to.
