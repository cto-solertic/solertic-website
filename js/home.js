// The homepage's two pieces of motion, both driven by the page's own scroll:
//   - .hm-win       the window: starts as the dot on the big i and grows until the work fills the screen
//   - .hm-svc       the service whose picture is in view is marked in the list beside it
// Under reduced motion (or ?static) nothing here runs: the picture simply follows the opening.
(() => {
  const html = document.documentElement;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || /[?&]static\b/.test(location.search)) return;
  html.classList.add('hm-live');
  const clamp01 = v => Math.min(1, Math.max(0, v));
  const inOut = t => t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;

  const hero = document.querySelector('.hm-hero'), stage = hero.querySelector('.hm-hero__stage');
  const win = hero.querySelector('.hm-win'), letter = hero.querySelector('.hm-i');
  const items = [...document.querySelectorAll('.hm-svc__item')];
  const links = items.map(el => document.querySelector(`.hm-svc__list a[href="#${el.id}"]`));

  // The dot's box inside the stage: the top of the letter, 145.3 units square, 44.4 in from its left.
  let W = 0, H = 0, x = 0, y = 0, size = 0, start = 0, run = 1;
  const measure = () => {
    const s = stage.getBoundingClientRect(), i = letter.getBoundingClientRect(), u = i.height / 695.8;
    W = s.width; H = s.height;
    x = i.left - s.left + 44.4 * u; y = i.top - s.top; size = 145.3 * u;
    start = hero.getBoundingClientRect().top + scrollY;
    run = Math.max(1, hero.offsetHeight - H - parseFloat(getComputedStyle(hero).paddingTop));
    draw();
  };

  let service = -1;
  const draw = () => {
    // Open by 80% of the way; the rest holds the full picture for a moment.
    const p = clamp01((scrollY - start) / run / 0.8), e = inOut(p), k = 1 - e;
    win.classList.toggle('is-open', p > 0);
    win.classList.toggle('is-full', p > 0.92);
    win.inert = p <= 0.92;
    if (p > 0) {
      win.style.clipPath = `inset(${y * k}px ${(W - x - size) * k}px ${(H - y - size) * k}px ${x * k}px round ${size * 0.14 * k}px)`;
      win.style.setProperty('--tint', (1 - clamp01((p - 0.08) / 0.42)).toFixed(3));
      win.style.setProperty('--zoom', (1 + 0.2 * k).toFixed(4));
    }
    const line = innerHeight * 0.6;
    let on = 0;
    items.forEach((el, n) => { if (el.getBoundingClientRect().top < line) on = n; });
    if (on !== service) { service = on; links.forEach((a, n) => a.classList.toggle('is-on', n === on)); }
  };

  let queued = false;
  addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(() => { queued = false; draw(); }); } }, { passive: true });
  addEventListener('resize', measure);
  measure();
})();
