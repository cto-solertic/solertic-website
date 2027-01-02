// Work index. First the opening: "We design Packaging for Everyone", two menus that choose the pictures beside it.
// Then the list: filter the cards by project type. "All" brings back the feature layout. The types in What We Make are links to the list, and filter it too.
(() => {
  const open = document.querySelector('.wk-open');
  if (!open) return;
  const $ = s => open.querySelector(s), $$ = s => [...open.querySelectorAll(s)];
  const slides = $$('.wk-slide'), said = $('[data-said]'), cap = $('.wk-cap'), nav = $('.wk-go2'), count = $('.wk-count'), verb = $('.wk-verb'), stage = $('.wk-slides');
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  const pick = { what: 'all', who: 'all' };
  const fits = (s, what, who) => (what === 'all' || s.dataset.kind === what) && (who === 'all' || s.dataset.sector === who);
  const load = s => { const i = s?.querySelector('img[data-src]'); if (i) { i.srcset = i.dataset.srcset; i.src = i.dataset.src; i.removeAttribute('data-src'); } return s?.querySelector('img'); };
  let set = [], at = 0, timer = 0, turn = 0;
  const held = new Set();

  const show = i => {
    at = (i + set.length) % set.length;
    const mine = ++turn, next = set[at], img = load(next);
    // The next picture shows once it has arrived, so the screen is never empty.
    const go = () => { if (mine !== turn) return; 
      const was = slides.find(s => s.classList.contains('is-on'));
      if (was !== next) {
        for (const s of slides) { s.classList.toggle('was-on', s === was); s.classList.toggle('is-on', s === next); }
        if (!calm.matches && next.animate) {
          const o = { duration: 850, easing: 'cubic-bezier(0.77, 0, 0.18, 1)' };
          next.animate([{ clipPath: 'inset(100% 0 0 0)' }, { clipPath: 'inset(0)' }], o); img.animate([{ transform: 'translateY(14%) scale(1.06)' }, { transform: 'none' }], o);
          cap.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 500, easing: 'ease' });
        }
        cap.href = next.querySelector('a').getAttribute('href'); cap.firstElementChild.textContent = next.dataset.name; cap.lastElementChild.textContent = next.dataset.line;
      }
      count.firstElementChild.textContent = at + 1; load(set[(at + 1) % set.length]);
    };
    if (img.complete && img.naturalWidth) go(); else img.decode().then(go, go);
  };
  const wait = () => { clearTimeout(timer); if (!held.size && set.length > 1 && !calm.matches) timer = setTimeout(() => { show(at + 1); wait(); }, 5500); };
  const hold = (why, yes) => { held[yes ? 'add' : 'delete'](why); wait(); };
  const choose = () => {
    set = slides.filter(s => fits(s, pick.what, pick.who) && (pick.what !== 'all' || pick.who !== 'all' || s.hasAttribute('data-start')));
    nav.hidden = set.length < 2; count.hidden = false; count.lastElementChild.textContent = set.length;
    show(0); wait();
  };

  // A word that changes comes up into its place.
  const rise = el => { if (!calm.matches && el.animate) el.animate([{ opacity: 0, transform: 'translateY(0.28em)' }, { opacity: 1, transform: 'none' }], { duration: 420, easing: 'cubic-bezier(0.23, 1, 0.32, 1)' }); };
  const write = (el, text) => { if (el.textContent !== text) { el.textContent = text; rise(el); } };
  // The last word stays on one line with its arrow.
  const name = (m, text) => { if (m.text === text) return; m.text = text; const i = text.lastIndexOf(' ') + 1; m.word.firstElementChild.textContent = text.slice(0, i); m.word.querySelector('.wk-last span').textContent = text.slice(i); rise(m.word); };
  const menus = $$('.wk-pick').map(box => {
    const button = box.querySelector('button'), list = box.querySelector('ul'), items = [...list.children], name = list.dataset.name;
    return { box, button, list, items, name, word: button.querySelector('.wk-word'), text: items[0].textContent, i: 0 };
  });
  const point = (m, i) => { m.i = (i + m.items.length) % m.items.length; m.items.forEach((li, j) => li.classList.toggle('is-at', j === m.i)); m.list.setAttribute('aria-activedescendant', m.items[m.i].id); const li = m.items[m.i], l = m.list; l.scrollTop = Math.min(li.offsetTop - 8, Math.max(l.scrollTop, li.offsetTop + li.offsetHeight + 8 - l.clientHeight)); };
  const close = (m, back) => { if (m.list.hidden) return; m.list.hidden = true; m.button.setAttribute('aria-expanded', 'false'); if (back) m.button.focus({ preventScroll: true }); hold('menu', false); };
  const unfold = m => {
    for (const o of menus) if (o !== m) close(o);
    // Paler: we have no published work that is both. Choosing it still works, and sets the other menu back.
    for (const li of m.items) li.classList.toggle('is-none', !slides.some(s => m.name === 'what' ? fits(s, li.dataset.key, pick.who) : fits(s, pick.what, li.dataset.key)));
    m.list.style.maxHeight = ''; m.list.hidden = false;
    m.list.style.maxHeight = Math.max(160, innerHeight - m.list.getBoundingClientRect().top - 12) + 'px';
    m.button.setAttribute('aria-expanded', 'true'); hold('menu', true);
    point(m, m.items.findIndex(li => li.dataset.key === pick[m.name])); m.list.focus({ preventScroll: true });
  };
  const mark = m => { const li = m.items.find(li => li.dataset.key === pick[m.name]); m.items.forEach(o => o.setAttribute('aria-selected', String(o === li))); name(m, li.textContent); if (li.dataset.verb) write(verb, li.dataset.verb); };
  const take = (m, li) => {
    pick[m.name] = li.dataset.key;
    if (!slides.some(s => fits(s, pick.what, pick.who))) pick[m.name === 'what' ? 'who' : 'what'] = 'all';
    menus.forEach(mark); close(m, true); held.delete('chosen'); choose();
    said.textContent = `We ${verb.textContent} ${menus[0].text} for ${menus[1].text}. ${set.length} picture${set.length === 1 ? '' : 's'}.`;
  };
  for (const m of menus) {
    m.button.addEventListener('click', () => m.list.hidden ? unfold(m) : close(m, true));
    m.button.addEventListener('keydown', e => { if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); e.stopPropagation(); unfold(m); } else if (e.key === ' ') e.stopPropagation(); });
    m.list.addEventListener('pointermove', e => { const i = m.items.indexOf(e.target.closest('li')); if (i >= 0 && i !== m.i) point(m, i); });
    m.list.addEventListener('click', e => { const li = e.target.closest('li'); if (li) take(m, li); });
    m.list.addEventListener('keydown', e => {
      if (e.key === 'Tab') { close(m, true); return; }
      const to = { ArrowDown: m.i + 1, ArrowUp: m.i - 1, Home: 0, End: m.items.length - 1 }[e.key];
      const typed = e.key.length === 1 && e.key !== ' ' ? [...m.items.keys()].map(k => (m.i + 1 + k) % m.items.length).find(k => m.items[k].textContent.toLowerCase().startsWith(e.key.toLowerCase())) : undefined;
      if (to === undefined && typed === undefined && !['Enter', ' ', 'Escape', 'PageDown', 'PageUp'].includes(e.key)) return;
      e.preventDefault(); e.stopPropagation();
      if (e.key === 'Enter' || e.key === ' ') take(m, m.items[m.i]); else if (e.key === 'Escape') close(m, true); else if (to !== undefined || typed !== undefined) point(m, to ?? typed);
    });
  }
  document.addEventListener('pointerdown', e => { for (const m of menus) if (!m.box.contains(e.target)) close(m); });
  [...nav.querySelectorAll('button')].forEach((b, i) => b.addEventListener('click', () => { hold('chosen', true); show(at + (i ? 1 : -1)); }));
  for (const el of [stage, $('.wk-foot')]) { el.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') hold('pointer', true); }); el.addEventListener('pointerleave', () => hold('pointer', false)); }
  open.addEventListener('focusin', e => hold('focus', e.target.matches(':focus-visible'))); open.addEventListener('focusout', () => hold('focus', false));
  new IntersectionObserver(([e]) => { hold('away', !e.isIntersecting); if (!e.isIntersecting) menus.forEach(m => close(m)); }, { threshold: 0.4 }).observe(open);
  // A sideways swipe goes to the next picture.
  let x = 0, y = 0;
  stage.addEventListener('touchstart', e => { x = e.touches[0].clientX; y = e.touches[0].clientY; }, { passive: true });
  stage.addEventListener('touchend', e => {
    const dx = e.changedTouches[0].clientX - x, dy = e.changedTouches[0].clientY - y;
    if (Math.abs(dx) > 44 && Math.abs(dx) > 1.6 * Math.abs(dy) && set.length > 1) { e.preventDefault(); hold('chosen', true); show(at + (dx < 0 ? 1 : -1)); }
  });
  choose();
})();

(() => {
  const list = document.querySelector('.wk-list');
  const buttons = [...document.querySelectorAll('.wk-filter')];
  const count = document.querySelector('.wk-count');
  if (!list || !buttons.length) return;
  const cards = [...list.querySelectorAll('.wk-card')];
  const calm = matchMedia('(prefers-reduced-motion: reduce)');

  function apply(filter) {
    let shown = 0;
    for (const c of cards) {
      const on = filter === 'all' || c.dataset.disc.split(' ').includes(filter);
      c.hidden = !on;
      if (on) shown++;
    }
    list.classList.toggle('is-filtered', filter !== 'all');
    list.classList.toggle('is-one', shown === 1);
    for (const b of buttons) b.setAttribute('aria-pressed', String(b.dataset.filter === filter));
    count.textContent = filter === 'all' ? '' : `${shown} project${shown === 1 ? '' : 's'}`;
    // Positions changed: let the page engine re-measure its stops and reveals.
    window.dispatchEvent(new Event('resize'));
  }

  for (const b of buttons) b.addEventListener('click', () => apply(b.dataset.filter));

  for (const a of document.querySelectorAll('.wk-kind')) a.addEventListener('click', e => {
    if (e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    const filter = a.dataset.kind;
    apply(filter);
    // With one scroll per screen (js/paging.js), the link itself takes the page there.
    if (!document.documentElement.matches('.is-paged')) document.getElementById('select-work').scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth' });
    buttons.find(b => b.dataset.filter === filter).focus({ preventScroll: true });
  });
})();
