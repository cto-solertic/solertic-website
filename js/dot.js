// The dot route: one orange square that travels the page.
//
// Every [data-dot] element is a stop. Each stop has a scroll position (`at`)
// where the dot sits on it exactly, and the rectangle it occupies on screen
// at that moment (`rest`). Between two stops the dot moves from one rest to
// the next, so it never chases elements that are scrolling away: it waits on
// screen, then drops into the next title as that title arrives.
// All measuring happens on load and resize; a scroll frame is pure arithmetic.
(() => {
  const html = document.documentElement;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return; // the static stops stay drawn

  html.classList.add('dot-live');
  const header = document.querySelector('.site-header');
  const dot = document.createElement('div');
  dot.className = 'dot';
  dot.setAttribute('aria-hidden', 'true');
  document.body.append(dot);
  dot.stops = () => stops.map(s => ({ kind: s.kind, at: s.at })); // for checking stops in devtools

  // --- Geometry of the wordmark's dot (img/brand.svg) ------------------------
  const VB = { x: 0, y: 14, w: 3310 };
  const MARK_DOT = { x: 2639.4, y: 19.4, size: 145.3 };
  const wordmarkDot = (r, top = r.top) => {
    const k = r.width / VB.w, s = MARK_DOT.size * k;
    return { x: r.left + (MARK_DOT.x - VB.x) * k, y: top + (MARK_DOT.y - VB.y) * k, w: s, h: s, r: s * 0.14 };
  };

  // --- Easing ------------------------------------------------------------------
  const bezier = (x1, y1, x2, y2) => t => {
    // Solve x(u) = t by Newton, then return y(u).
    const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx;
    const cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
    let u = t;
    for (let i = 0; i < 8; i++) {
      const x = ((ax * u + bx) * u + cx) * u - t;
      const d = (3 * ax * u + 2 * bx) * u + cx;
      if (Math.abs(x) < 1e-5 || !d) break;
      u -= x / d;
    }
    u = Math.min(1, Math.max(0, u));
    return ((ay * u + by) * u + cy) * u;
  };
  const EASE_OUT = 'cubic-bezier(0.23, 1, 0.32, 1)';     // entering: fast start
  const EASE_MOVE = 'cubic-bezier(0.77, 0, 0.175, 1)';   // moving on screen
  const easeOut = bezier(0.23, 1, 0.32, 1);
  const easeMove = bezier(0.65, 0, 0.35, 1);             // a softer in-out for scroll, so it never lurches
  const easeIntro = bezier(0.77, 0, 0.175, 1);
  const clamp01 = v => Math.min(1, Math.max(0, v));
  const lerp = (a, b, t) => a + (b - a) * t;

  const paint = rc => {
    dot.style.transform = `translate3d(${rc.x.toFixed(2)}px, ${rc.y.toFixed(2)}px, 0)`;
    dot.style.width = `${Math.max(0, rc.w).toFixed(2)}px`;
    dot.style.height = `${Math.max(0, rc.h).toFixed(2)}px`;
    dot.style.borderRadius = `${Math.max(0, rc.r).toFixed(2)}px`;
  };

  // --- Measure the stops --------------------------------------------------------
  let stops = [];
  const pin = document.querySelector('[data-dot-pin]');
  const steps = [...document.querySelectorAll('.dot-step')];

  const radiusOf = (el, w, h) => {
    const v = getComputedStyle(el).borderTopLeftRadius;
    return v.endsWith('%') ? (parseFloat(v) / 100) * Math.min(w, h) : parseFloat(v) || 0;
  };

  function measure() {
    const y0 = scrollY, vh = innerHeight, H = header.offsetHeight;
    const maxScroll = Math.max(0, html.scrollHeight - vh);
    const docTop = el => el.getBoundingClientRect().top + y0;
    const frame = pin?.querySelector('.dot-pin__frame');
    const pinned = !!frame && getComputedStyle(frame).position === 'sticky';
    const pinStartAt = pin ? docTop(pin) - H : 0;
    const stepLen = pinned ? (pin.offsetHeight - frame.offsetHeight) / 4.5 : 0;
    pinStart = pinned ? pinStartAt : 0; pinEnd = pinned ? pinStartAt + (pin.offsetHeight - frame.offsetHeight) : 0;
    let stepIndex = 0;

    stops = [...document.querySelectorAll('[data-dot]')].map(el => {
      const kind = el.dataset.dot;
      const r = el.getBoundingClientRect();
      const inPin = pinned && frame.contains(el);
      let at;
      if (kind === 'hero') at = 0;
      else if (kind === 'logo') at = maxScroll;
      else if (kind === 'step') at = inPin ? pinStartAt + ++stepIndex * stepLen : docTop(el) - vh * 0.45;
      else if (inPin) at = pinStartAt;
      else at = docTop(el.closest('.screen, section')) - H;

      // Where the stop sits on screen when scrollY === at.
      const top = inPin ? H + (r.top - frame.getBoundingClientRect().top) : r.top + y0 - at;
      let rest;
      if (kind === 'logo') rest = wordmarkDot(el.querySelector('svg').getBoundingClientRect(), el.querySelector('svg').getBoundingClientRect().top + y0 - at);
      else rest = { x: r.left, y: top, w: r.width, h: r.height, r: kind === 'full' ? 0 : radiusOf(el, r.width, r.height) };
      return { el, kind, at, rest, pinned: inPin, card: el.closest('.dot-step') };
    });

    // Keep the stops in order and inside the page's scroll range.
    for (let i = 1; i < stops.length; i++) stops[i].at = Math.max(stops[i].at, stops[i - 1].at + 1);
    stops[stops.length - 1].at = Math.max(stops[stops.length - 1].at, maxScroll);
    for (let i = stops.length - 2; i >= 0; i--) stops[i].at = Math.min(stops[i].at, stops[i + 1].at - 1);
  }

  // --- One frame ----------------------------------------------------------------
  // Why it doesn't feel mechanical:
  //  1. It follows a smoothed scroll value (a critically damped spring), so wheel
  //     steps glide and a fast flick carries a little momentum. Content it rests
  //     on is compensated exactly, so it never drifts off a title.
  //  2. Position and size don't move in lockstep: shrinking, the size leads and
  //     the dot then travels; growing, it travels first and then opens up.
  //  3. x and y use different curves, so it travels on a soft arc and drops into
  //     the next title instead of sliding along a ruler line.
  //  4. While small it stretches a touch along its direction of travel.
  const easeX = bezier(0.3, 0, 0.15, 1);    // sideways: early, settles long
  const easeY = bezier(0.6, 0, 0.25, 1);    // down: a beat later, lands softly
  const easeSize = bezier(0.45, 0, 0.2, 1);
  const window01 = (t, a, b) => clamp01((t - a) / (b - a));

  function travel(from, to, t) {
    const growing = to.w * to.h > from.w * from.h;
    const ts = easeSize(growing ? window01(t, 0.18, 1) : window01(t, 0, 0.72));
    const tx = easeX(growing ? window01(t, 0, 0.85) : window01(t, 0.08, 1));
    const ty = easeY(growing ? window01(t, 0, 0.85) : window01(t, 0.08, 1));
    const w = lerp(from.w, to.w, ts), h = lerp(from.h, to.h, ts);
    // Move the centre, so changing size never pushes the dot sideways.
    const cx = lerp(from.x + from.w / 2, to.x + to.w / 2, tx);
    const cy = lerp(from.y + from.h / 2, to.y + to.h / 2, ty);
    return { x: cx - w / 2, y: cy - h / 2, w, h, r: lerp(from.r, to.r, ts) };
  }

  // How each move between two stops is paced (share of the scroll between them):
  //   from the hero: no wait, done in the first 60%
  //   between process steps: rest on a step for 20%, then hop
  //   anything else: ride with the title for a short moment, then go
  function rectAt(y) {
    const first = stops[0], last = stops[stops.length - 1];
    const follow = (s, d) => s.pinned ? s.rest : { ...s.rest, y: s.rest.y - d };
    if (y <= first.at) return { rc: follow(first, y - first.at), near: 0, k: first.pinned ? 1 : 0 };
    if (y >= last.at) return { rc: follow(last, y - last.at), near: stops.length - 1, k: last.pinned ? 1 : 0 };

    let i = 0;
    while (y >= stops[i + 1].at) i++;
    const a = stops[i], b = stops[i + 1];
    const len = b.at - a.at, d = y - a.at;

    let hold, span = 1;
    if (a.kind === 'hero') { hold = 0; span = 0.6; }
    else if (b.kind === 'step') hold = len * 0.2;
    else hold = Math.min(innerHeight * 0.06, len * 0.1);

    const ka = a.pinned ? 1 : 0, kb = b.pinned ? 1 : 0;
    if (d <= hold) return { rc: follow(a, d), near: i, k: ka };
    const t = clamp01((d - hold) / ((len - hold) * span));
    return { rc: travel(follow(a, hold), b.rest, t), near: t < 0.5 ? i : i + 1, k: lerp(ka, kb, t) };
  }

  // Smoothed scroll: a critically damped spring toward the real scroll position.
  const SMOOTH = 0.16; // seconds to (nearly) catch up
  let sy = 0, sv = 0, last = 0, running = false;
  let pinStart = 0, pinEnd = 0;
  const frameTop = y => -(y - Math.min(Math.max(y, pinStart), pinEnd)); // the pinned frame's offset

  let activeCard = null, isAbove = null, prev = null, vel = { x: 0, y: 0 };
  function render(now = performance.now()) {
    const dt = Math.min(0.05, Math.max(0.001, (now - last) / 1000 || 0.016));
    last = now;
    const target = scrollY;
    // A long jump (a nav link, the scrollbar) shouldn't sweep the dot past every
    // stop on the way: close the gap to one screen, then glide the rest.
    const far = innerHeight;
    if (Math.abs(target - sy) > far) { sy = target - Math.sign(target - sy) * far; sv = Math.sign(sv) * Math.min(Math.abs(sv), far * 4); }
    const omega = 2 / SMOOTH, x = omega * dt, decay = 1 / (1 + x + 0.48 * x * x + 0.235 * x * x * x);
    const change = sy - target, temp = (sv + omega * change) * dt;
    sv = (sv - omega * temp) * decay;
    sy = target + (change + temp) * decay;
    if (Math.abs(sy - target) < 0.05 && Math.abs(sv) < 0.5) { sy = target; sv = 0; }

    // Where things were drawn at the smoothed scroll, moved to where the page really is.
    const at = rectAt(sy), near = at.near, k = at.k;
    const rc = { ...at.rc }; // a copy: stops' own rects are never touched

    // Stretch along the direction of travel. Measured against what the dot rides
    // on (the page, or the pinned frame), so plain scrolling doesn't count.
    const page = { x: rc.x + rc.w / 2, y: rc.y + rc.h / 2 + sy * (1 - k) };
    rc.y += lerp(sy - target, frameTop(target) - frameTop(sy), k);
    if (prev) {
      const f = 1 - Math.exp(-dt / 0.06);
      vel.x += ((page.x - prev.x) / dt - vel.x) * f;
      vel.y += ((page.y - prev.y) / dt - vel.y) * f;
    }
    prev = page;
    const small = rc.w < 160 && rc.h < 160;
    const speed = Math.hypot(vel.x, vel.y);
    if (small && speed > 40) {
      const e = Math.min(0.22, speed / 9000);
      const fx = 1 + e * Math.abs(vel.x) / speed, fy = 1 + e * Math.abs(vel.y) / speed;
      const n = Math.sqrt(fx * fy), w = rc.w * fx / n, h = rc.h * fy / n;
      rc.x -= (w - rc.w) / 2; rc.y -= (h - rc.h) / 2; rc.w = w; rc.h = h;
    }
    paint(rc);

    // Small, it travels over everything (images included); once it grows into a
    // panel it goes behind the content it holds. The header always stays on top.
    if (small !== isAbove) { dot.style.zIndex = small ? 2 : ''; isAbove = small; }
    const card = stops[near]?.kind === 'step' ? stops[near].card : null;
    if (card !== activeCard) {
      activeCard?.classList.remove('is-active');
      card?.classList.add('is-active');
      pin?.classList.toggle('is-stepping', !!card);
      activeCard = card;
    }
    return sy !== target || speed > 1;
  }

  const tick = now => { running = render(now); if (running) requestAnimationFrame(tick); };
  const request = () => { if (!running) { running = true; last = performance.now(); requestAnimationFrame(tick); } };
  const remeasure = () => { measure(); sy = scrollY; sv = 0; prev = null; render(); };

  function startEngine() {
    sy = scrollY;
    remeasure();
    addEventListener('scroll', request, { passive: true });
    addEventListener('resize', remeasure);
    new ResizeObserver(remeasure).observe(document.body);
    document.fonts?.ready.then(remeasure);
  }

  // --- Intro ----------------------------------------------------------------------
  // 0ms      the wordmark drops in on black, full width (700ms, ease-out)
  // 850ms    together: the wordmark flies to the header and turns ink, the dot
  //          lifts off the i and grows into the hero, the black fades,
  //          the nav arrives in a short wave (900ms, in-out)
  // ~1800ms  the header logo gets its own dot back; scrolling unlocks
  // Any click, key, wheel or touch skips straight to the end.
  async function playIntro() {
    const intro = document.querySelector('.intro');
    const mark = intro.querySelector('.intro__mark');
    const ground = intro.querySelector('.intro__ground');
    const logo = header.querySelector('.logo');
    const navItems = [...header.querySelectorAll('.nav a, .menu-button')].filter(el => el.offsetParent);
    const cue = document.querySelector('.scroll-cue');
    const anims = [];
    let skipped = false, tweenFrame = 0, done = false;

    scrollTo(0, 0);
    logo.classList.add('logo--dotless');
    dot.style.zIndex = 60;
    paint({ x: 0, y: 0, w: 0, h: 0, r: 0 });

    const finish = () => {
      if (done) return;
      done = true;
      cancelAnimationFrame(tweenFrame);
      html.classList.remove('intro-on');
      anims.forEach(a => a.cancel());
      intro.remove();
      dot.style.zIndex = '';
      try { sessionStorage.setItem('solertic-intro', '1'); } catch (e) {}
      ['pointerdown', 'keydown', 'wheel', 'touchstart'].forEach(t => removeEventListener(t, skip));
      startEngine();
      requestAnimationFrame(() => logo.classList.remove('logo--dotless'));
      if (!skipped) cue?.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 400, easing: 'ease' });
    };
    const skip = () => { skipped = true; finish(); };
    ['pointerdown', 'keydown', 'wheel', 'touchstart'].forEach(t => addEventListener(t, skip, { passive: true }));

    // Beat 1: the drop.
    const box = mark.getBoundingClientRect();
    const top = Math.round((innerHeight - box.height) / 2);
    mark.style.top = `${top}px`;
    const drop = mark.animate(
      [{ transform: `translateY(${-(top + box.height + 40)}px)` }, { transform: 'none' }],
      { duration: 700, easing: EASE_OUT, fill: 'both' });
    anims.push(drop);
    await drop.finished.catch(() => {});
    if (skipped) return;
    await new Promise(r => setTimeout(r, 150));
    if (skipped) return;

    // Beat 2: everything together.
    measure();
    const big = mark.getBoundingClientRect();
    const target = logo.querySelector('svg').getBoundingClientRect();
    const from = wordmarkDot(big);
    const to = stops[0].rest;
    const D = 900;

    mark.style.setProperty('--logo-dot', 'transparent');
    paint(from);
    anims.push(mark.animate(
      [{ transform: 'none', color: '#ffffff' },
       { transform: `translate(${target.left - big.left}px, ${target.top - big.top}px) scale(${target.width / big.width})`, color: '#121211' }],
      { duration: D, easing: EASE_MOVE, fill: 'forwards' }));
    anims.push(ground.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 600, delay: 150, easing: 'ease', fill: 'forwards' }));
    // The nav arrives as a wave: gaps shrink as it goes (lead first, then support).
    const gaps = [0, 70, 125, 170, 205, 230];
    navItems.forEach((el, i) => anims.push(el.animate(
      [{ opacity: 0, transform: 'translateY(-8px)' }, { opacity: 1, transform: 'none' }],
      { duration: 520, delay: 300 + (gaps[i] ?? 230), easing: EASE_OUT, fill: 'both' })));

    const t0 = performance.now();
    await new Promise(resolve => {
      const step = now => {
        if (skipped) return resolve();
        const t = clamp01((now - t0) / D);
        paint(travel(from, to, easeIntro(t)));
        if (t < 1) tweenFrame = requestAnimationFrame(step); else resolve();
      };
      tweenFrame = requestAnimationFrame(step);
    });
    if (skipped) return;
    await Promise.all(anims.map(a => a.finished.catch(() => {})));
    finish();
  }

  if (html.classList.contains('intro-on')) playIntro();
  else startEngine();
})();
