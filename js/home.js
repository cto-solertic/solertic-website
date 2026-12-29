// The homepage's own movement. It needs html.mo and js/motion.js (window.MO); without them the page stands
// still and complete.
//   - .hm-win       the dot on the big i opens until the work fills the screen, then projects take turns
//   - .svc          What We Do: four scenes that show each service, changing as the section is scrolled
//   - .hm-how       the line down the stairs fills
//   - .hm-tag       a label that follows the pointer over the work
//   - .hm-start     the switch between the two groups of packages (also without motion)
(() => {
  const html = document.documentElement;
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const live = !!window.MO;
  const clamp01 = v => Math.min(1, Math.max(0, v));
  const inOut = t => t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  const wait = ms => new Promise(r => setTimeout(r, ms));

  // --- Popular starting points: a switch ------------------------------------------------------
  const start = $('.hm-start'), groups = $$('.hm-start__group');
  if (start && groups.length === 2) {
    const tabs = document.createElement('div');
    tabs.className = 'hm-tabs'; tabs.setAttribute('role', 'group'); tabs.setAttribute('aria-label', 'Show starting points for');
    const pick = (n, move) => {
      groups.forEach((g, i) => { g.hidden = i !== n; });
      $$('button', tabs).forEach((b, i) => b.setAttribute('aria-pressed', String(i === n)));
      tabs.classList.toggle('is-b', n === 1);
      if (move && live) $$('.hm-pack', groups[n]).forEach((c, i) => c.animate([{ opacity: 0, transform: 'translateY(36px)' }, { opacity: 1, transform: 'none' }], { duration: 600, delay: i * 70, easing: 'cubic-bezier(0.23, 1, 0.32, 1)', fill: 'backwards' }));
    };
    groups.forEach((g, i) => {
      const b = document.createElement('button');
      b.type = 'button'; b.textContent = $('h3', g).textContent; b.addEventListener('click', () => pick(i, true)); tabs.append(b);
    });
    start.classList.add('has-tabs');
    $('.hm-start__groups').before(tabs);
    let side = null; try { side = localStorage.getItem('solertic-side'); } catch {}
    pick(side === 'development' ? 1 : 0);
  }
  if (!live) return;
  html.classList.add('hm-live');
  const { add, seen, top, paused } = window.MO;

  // --- Opening ---------------------------------------------------------------------------------
  const hero = $('.hm-hero'), stage = $('.hm-hero__stage'), win = $('.hm-win'), letter = $('.hm-i'), slides = $$('.hm-slide');
  let W, H, x, yy, size, from, run, full = false;
  add({
    measure() {
      const s = stage.getBoundingClientRect(), i = letter.getBoundingClientRect(), u = i.height / 695.8;
      W = s.width; H = s.height; x = i.left - s.left + 44.4 * u; yy = i.top - s.top; size = 145.3 * u;
      from = top(hero); run = Math.max(1, hero.offsetHeight - H - parseFloat(getComputedStyle(hero).paddingTop));
    },
    draw(y) {
      // Open by 62% of the way; the rest holds the full screen for the projects.
      const p = clamp01((y - from) / run / 0.62), k = 1 - inOut(p);
      win.classList.toggle('is-open', p > 0.004);
      full = p > 0.94;
      win.classList.toggle('is-full', full);
      win.inert = !full;
      if (p <= 0.004) return;
      win.style.clipPath = k < 0.0005 ? 'none' : `inset(${yy * k}px ${(W - x - size) * k}px ${(H - yy - size) * k}px ${x * k}px round ${size * 0.14 * k}px)`;
      win.style.setProperty('--tint', (1 - clamp01((p - 0.06) / 0.36)).toFixed(3));
      win.style.setProperty('--zoom', (1 + 0.18 * k).toFixed(4));
    },
  });
  let at = 0, since = 0, heroOn = true;
  seen(hero, on => { heroOn = on; });
  const next = () => {
    const a = slides[at], b = slides[at = (at + 1) % slides.length];
    const img = $('img', b); img.loading = 'eager';
    (img.decode ? img.decode().catch(() => {}) : Promise.resolve()).then(() => {
      slides.forEach(s => s.classList.remove('was-on', 'is-new'));
      a.classList.remove('is-on'); a.classList.add('was-on'); a.inert = true;
      b.inert = false; b.classList.add('is-on', 'is-new');
    });
  };
  slides.forEach((s, i) => { s.inert = i > 0; });
  setInterval(() => { if (!full || !heroOn || paused() || win.matches(':focus-within')) { since = 0; return; } if ((since += 200) >= 3000) { since = -1000; next(); } }, 200);

  // The two columns lean a little with the pointer.
  if (matchMedia('(hover: hover) and (pointer: fine)').matches) {
    const cols = $$('.hm-stream .stream__col'); let tx = 0, cx = 0, busy = false;
    const lean = () => { cx += (tx - cx) * 0.07; cols.forEach((c, i) => { c.style.translate = `${(cx * (i ? -14 : -30)).toFixed(1)}px 0`; }); if (Math.abs(tx - cx) > 0.002) requestAnimationFrame(lean); else busy = false; };
    $('.hm-sky').addEventListener('pointermove', e => { tx = e.clientX / innerWidth - 0.5; if (!busy) { busy = true; requestAnimationFrame(lean); } });
  }

  // --- What we do ---------------------------------------------------------------------------------
  // Each scene has a loop that runs while it is the one shown; `on()` says whether to go on.
  const svc = $('.svc'), items = $$('.svc__item'), wide = matchMedia('(min-width: 961px)');
  const active = new Map();   // item -> run number, so a scene left and entered again never runs twice
  const turn = (item, on) => {
    if (on === active.has(item)) return;
    if (!on) { active.delete(item); return; }
    const id = Symbol(); active.set(item, id);
    SCENES[items.indexOf(item)](item, () => active.get(item) === id);
  };
  const hold = async (ms, on) => { let t = 0; while (on() && t < ms) { await wait(60); if (!paused()) t += 60; } return on(); };

  const SCENES = [
    // Brand: a new pack every 0.75s, its colour beside it, another piece every third one.
    async (el, on) => {
      const packs = $$('.d-pack img', el), col = $('.d-pack__col', el), more = $$('.d-pack__more img', el), cols = col.dataset.cols.split(' ');
      [...packs, ...more].forEach(i => { i.loading = 'eager'; });
      for (let n = +el.dataset.n || 0; await hold(750, on);) {
        n++; el.dataset.n = n;
        packs.forEach((p, i) => p.classList.toggle('is-on', i === n % packs.length));
        col.style.background = cols[n % cols.length];
        if (n % 3 === 0) more.forEach((p, i) => p.classList.toggle('is-on', i === (n / 3) % more.length));
      }
    },
    // Websites: the code is typed, each line putting its part on the page; then the phone comes in.
    async (el, on) => {
      const lines = $$('.d-code pre span', el), site = $('.d-site--wide', el), phone = $('.d-site--phone', el);
      const part = s => $(s, site), EASE = 'cubic-bezier(0.23, 1, 0.32, 1)';
      const full = lines.map(l => l.dataset.t ??= l.textContent);
      const show = { 0: '.d-site__bar', 1: '.d-site__sky', 3: '.d-site__sky b', 6: '.d-site__sky em', 7: '.d-site__sky img' };
      const parts = Object.values(show).map(part);
      while (on()) {
        lines.forEach(l => { l.textContent = '\u00a0'; });
        parts.forEach(p => { p.style.opacity = 0; }); phone.style.opacity = 0;
        for (let i = 0; i < lines.length && on(); i++) {
          for (let c = 2; c <= full[i].length + 1 && on(); c += 2) { lines[i].textContent = full[i].slice(0, c); await hold(18, on); }
          lines[i].textContent = full[i];
          if (show[i]) { const p = part(show[i]); p.style.opacity = 1; p.animate([{ opacity: 0, transform: 'translateY(16%)' }, { opacity: 1, transform: 'none' }], { duration: 600, easing: EASE }); }
        }
        if (!on()) break;
        phone.style.opacity = 1;
        phone.animate([{ opacity: 0, transform: 'translateY(30%)' }, { opacity: 1, transform: 'none' }], { duration: 800, easing: EASE });
        if (!await hold(4200, on)) break;
      }
      lines.forEach((l, i) => { l.textContent = full[i]; }); parts.forEach(p => { p.style.opacity = ''; }); phone.style.opacity = '';
    },
    // Data: the bars grow, then change between time and price until someone chooses for themselves.
    async (el, on) => {
      const chart = $('.d-chart', el);
      chart.classList.remove('is-in'); await wait(250); chart.classList.add('is-in');
      while (await hold(3200, on) && !el.dataset.held) setChart(el, $('.d-tabs [aria-pressed="true"]', el).dataset.k === 't' ? 'p' : 't');
    },
    // AI: the Questions further down the page, asked and answered in turn.
    async (el, on) => {
      const log = $('.d-chat__log', el), box = $('.d-chat__in span', el), src = $('.d-src', el);
      const faqs = $$('.mx-faq').map(d => [$('summary', d).textContent.trim(), $('p', d).textContent.trim()]);
      const ask = box.dataset.t ??= box.textContent;
      const mk = (c, t) => { const p = document.createElement('p'); p.className = c; p.textContent = t; return p; };
      for (let n = +el.dataset.n || 2; on(); n++) {
        el.dataset.n = n + 1;
        const [q, a] = faqs[n % faqs.length];
        const old = $$('.d-q, .d-a', log); old.slice(0, Math.max(0, old.length - 4)).forEach(e => e.remove()); src.style.opacity = 0;
        for (let c = 1; c <= q.length && on(); c += 2) { box.textContent = q.slice(0, c + 1); await hold(28, on); }
        await hold(350, on); box.textContent = ask;
        const Q = mk('d-q', q), A = mk('d-a is-busy', '');
        src.before(Q); Q.animate([{ opacity: 0, transform: 'translateY(40px) scale(0.96)' }, { opacity: 1, transform: 'none' }], { duration: 450, easing: 'cubic-bezier(0.23, 1, 0.32, 1)' });
        A.append(...[0, 1, 2].map(() => document.createElement('i')));
        if (!await hold(300, on)) break;
        src.before(A); if (!await hold(900, on)) break;
        A.className = 'd-a';
        const ws = a.split(' ').map(t => { const w = document.createElement('span'); w.className = 'w'; w.textContent = t; return w; });
        A.replaceChildren(...ws.flatMap((w, i) => i ? [' ', w] : [w]));
        for (const w of ws) { w.classList.add('on'); if (!await hold(40, on)) break; }
        src.style.opacity = 1;
        if (!await hold(3400, on)) break;
      }
      $$('.d-a .w', log).forEach(w => w.classList.add('on')); src.style.opacity = 1;
    },
  ];
  const setChart = (el, k) => {
    $$('.d-tabs button', el).forEach(b => b.setAttribute('aria-pressed', String(b.dataset.k === k)));
    $$('li', el).forEach(li => { li.style.setProperty('--v', li.dataset[k]); $('b', li).textContent = li.dataset[`${k}l`]; });
  };
  $$('.d-tabs button', svc).forEach(b => b.addEventListener('click', () => { const el = b.closest('.svc__item'); el.dataset.held = 1; setChart(el, b.dataset.k); }));

  let now = -1, svcTop = 0, svcRun = 1, svcOn = false;
  add({
    measure() { svcTop = top(svc) - parseFloat(getComputedStyle(html).getPropertyValue('--ed-head-h')); svcRun = Math.max(1, svc.offsetHeight - innerHeight); },
    draw(y) {
      if (!wide.matches) return;
      const p = clamp01((y - svcTop) / svcRun) * items.length, i = Math.min(items.length - 1, Math.floor(p));
      items.forEach((el, n) => $('.svc__text', el).style.setProperty('--p', clamp01(p - n).toFixed(4)));
      if (i !== now) { now = i; items.forEach((el, n) => { el.classList.toggle('is-now', n === i); el.classList.toggle('is-past', n < i); }); play(); }
    },
  });
  function play() { if (wide.matches) items.forEach((el, n) => turn(el, svcOn && n === now)); }
  seen(svc, on => { svcOn = on; play(); });
  items.forEach((el, n) => {
    seen($('.svc__scene', el), on => { if (!wide.matches) turn(el, on); }, '-15% 0px');
    $('.svc__text', el).addEventListener('click', () => { if (wide.matches) scrollTo({ top: svcTop + svcRun * (n + 0.12) / items.length, behavior: 'smooth' }); });
  });

  // --- How we work: the line runs along a step, then down to the next -----------------------------
  const steps = $$('.hm-how__steps li'), list = $('.hm-how__steps');
  let a = 0, h = 1;
  add({
    measure() { a = top(list); h = list.offsetHeight; },
    draw(y) {
      if (!wide.matches) { steps.forEach(li => li.style.setProperty('--p', clamp01((y + innerHeight * 0.85 - top(li)) / (innerHeight * 0.3)).toFixed(3))); return; }
      const p = clamp01((y + innerHeight * 0.78 - a) / (h * 0.55 + innerHeight * 0.3)) * steps.length * 1.02;
      steps.forEach((li, n) => { li.style.setProperty('--p', clamp01((p - n) / 0.75).toFixed(3)); steps[n + 1]?.style.setProperty('--q', clamp01((p - n - 0.75) / 0.25).toFixed(3)); });
    },
  });

  // --- A label by the pointer over the work ----------------------------------------------------------
  if (matchMedia('(hover: hover) and (pointer: fine)').matches) {
    const tag = document.createElement('div');
    tag.className = 'hm-tag'; tag.textContent = 'See the project'; tag.setAttribute('aria-hidden', 'true'); document.body.append(tag);
    let tx = 0, ty = 0, cx = 0, cy = 0, busy = false;
    const go = () => { cx += (tx - cx) * 0.2; cy += (ty - cy) * 0.2; tag.style.transform = `translate(${cx.toFixed(1)}px, ${cy.toFixed(1)}px)`; if (Math.abs(tx - cx) + Math.abs(ty - cy) > 0.3) requestAnimationFrame(go); else busy = false; };
    const works = $('.hm-works');
    works.addEventListener('pointermove', e => {
      const over = !!e.target.closest('.hm-works__pic');
      tx = e.clientX + 16; ty = e.clientY + 16;
      if (over && !tag.classList.contains('is-on')) { cx = tx; cy = ty; }
      tag.classList.toggle('is-on', over);
      if (!busy) { busy = true; requestAnimationFrame(go); }
    });
    works.addEventListener('pointerleave', () => tag.classList.remove('is-on'));
    addEventListener('scroll', () => tag.classList.remove('is-on'), { passive: true });
  }
})();
