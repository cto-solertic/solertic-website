// Work index: filter the cards by project type or by sector. "All" brings back the feature layout.
// The sectors and project types in the opening are links to the list, and filter it too. The opening shows one
// large picture of the sector pointed at; until then it goes through them once by itself.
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
    document.getElementById('select-work').scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth' });
    buttons.find(b => b.dataset.filter === filter).focus({ preventScroll: true });
  });

  const top = document.querySelector('.wk-open'), html = document.documentElement;
  const names = [...top.querySelectorAll('.wk-sector')], pics = [...top.querySelectorAll('.wk-open__pics img')];
  // The header is clear over the opening.
  new IntersectionObserver(e => html.classList.toggle('wk-top', e.at(-1).isIntersecting), { rootMargin: '-36px 0px -94% 0px' }).observe(top);
  let turns = 0, tour = 0, at = -1;
  const show = i => {
    if (i === at) return;
    names.forEach((a, k) => a.classList.toggle('is-on', k === i));
    pics.forEach((p, k) => { p.classList.toggle('is-on', k === i); p.classList.toggle('is-was', k === at); p.classList.toggle('is-off', k !== i); });
    at = i;
  };
  const stop = () => { clearInterval(tour); tour = 0; };
  show(0);
  if (!calm.matches) tour = setInterval(() => { if (document.hidden) return; turns++; show(turns % names.length); if (turns === names.length) stop(); }, 2400);
  names.forEach((a, i) => {
    a.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') { stop(); show(i); } });
    a.addEventListener('focus', () => { stop(); show(i); });
  });
  top.addEventListener('pointerdown', stop);
})();
