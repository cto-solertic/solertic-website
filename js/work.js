// Work index: filter the cards by discipline. "All" brings back the feature layout.
(() => {
  const list = document.querySelector('.wk-list');
  const buttons = [...document.querySelectorAll('.wk-filter')];
  const count = document.querySelector('.wk-count');
  if (!list || !buttons.length) return;
  const cards = [...list.querySelectorAll('.wk-card')];

  function apply(filter) {
    let shown = 0;
    for (const c of cards) {
      const on = filter === 'all' || c.dataset.disc.split(' ').includes(filter);
      c.hidden = !on;
      if (on) shown++;
    }
    list.classList.toggle('is-filtered', filter !== 'all');
    for (const b of buttons) b.setAttribute('aria-pressed', String(b.dataset.filter === filter));
    count.textContent = filter === 'all' ? '' : `${shown} project${shown === 1 ? '' : 's'}`;
    for (const f of list.querySelectorAll('.is-closed')) f.classList.remove('is-closed');
  }

  for (const b of buttons) b.addEventListener('click', () => apply(b.dataset.filter));
})();
