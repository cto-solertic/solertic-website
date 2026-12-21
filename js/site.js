// Solertic site behaviour, shared by every page. Each part only runs when its
// markup is on the page, so pages include this one file and nothing else.
document.documentElement.classList.remove('no-js');

// Review C3: remember, for this visit, the first page seen, the site that sent the visitor and any
// campaign tags (utm_*), so a quote request can say where it came from. Nothing leaves the browser
// until the visitor sends the form.
try {
  if (!sessionStorage.getItem('solertic-source')) {
    const q = new URLSearchParams(location.search);
    const campaign = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term']
      .filter(k => q.get(k)).map(k => `${k.slice(4)}=${q.get(k)}`).join(', ');
    let referrer = '';
    try { const r = new URL(document.referrer); if (r.hostname !== location.hostname) referrer = r.hostname; } catch {}
    sessionStorage.setItem('solertic-source', JSON.stringify({ landing: location.pathname, referrer, campaign }));
  }
} catch {}

// Header: mobile menu and the hairline once the page scrolls.
for (const header of document.querySelectorAll('.site-header')) {
  const button = header.querySelector('.menu-button');
  const close = () => { header.classList.remove('is-open'); button?.setAttribute('aria-expanded', 'false'); };
  button?.addEventListener('click', () => button.setAttribute('aria-expanded', header.classList.toggle('is-open')));
  header.querySelectorAll('.nav a').forEach(a => a.addEventListener('click', close));
  document.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
  const onScroll = () => header.classList.toggle('is-scrolled', scrollY > 8);
  addEventListener('scroll', onScroll, { passive: true });
  onScroll();
}

// Carousels: previous/next buttons and arrow keys, one tile at a time.
for (const carousel of document.querySelectorAll('[data-carousel]')) {
  const controls = document.querySelector(`[data-carousel-controls="${carousel.id}"]`);
  const prev = controls?.querySelector('[data-dir="-1"]');
  const next = controls?.querySelector('[data-dir="1"]');
  const step = () => (carousel.firstElementChild?.offsetWidth || 600) + parseFloat(getComputedStyle(carousel).columnGap || 15);
  const go = dir => carousel.scrollBy({ left: step() * dir, behavior: 'smooth' });
  const update = () => {
    const max = carousel.scrollWidth - carousel.clientWidth - 2;
    if (prev) prev.disabled = carousel.scrollLeft <= 2;
    if (next) next.disabled = carousel.scrollLeft >= max;
    if (controls) controls.hidden = max <= 0;
  };
  prev?.addEventListener('click', () => go(-1));
  next?.addEventListener('click', () => go(1));
  carousel.addEventListener('keydown', e => {
    if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); go(e.key === 'ArrowRight' ? 1 : -1); }
  });
  carousel.addEventListener('scroll', update, { passive: true });
  addEventListener('resize', update);
  update();
}

// Marquees: the pause button (anything that moves for more than 5s needs one).
for (const marquee of document.querySelectorAll('.marquee')) {
  const button = marquee.querySelector('.marquee__toggle');
  button?.addEventListener('click', () => {
    const paused = marquee.classList.toggle('is-paused');
    button.setAttribute('aria-pressed', paused);
    button.setAttribute('aria-label', paused ? 'Play the image strip' : 'Pause the image strip');
  });
}

// Grid overlay: press G to see the 12-column grid (for design checks).
{
  let overlay;
  addEventListener('keydown', e => {
    if (e.key.toLowerCase() !== 'g' || e.metaKey || e.ctrlKey || e.altKey || /input|textarea|select/i.test(e.target.tagName) || e.target.isContentEditable) return;
    if (!overlay) {
      overlay = document.createElement('div');
      overlay.className = 'grid-overlay';
      overlay.setAttribute('aria-hidden', 'true');
      overlay.innerHTML = `<div class="container"><div class="grid">${'<span></span>'.repeat(12)}</div></div>`;
      document.body.append(overlay);
    }
    overlay.classList.toggle('is-on');
  });
}

// Two doors: remember which side a visitor chose (Business and public sector, or
// International development), mark it in the menu and fill it in on the brief form.
// It never redirects: the homepage always loads as it is.
(() => {
  const KEY = 'solertic-side', SIDES = ['business', 'development'];
  const save = v => { try { localStorage.setItem(KEY, v); } catch {} };
  let side = null;
  try { side = localStorage.getItem(KEY); } catch {}
  const pageSide = document.documentElement.dataset.side;
  if (SIDES.includes(pageSide)) { side = pageSide; save(side); }
  document.addEventListener('click', e => {
    const a = e.target.closest('[data-side-pick]');
    if (a && SIDES.includes(a.dataset.sidePick)) save(a.dataset.sidePick);
  });
  if (SIDES.includes(side)) for (const a of document.querySelectorAll(`.ed-nav a[data-side="${side}"]`)) a.classList.add('is-side');
  // "See services and prices" goes to the side picked before, or else to the two doors.
  if (SIDES.includes(side)) for (const a of document.querySelectorAll('[data-side-link]')) a.href = a.getAttribute('href').replace(/^#.*/, `${side}/`);
  const field = document.getElementById('f-for');
  if (field) {
    const asked = new URLSearchParams(location.search).get('for');
    const pick = SIDES.includes(asked) ? asked : side;
    if (SIDES.includes(pick)) field.value = pick;
    field.addEventListener('change', () => { if (SIDES.includes(field.value)) save(field.value); });
    // A "Get a quote" link names the service or package; start the brief with it.
    const service = new URLSearchParams(location.search).get('service'), brief = document.getElementById('f-brief');
    if (service && brief && !brief.value) brief.value = `I'm interested in: ${service}\n\n`;
  }
})();

// Phones and small tablets: a Menu button opens the main links in a full-screen sheet.
(() => {
  const nav = document.querySelector('.ed-nav');
  if (!nav) return;
  const btn = document.createElement('button');
  btn.type = 'button'; btn.className = 'ed-menu'; btn.textContent = 'Menu';
  btn.setAttribute('aria-expanded', 'false'); btn.setAttribute('aria-controls', 'ed-sheet');
  nav.append(btn);
  const sheet = document.createElement('div');
  sheet.className = 'ed-sheet'; sheet.id = 'ed-sheet'; sheet.hidden = true;
  const list = document.createElement('nav');
  list.setAttribute('aria-label', 'Menu');
  for (const a of nav.querySelectorAll('a')) list.append(a.cloneNode(true));
  sheet.append(list);
  document.body.append(sheet);
  const set = open => {
    sheet.hidden = !open;
    btn.setAttribute('aria-expanded', String(open));
    btn.textContent = open ? 'Close' : 'Menu';
    document.documentElement.classList.toggle('menu-open', open);
    if (open) list.querySelector('a')?.focus({ preventScroll: true });
  };
  btn.addEventListener('click', () => set(sheet.hidden));
  list.addEventListener('click', e => { if (e.target.closest('a')) set(false); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !sheet.hidden) { set(false); btn.focus(); } });
  matchMedia('(min-width: 901px)').addEventListener?.('change', e => { if (e.matches) set(false); });
})();
