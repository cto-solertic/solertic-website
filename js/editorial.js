// Editorial route (studio.html). Every effect reads one smoothed scroll value
// (a critically damped spring toward the real scroll), so wheel steps glide.
// Layout is measured on load and resize only; a frame is arithmetic plus
// transforms. Under reduced motion nothing here runs and the CSS lays every
// section out still.
(() => {
  const html = document.documentElement;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  html.classList.add('ed-live');

  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const clamp01 = v => Math.min(1, Math.max(0, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const inOut = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  const out = t => 1 - Math.pow(1 - t, 3);

  // --- Words that darken as you read ------------------------------------------
  // Text nodes are split into one span per word; elements (the <sup> numbers)
  // are kept whole and darken with the word before them.
  for (const el of $$('[data-scrub]')) {
    const nodes = [...el.childNodes];
    el.textContent = '';
    for (const n of nodes) {
      if (n.nodeType === 3) {
        for (const part of n.textContent.split(/(\s+)/)) {
          if (!part) continue;
          if (/^\s+$/.test(part)) el.append(part);
          else { const w = document.createElement('span'); w.className = 'w'; w.textContent = part; el.append(w); }
        }
      } else { n.classList?.add('w'); el.append(n); }
    }
  }

  // --- Elements --------------------------------------------------------------------
  const mark = $('.ed-mark'), nav = $('.ed-nav');
  const hero = $('.ed-hero'), frame = $('.ed-hero__frame');
  const scrubs = $$('[data-scrub]').map(el => ({ el, words: $$('.w', el), last: [] }));
  const works = $$('.ed-work').map(el => ({ el, title: $('.ed-work__title', el), name: $('.ed-work__name', el), brs: $$('.ed-br', el), img: $('.ed-work__img', el), pic: $('.ed-work__img img', el) }));
  const gallery = $('.ed-gallery');
  const items = $$('.ed-gallery__items li').map(el => {
    const d = parseFloat(el.style.getPropertyValue('--d')) || 1;
    if (d < 0.75) el.dataset.deep = '';
    if (d >= 1.1) el.dataset.near = '';
    return { el, d, y: parseFloat(el.style.getPropertyValue('--y')) / 100 || 0 };
  });
  const process = $('.ed-process');
  const words = $$('.ed-process__track span');
  const track = $('.ed-process__track'), count = $('.ed-process__count b'), bg = $('.ed-process__bg');
  const steps = $$('.ed-process__steps li');
  const capsImg = $('[data-reveal]');
  const footMark = $('.ed-footer__mark');
  const pill = $('.ed-pill'), pillLabel = $('.ed-pill__label'), pillNext = $('.ed-pill__next');
  const places = $$('[data-pill]');
  const toned = $$('[data-tone]');

  // --- Measure ---------------------------------------------------------------------
  let vh = innerHeight, vw = innerWidth, L = {};
  const docTop = el => el.getBoundingClientRect().top + scrollY;
  function measure() {
    vh = innerHeight; vw = innerWidth;
    const css = getComputedStyle(html);
    const edge = parseFloat(getComputedStyle(mark).left) || 0;
    const bigW = mark.offsetWidth, bigH = bigW * 719 / 3279;
    const pad = parseFloat(getComputedStyle(mark).top) || 0;
    const headH = parseFloat(css.getPropertyValue('--ed-head-h')) || 72;
    const smallW = Math.min(140, Math.max(112, vw * 0.09));
    L.mark = { s: smallW / bigW, y0: 0, y1: (headH - bigH * smallW / bigW) / 2 - pad };
    L.hero = { len: Math.max(1, hero.offsetHeight - vh), band: bigH + 2 * pad, edge, r: Math.min(18, Math.max(10, vw * 0.012)) };

    for (const s of scrubs) { s.top = docTop(s.el); s.h = s.el.offsetHeight; }
    for (const w of works) {
      w.top = docTop(w.title); w.h = w.title.offsetHeight;
      const tr = w.title.getBoundingClientRect(), nr = w.name.getBoundingClientRect();
      const pad = parseFloat(getComputedStyle(w.name).paddingLeft) || 0;
      const bw = w.brs[0].getBoundingClientRect().width;
      w.closeL = (nr.left - tr.left) + pad * 0.35 - bw;
      w.closeR = (nr.right - tr.left) - pad * 0.35 - (tr.width - bw);
      w.imgTop = docTop(w.img); w.imgH = w.img.offsetHeight;
    }
    if (gallery) {
      L.gal = { top: docTop(gallery), len: Math.max(1, gallery.offsetHeight - vh) };
      for (const it of items) { it.h = it.el.offsetHeight; it.base = vh * (0.95 + it.y); }
    }
    if (process) {
      L.pro = { top: docTop(process), len: Math.max(1, process.offsetHeight - vh) };
      L.offs = words.map(w => w.offsetLeft);
    }
    if (capsImg) L.caps = { top: docTop(capsImg) };
    if (footMark) L.foot = { top: docTop(footMark), h: footMark.offsetHeight };
    L.tones = toned.map(el => ({ top: docTop(el), bottom: docTop(el) + el.offsetHeight, dark: el.dataset.tone === 'dark' }));
    L.places = places.map(el => ({ el, top: docTop(el), label: el.dataset.pill }));
    L.footTop = docTop($('.ed-footer'));
  }

  // --- One frame -------------------------------------------------------------------
  const set = (el, prop, v) => { if (el._c?.[prop] !== v) { (el._c ||= {})[prop] = v; el.style.setProperty(prop, v); } };
  let place = -1, dark = null;

  function draw(y) {
    // Hero: the image grows to the full screen while the wordmark shrinks into the header.
    const e = inOut(clamp01(y / (L.hero.len * 0.85)));
    const k = 1 - e;
    mark.style.transform = `translate3d(0, ${lerp(L.mark.y0, L.mark.y1, e).toFixed(2)}px, 0) scale(${lerp(1, L.mark.s, e).toFixed(4)})`;
    set(frame, '--ct', `${(L.hero.band * k).toFixed(1)}px`);
    set(frame, '--cs', `${(L.hero.edge * k).toFixed(1)}px`);
    set(frame, '--cb', `${(L.hero.edge * k).toFixed(1)}px`);
    set(frame, '--cr', `${(L.hero.r * k).toFixed(1)}px`);
    set(frame, '--hs', lerp(1.08, 1, e).toFixed(4));
    // The nav waits until the wordmark has left its corner.
    const navO = clamp01((e - 0.55) / 0.3);
    nav.style.opacity = navO.toFixed(3);
    nav.style.transform = `translate3d(0, ${((1 - navO) * -6).toFixed(1)}px, 0)`;
    nav.style.visibility = navO > 0 ? '' : 'hidden';

    // Statements: words darken one after another as the block passes up the screen.
    for (const s of scrubs) {
      const top = s.top - y;
      const p = (vh * 0.88 - top) / (s.h + vh * 0.38);
      const n = s.words.length;
      for (let i = 0; i < n; i++) {
        const o = (0.16 + 0.84 * clamp01(p * n * 1.08 - i)).toFixed(2);
        if (s.last[i] !== o) { s.last[i] = o; s.words[i].style.setProperty('--o', o); }
      }
    }

    // Services: the brackets close in on the title as it nears the middle.
    for (const w of works) {
      const cy = w.top - y + w.h / 2;
      const c = out(1 - clamp01(Math.abs(cy - vh * 0.4) / (vh * 0.55)));
      w.brs[0].style.transform = `translate3d(${(w.closeL * c).toFixed(1)}px,0,0)`;
      w.brs[1].style.transform = `translate3d(${(w.closeR * c).toFixed(1)}px,0,0)`;
      const p = clamp01((vh - (w.imgTop - y)) / (vh + w.imgH));
      set(w.pic, '--py', `${lerp(-13.8, 0, p).toFixed(2)}%`);
    }

    // Gallery: pieces drift up past the title, the nearer ones faster.
    if (L.gal) {
      const p = clamp01((y - L.gal.top) / L.gal.len);
      for (const it of items) {
        const travel = p * Math.max(it.d * vh * 3.1, it.base + it.h + 40);
        it.el.style.transform = `translate3d(0, ${(it.base - travel).toFixed(1)}px, 0)`;
      }
    }

    // Process: one line of words slides left, a step at a time, resting on each.
    if (L.pro && words.length) {
      const p = clamp01((y - L.pro.top) / L.pro.len);
      const raw = p * (words.length - 1);
      const i = Math.min(words.length - 2, Math.floor(raw));
      const f = i + inOut(clamp01(raw - i));
      track.style.transform = `translate3d(${-lerp(L.offs[i], L.offs[i + 1], f - i).toFixed(1)}px,0,0)`;
      words.forEach((w, j) => set(w, '--o', (1 - 0.72 * clamp01(Math.abs(j - f))).toFixed(2)));
      const on = Math.round(f);
      steps.forEach((s, j) => s.classList.toggle('is-on', j === on));
      if (count.textContent !== String(on + 1)) count.textContent = on + 1;
      set(bg, '--bs', lerp(1.5, 1.32, p).toFixed(4));
    }

    // The wide image opens from the middle as it comes up.
    if (L.caps) {
      const p = out(clamp01((vh - (L.caps.top - y)) / (vh * 0.85)));
      set(capsImg, '--ri', `${lerp(12, 0, p).toFixed(2)}%`);
      set(capsImg, '--rs', lerp(1.14, 1, p).toFixed(4));
    }

    // The footer wordmark rises out of its band.
    if (L.foot) {
      const p = out(clamp01((vh - (L.foot.top - y)) / L.foot.h));
      set(footMark, '--fy', `${lerp(45, 0, p).toFixed(2)}%`);
    }
  }

  // Header colour and the pill follow the real scroll, not the smoothed one.
  function chrome(y) {
    const probe = y + 36;
    const t = L.tones.findLast(t => probe >= t.top && probe < t.bottom);
    const isDark = !!t?.dark;
    if (isDark !== dark) { html.classList.toggle('tone-dark', isDark); dark = isDark; }

    let idx = 0;
    for (let i = 0; i < L.places.length; i++) if (L.places[i].top - y <= vh * 0.5) idx = i;
    if (idx !== place) {
      place = idx;
      const label = L.places[idx].label;
      pillLabel.classList.add('is-swapping');
      clearTimeout(pillLabel._t);
      pillLabel._t = setTimeout(() => { pillLabel.textContent = label; pillLabel.classList.remove('is-swapping'); }, 150);
    }
    const show = y > L.hero.len * 0.7 && y + vh * 0.85 < L.footTop;
    pill.classList.toggle('is-on', show);
  }

  pillNext.addEventListener('click', () => {
    const next = L.places.find(p => p.top > scrollY + 8);
    if (next) scrollTo({ top: next.top, behavior: 'smooth' });
  });

  // --- Smoothed scroll ---------------------------------------------------------------
  const SMOOTH = 0.14;
  let sy = scrollY, sv = 0, last = 0, running = false;
  function tick(now) {
    const dt = Math.min(0.05, Math.max(0.001, (now - last) / 1000 || 0.016));
    last = now;
    const target = scrollY;
    if (Math.abs(target - sy) > vh * 1.5) { sy = target - Math.sign(target - sy) * vh * 1.5; sv = 0; }
    const omega = 2 / SMOOTH, x = omega * dt, decay = 1 / (1 + x + 0.48 * x * x + 0.235 * x * x * x);
    const change = sy - target, temp = (sv + omega * change) * dt;
    sv = (sv - omega * temp) * decay;
    sy = target + (change + temp) * decay;
    if (Math.abs(sy - target) < 0.05 && Math.abs(sv) < 0.5) { sy = target; sv = 0; }
    draw(sy);
    chrome(target);
    running = sy !== target;
    if (running) requestAnimationFrame(tick);
  }
  const request = () => { if (!running) { running = true; last = performance.now(); requestAnimationFrame(tick); } };
  const remeasure = () => { measure(); sy = scrollY; sv = 0; draw(sy); chrome(scrollY); };

  remeasure();
  addEventListener('scroll', request, { passive: true });
  addEventListener('resize', remeasure);
  new ResizeObserver(remeasure).observe(document.body);
  document.fonts?.ready.then(remeasure);
  addEventListener('load', remeasure);
})();
