// Solertic site behaviour, shared by every page. Each part only runs when its
// markup is on the page, so pages include this one file and nothing else.
document.documentElement.classList.remove('no-js');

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
