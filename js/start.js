// Popular Starting Points (homepage): one side at a time, three packages, one of them open with its details.
// The two buttons choose the side. A package opens when it is pressed, or when a mouse rests on it. Without this
// script both sides are there, and every package is open.
(() => {
  const sec = document.querySelector('.mx-start');
  if (!sec) return;
  const sides = [...sec.querySelectorAll('.mx-start__sides button')], lists = [...sec.querySelectorAll('.mx-start__list')];
  const open = row => {
    if (row.classList.contains('is-open')) return;
    for (const r of row.parentElement.children) {
      r.classList.toggle('is-open', r === row);
      r.querySelector('.mx-price__head').setAttribute('aria-expanded', String(r === row));
      r.querySelector('.mx-price__more').inert = r !== row;
    }
  };
  const show = side => {
    for (const b of sides) b.setAttribute('aria-pressed', String(b.dataset.side === side));
    for (const l of lists) l.hidden = l.dataset.side !== side;
  };
  sec.classList.add('is-live');
  for (const l of lists) open(l.children[0]);
  show('business');
  for (const b of sides) b.addEventListener('click', () => { sec.classList.add('is-changed'); show(b.dataset.side); });
  for (const row of sec.querySelectorAll('.mx-price')) {
    row.querySelector('.mx-price__head').addEventListener('click', () => open(row));
    // A short wait, so that passing over the rows on the way to something else opens nothing.
    let wait = 0;
    row.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') wait = setTimeout(open, 90, row); });
    row.addEventListener('pointerleave', () => clearTimeout(wait));
  }
  // The first drawing waits until it can be seen.
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { sec.classList.add('is-seen'); io.disconnect(); } }, { threshold: 0.4 });
    io.observe(sec);
  } else sec.classList.add('is-seen');
})();
