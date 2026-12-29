// Direction 1, Big Letters. On wide screens with motion, scrolling down moves the panels sideways; each letter
// drifts a little slower than its panel, the bar of the t draws itself, and at the end the dot of the i opens.
(() => {
  const html = document.documentElement, $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const rail = $('.rail'), track = $('.rail__track'), panels = $$('.pn'), links = $$('.spell a');
  const wide = matchMedia('(min-width: 901px) and (min-height: 560px)');
  const clamp = v => Math.min(1, Math.max(0, v)), io = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  const last = panels[panels.length - 1], pop = $('.pop'), i = $('.big--i'), tp = $('.pn--t'), steps = $$('.steps li'), foot = $('.foot');
  const SPEED = 1.5;   // sideways distance for each pixel scrolled
  let run1 = 0, on = false, dist = 0, hold = 0, x = 0, vw = 0, vh = 0, boxes = [], dot = null, run = false, top = 0;

  function measure() {
    on = html.classList.contains('mo') && wide.matches;
    html.classList.toggle('rail-on', on);
    vw = document.documentElement.clientWidth; vh = innerHeight;
    if (!on) { rail.style.height = track.style.transform = ''; $$('.pn .big, .tbox').forEach(b => b.style.transform = ''); mark(); return; }
    dist = track.scrollWidth - vw; hold = vh * 1.1; run1 = dist / SPEED;
    rail.style.height = `${run1 + hold + vh}px`;
    top = rail.getBoundingClientRect().top + scrollY;
    boxes = panels.map(p => ({ p, l: p.offsetLeft, w: p.offsetWidth, big: $('.tbox', p) || $('.big', p) }));
    // The dot of the i, in the last panel: 64.4 to 189.7 of 235 wide, at the top of a 695.8 tall letter.
    const h = i.getBoundingClientRect().height, u = h / 695.8;
    dot = { x: i.offsetLeft || parseFloat(getComputedStyle(i).left), y: parseFloat(getComputedStyle(i).top), s: 145.3 * u };
    dot.x += (2639.4 - 2595) * u;
    x = target(); paint();
  }
  const target = () => Math.max(0, scrollY - top);
  function paint() {
    const go = Math.min(x, run1) * SPEED, end = clamp((x - run1) / hold);
    track.style.transform = `translate3d(${-go.toFixed(1)}px,0,0)`;
    for (const b of boxes) {
      const k = (b.l - go) / vw;                       // 0 when the panel fills the screen from the left
      if (k > 1.2 || k < -b.w / vw - 0.2) continue;
      if (b.big && b.p !== last) b.big.style.transform = `translate3d(${(-k * vw * 0.07).toFixed(1)}px,0,0)`;
    }
    const t = boxes.find(b => b.p === tp), tk = clamp((go - t.l + vw * 0.75) / (t.w * 0.72));
    tp.style.setProperty('--bar', tk.toFixed(4));
    steps.forEach((s, n) => s.style.setProperty('--o', clamp(tk * 5.6 - n - 0.9).toFixed(3)));
    const e = io(clamp(end / 0.72)), L = (a, b) => a + (b - a) * e;
    pop.style.transform = `translate3d(${L(dot.x, 0).toFixed(1)}px,${L(dot.y, 0).toFixed(1)}px,0)`;
    pop.style.width = `${L(dot.s, vw + 1).toFixed(1)}px`; pop.style.height = `${L(dot.s, vh).toFixed(1)}px`;
    pop.style.borderRadius = `${L(dot.s * 0.14, 0).toFixed(1)}px`;
    last.style.setProperty('--end', clamp((end - 0.52) / 0.25).toFixed(3));
    mark();
  }
  let now = null;
  function mark() {
    let l = 's';
    const f = foot.getBoundingClientRect().top < vh * 0.6;
    if (f) l = 'c';
    else if (on) { for (const b of boxes) if (b.l - Math.min(x, run1) * SPEED <= vw * 0.5) l = b.p.id; }
    else for (const p of panels) if (p.getBoundingClientRect().top <= vh * 0.5) l = p.id;
    if (l !== now) { now = l; links.forEach(a => a.dataset.l === l ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current')); }
  }
  function tick() {
    const d = target() - x;
    x += d * 0.16;
    if (Math.abs(d) < 0.4) { x = target(); run = false; }
    paint();
    if (run) requestAnimationFrame(tick);
  }
  addEventListener('scroll', () => { if (!on) return mark(); if (!run) { run = true; requestAnimationFrame(tick); } }, { passive: true });

  // A letter in the menu, or a link to a panel, travels to it. So does the keyboard.
  const goTo = p => {
    if (!on) return false;
    const b = boxes.find(b => b.p === p); if (!b) return false;
    scrollTo({ top: top + (p === last ? run1 + hold : Math.min(b.l, dist) / SPEED), behavior: 'smooth' });
    return true;
  };
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href^="#"]'); if (!a) return;
    const p = document.getElementById(a.hash.slice(1));
    if (p && p.classList.contains('pn') && goTo(p)) e.preventDefault();
  });
  rail.addEventListener('focusin', e => {
    if (!on || !e.target.matches(':focus-visible')) return;
    $('.rail__stage').scrollLeft = 0;
    const p = e.target.closest('.pn'), r = e.target.getBoundingClientRect();
    if (p === last) return goTo(last);
    if (r.left < 0 || r.right > vw) scrollTo({ top: Math.max(top, top + x + (r.left - vw * 0.3) / SPEED), behavior: 'instant' });
  });

  // Work: the picture behind the o changes by itself, or follows the project under the pointer.
  const shots = $$('.shots img'), works = $$('.works a');
  let at = 0, held = false;
  const show = n => { shots[at].classList.remove('is-on'); at = n; shots[at].loading = 'eager'; shots[at].classList.add('is-on'); };
  works.forEach(a => { a.addEventListener('pointerenter', () => { held = true; show(+a.dataset.i); }); a.addEventListener('focus', () => show(+a.dataset.i)); a.addEventListener('pointerleave', () => { held = false; }); });
  if (html.classList.contains('mo')) setInterval(() => { if (!held && !document.hidden) show((at + 1) % shots.length); }, 2200);

  addEventListener('resize', measure); wide.addEventListener('change', measure);
  addEventListener('load', measure); document.fonts?.ready.then(measure);
  measure();
})();
