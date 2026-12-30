// The business and development pages (source/build_sides.py):
//   .sv-nav    the page's own menu: there from the first service line to the questions, with the section in view marked
//   .sv-item   an offer: pressing it opens a blue panel over its board with what is in it. The panel
//              grows out of its cell, and the name travels with it. The close button, Escape, a press outside or leaving the section closes it.
// Links to an item (from the homepage or another panel), or to an option inside one, go to its section and open it.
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
    nav.classList.toggle('is-on', i >= 0); document.documentElement.classList.toggle('has-nav', i >= 0);
    links.forEach((a, k) => k === i ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
    // On phones the menu scrolls sideways: bring the marked one into it.
    if (i >= 0) nav.firstElementChild.scrollTo({ left: Math.max(0, links[i].offsetLeft - 24), behavior: still ? 'auto' : 'smooth' });
  };
  // While the page moves, the rows passing under a still pointer do not light up.
  let calm = 0;
  addEventListener('scroll', () => { if (!calm) html.classList.add('is-moving'); clearTimeout(calm); calm = setTimeout(() => { calm = 0; html.classList.remove('is-moving'); }, 120); }, { passive: true });
  addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(mark); } }, { passive: true });
  addEventListener('resize', mark);
  mark();

  // --- What is in it -----------------------------------------------------------------------
  const X = '<svg class="hi" viewBox="0 0 24 24" width="24" height="24" fill="none" aria-hidden="true"><path d="M18.9991 19L5 5.00098M19 5L5.00098 19" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  const items = [...document.querySelectorAll('.sv-item')];
  let now = null;
  const parts = li => ({ cell: li.querySelector('.sv-cell'), btn: li.querySelector('h3 button'), more: li.querySelector('.sv-more'), name: li.querySelector('.sv-more__name'), board: li.closest('.sv-board') });
  // Opening and closing are CSS transitions (css/sides.css) between two states, so one can turn into the other half way.
  // Shut, the panel is cut down to its own cell, and its name lies exactly over the name in the cell.
  const fold = li => {
    const { cell, btn, more, name, board } = parts(li), c = cell.getBoundingClientRect(), b = board.getBoundingClientRect(), t = btn.getBoundingClientRect();
    const size = el => parseFloat(getComputedStyle(el).fontSize);
    more.style.clipPath = `inset(${c.top - b.top}px ${b.right - c.right}px ${b.bottom - c.bottom}px ${c.left - b.left}px)`;
    name.style.transform = `translate(${t.left - b.left - name.offsetLeft}px, ${t.top - b.top - name.offsetTop + more.scrollTop}px) scale(${size(btn) / size(name)})`;
  };
  const unfold = li => { const { more, name } = parts(li); more.style.clipPath = 'inset(0px)'; name.style.transform = 'none'; };
  const inert = (li, yes) => { for (const c of parts(li).board.querySelectorAll('.sv-cell')) c.inert = yes; };
  // Once the panel is back in its cell: the cell takes over in the same blue, then fades to its own color.
  const rest = li => {
    const { more, name } = parts(li);
    clearTimeout(li.wait);
    li.classList.add('is-back'); li.classList.remove('is-closing', 'is-instant');
    more.style.clipPath = name.style.transform = '';
    void li.offsetWidth;
    li.classList.remove('is-back');
  };
  // `quick` is for the keyboard, which gets its answer at once.
  const close = (back = true, quick = false) => {
    if (!now) return;
    const li = now, p = parts(li); now = null;
    p.btn.setAttribute('aria-expanded', 'false');
    inert(li, false);
    if (back) p.btn.focus({ preventScroll: true });
    li.classList.toggle('is-instant', quick);
    li.classList.add('is-closing'); li.classList.remove('is-open');
    if (quick) return rest(li);
    if (!still) fold(li);
    li.wait = setTimeout(rest, 380, li);
  };
  const open = (li, focus = true, quick = false) => {
    if (now === li) return;
    if (now) close(false, quick);
    const p = parts(li); now = li;
    clearTimeout(li.wait);
    if (!li.classList.contains('is-closing')) {
      p.more.scrollTop = 0;
      if (!still && !quick) { li.classList.add('is-instant'); fold(li); void p.more.offsetWidth; }
    }
    li.classList.toggle('is-instant', quick);
    li.classList.add('is-open'); li.classList.remove('is-closing');
    if (!still) unfold(li);
    p.btn.setAttribute('aria-expanded', 'true');
    inert(li, true);
    if (focus) p.more.querySelector('.sv-close').focus({ preventScroll: true });
  };
  for (const li of items) {
    const { btn, more } = parts(li), shut = document.createElement('button');
    shut.type = 'button'; shut.className = 'sv-close'; shut.innerHTML = X;
    shut.setAttribute('aria-label', `Close ${btn.textContent}`);
    shut.addEventListener('click', e => close(true, !e.detail));
    more.prepend(shut);
    btn.addEventListener('click', e => open(li, true, !e.detail));
  }
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && now) close(true, true); });
  document.addEventListener('pointerdown', e => { if (now && !e.target.closest('.sv-more, .sv-item, a')) close(false); });
  const seen = new Map();
  const io = new IntersectionObserver(es => { for (const e of es) { const was = seen.get(e.target); seen.set(e.target, e.intersectionRatio); if (now && was >= 0.3 && e.intersectionRatio < 0.3 && e.target.contains(now)) close(false); } }, { threshold: [0, 0.3, 0.6] });
  document.querySelectorAll('.sv-line').forEach(s => io.observe(s));

  // A link to an item: js/paging.js takes the page to its section; this opens it.
  const target = hash => { const el = hash.length > 1 && document.getElementById(decodeURIComponent(hash.slice(1))); return el ? el.closest('.sv-item') : null; };
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href^="#"]'), li = a && target(a.hash);
    if (!li || e.metaKey || e.ctrlKey) return;
    if (!e.defaultPrevented) { e.preventDefault(); li.closest('section').scrollIntoView(); }
    open(li, true, !e.detail);
  });
  const arrive = () => { const li = target(location.hash); if (li) { li.closest('section').scrollIntoView({ behavior: 'instant' }); open(li, false, true); } };
  if (document.readyState === 'complete') arrive(); else addEventListener('load', arrive);
  addEventListener('hashchange', arrive);
})();
