// The business and development pages (source/build_sides.py):
//   .sv-nav    the page's own menu: there from the first service line to the questions, with the section in view marked
//   .sv-item   a package, service or plan: pressing it opens a blue panel over its board with what is in it. The panel
//              grows out of its cell. The close button, Escape, a press outside or leaving the section closes it.
//   .sv-price  phones: the price list shows one service line at a time
// Links to an item (from the homepage, the price list or another panel) go to its section and open it.
(() => {
  const html = document.documentElement, still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!html.matches('.pg-side')) return;
  html.classList.add('sv-live');

  // --- The page's menu ---------------------------------------------------------------------
  const nav = document.querySelector('.sv-nav'), links = [...nav.querySelectorAll('a')], secs = links.map(a => document.getElementById(a.hash.slice(1)));
  let on = -2, queued = false;
  const mark = () => {
    queued = false;
    const line = innerHeight * 0.5, i = secs.findIndex(s => { const r = s.getBoundingClientRect(); return r.top <= line && r.bottom > line; });
    if (i === on) return;
    on = i;
    nav.classList.toggle('is-on', i >= 0);
    links.forEach((a, k) => k === i ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
    // On phones the menu scrolls sideways: bring the marked one into it.
    if (i >= 0) nav.firstElementChild.scrollTo({ left: Math.max(0, links[i].offsetLeft - 24), behavior: still ? 'auto' : 'smooth' });
  };
  addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(mark); } }, { passive: true });
  addEventListener('resize', mark);
  mark();

  // --- What is in it -----------------------------------------------------------------------
  const X = '<svg class="hi" viewBox="0 0 24 24" width="24" height="24" fill="none" aria-hidden="true"><path d="M18.9991 19L5 5.00098M19 5L5.00098 19" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  const items = [...document.querySelectorAll('.sv-item')];
  let now = null, anim = null;
  const parts = li => ({ cell: li.querySelector('.sv-cell'), btn: li.querySelector('h4 button'), more: li.querySelector('.sv-more'), board: li.closest('.sv-board') });
  // The cell's own place on the board, as a cut-out of the panel.
  const cut = li => {
    const { cell, board } = parts(li), c = cell.getBoundingClientRect(), b = board.getBoundingClientRect();
    return `inset(${c.top - b.top}px ${b.right - c.right}px ${b.bottom - c.bottom}px ${c.left - b.left}px)`;
  };
  const play = (li, frames, ms) => {
    anim?.cancel();
    if (still) return null;
    return anim = parts(li).more.animate(frames.map(clipPath => ({ clipPath })), { duration: ms, easing: 'cubic-bezier(0.22, 1, 0.36, 1)', fill: 'both' });
  };
  const rest = li => { const p = parts(li); li.classList.remove('is-open'); p.board.classList.remove('has-open'); };
  const close = (back = true) => {
    if (!now) return;
    const li = now, p = parts(li); now = null;
    p.btn.setAttribute('aria-expanded', 'false');
    for (const row of p.board.querySelectorAll('.sv-cell')) row.inert = false;
    if (back) p.btn.focus({ preventScroll: true });
    const a = play(li, ['inset(0px)', cut(li)], 280);
    if (a) a.onfinish = () => { a.cancel(); rest(li); }; else rest(li);
  };
  const open = (li, focus = true) => {
    if (now === li) return;
    if (now) { const was = now; now = null; anim?.cancel(); parts(was).btn.setAttribute('aria-expanded', 'false'); for (const c of parts(was).board.querySelectorAll('.sv-cell')) c.inert = false; rest(was); }
    items.forEach(x => x !== li && x.classList.contains('is-open') && rest(x));
    const p = parts(li); now = li;
    p.more.scrollTop = 0;
    li.classList.add('is-open'); p.board.classList.add('has-open');
    p.btn.setAttribute('aria-expanded', 'true');
    for (const c of p.board.querySelectorAll('.sv-cell')) c.inert = true;
    const a = play(li, [cut(li), 'inset(0px)'], 480);
    if (a) a.onfinish = () => a.cancel();
    if (focus) p.more.querySelector('.sv-close').focus({ preventScroll: true });
  };
  for (const li of items) {
    const { btn, more } = parts(li), shut = document.createElement('button');
    shut.type = 'button'; shut.className = 'sv-close'; shut.innerHTML = X;
    shut.setAttribute('aria-label', `Close ${btn.textContent}`);
    shut.addEventListener('click', () => close());
    more.prepend(shut);
    btn.addEventListener('click', () => open(li));
  }
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && now) close(); });
  document.addEventListener('pointerdown', e => { if (now && !e.target.closest('.sv-more, .sv-item, a')) close(false); });
  const seen = new Map();
  const io = new IntersectionObserver(es => { for (const e of es) { const was = seen.get(e.target); seen.set(e.target, e.intersectionRatio); if (now && was >= 0.3 && e.intersectionRatio < 0.3 && e.target.contains(now)) close(false); } }, { threshold: [0, 0.3, 0.6] });
  document.querySelectorAll('.sv-line, .sv-plans').forEach(s => io.observe(s));

  // A link to an item: js/paging.js takes the page to its section; this opens it.
  const target = hash => { const el = hash.length > 1 && document.getElementById(decodeURIComponent(hash.slice(1))); return el && el.matches('.sv-item') ? el : null; };
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href^="#"]'), li = a && target(a.hash);
    if (!li || e.metaKey || e.ctrlKey) return;
    if (!e.defaultPrevented) { e.preventDefault(); li.closest('section').scrollIntoView(); }
    open(li);
  });
  const arrive = () => { const li = target(location.hash); if (li) { li.closest('section').scrollIntoView({ behavior: 'instant' }); open(li, false); } };
  if (document.readyState === 'complete') arrive(); else addEventListener('load', arrive);
  addEventListener('hashchange', arrive);

  // --- Phones: one service line of the price list at a time ----------------------------------
  const lists = [...document.querySelectorAll('.sv-price')], phone = matchMedia('(max-width: 760px)');
  const show = i => lists.forEach((l, k) => { const is = !phone.matches || k === i; l.classList.toggle('is-shut', !is); l.querySelector('button').setAttribute('aria-expanded', String(is)); });
  lists.forEach((l, i) => l.querySelector('button').addEventListener('click', () => { if (phone.matches) show(i); }));
  show(0); phone.addEventListener('change', () => show(0));
})();
