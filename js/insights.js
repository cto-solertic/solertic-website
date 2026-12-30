// Insights: the tabs show one kind of piece. The kind is kept in the address, so a link can open on it (insights#template).
(() => {
  const tabs = [...document.querySelectorAll('.in-tab')], cards = [...document.querySelectorAll('.in-all .in-card')], soon = [...document.querySelectorAll('.in-soon')];
  if (!tabs.length) return;
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const show = (kind, move) => {
    if (!tabs.some(t => t.dataset.kind === kind)) kind = 'all';
    for (const t of tabs) t.setAttribute('aria-pressed', String(t.dataset.kind === kind));
    let k = 0;
    for (const c of cards) {
      c.hidden = kind !== 'all' && c.dataset.kind !== kind;
      if (!c.hidden && move && !calm) c.animate([{ opacity: 0, transform: 'translateY(12px)' }, { opacity: 1, transform: 'none' }], { duration: 300, delay: k++ * 35, easing: 'cubic-bezier(0.23, 1, 0.32, 1)', fill: 'backwards' });
    }
    for (const s of soon) s.hidden = s.dataset.kind !== kind;
  };
  for (const t of tabs) t.addEventListener('click', () => { show(t.dataset.kind, true); history.replaceState(history.state, '', t.dataset.kind === 'all' ? location.pathname : `#${t.dataset.kind}`); });
  show(location.hash.slice(1) || 'all');
})();
