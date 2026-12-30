// Work index: filter the cards by project type or by sector. "All" brings back the feature layout.
// The sectors and project types in the opening are links to the list, and filter it too.
(() => {
  const list = document.querySelector('.wk-list');
  const buttons = [...document.querySelectorAll('.wk-filter')];
  const count = document.querySelector('.wk-count');
  if (!list || !buttons.length) return;
  const cards = [...list.querySelectorAll('.wk-card')];
  const chip = document.querySelector('.wk-filter--sector');   // shows the sector that was chosen in the opening
  const calm = matchMedia('(prefers-reduced-motion: reduce)');

  function apply(filter) {
    let shown = 0;
    for (const c of cards) {
      const on = filter === 'all' || c.dataset.disc.split(' ').includes(filter) || c.dataset.sector === filter;
      c.hidden = !on;
      if (on) shown++;
    }
    list.classList.toggle('is-filtered', filter !== 'all');
    list.classList.toggle('is-one', shown === 1);
    if (chip && filter !== chip.dataset.filter) chip.hidden = true;
    for (const b of buttons) b.setAttribute('aria-pressed', String(b.dataset.filter === filter));
    count.textContent = filter === 'all' ? '' : `${shown} project${shown === 1 ? '' : 's'}`;
    // Positions changed: let the page engine re-measure its stops and reveals.
    window.dispatchEvent(new Event('resize'));
  }

  for (const b of buttons) b.addEventListener('click', () => apply(b.dataset.filter));

  for (const a of document.querySelectorAll('.wk-sector, .wk-kind')) a.addEventListener('click', e => {
    if (e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    if (a.dataset.sector) {
      chip.dataset.filter = a.dataset.sector;
      chip.textContent = a.querySelector('.wk-name').textContent.trim();
      chip.hidden = false;
    }
    const filter = a.dataset.sector || a.dataset.kind;
    apply(filter);
    // With one scroll per screen (js/paging.js), the link itself takes the page there.
    if (!document.documentElement.matches('.is-paged')) document.getElementById('select-work').scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth' });
    buttons.find(b => b.dataset.filter === filter).focus({ preventScroll: true });
  });
})();
