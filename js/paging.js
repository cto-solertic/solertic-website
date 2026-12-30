// One scroll, one screen: used by the homepage (js/mix.js), and About, the service pages and Work (js/page.js).
// SolerticPaging({ pages, vh, frame, end, stepOf }):
//   pages()   the places the scroll rests, in order: [{ y, sec }]
//   vh()      the height of the screen
//   frame(dt) draws the page where the scroll now is (called on every frame of a move)
//   end()     the move is over
//   free()    optional: the last page's place, when the page scrolls as usual below it (the list on Work)
//   stepOf(el) the step of a pinned section that holds an element: { sec, i }, or nothing
// It returns { listen, go, toStep, nearest, gliding }.
window.SolerticPaging = o => {
  const html = document.documentElement;
  // A scroll (wheel, trackpad, swipe or key) moves to the next page and nothing in between:
  // the next section, or the next step of a pinned one. Anything else that scrolls (the scrollbar, a link,
  // finding a word) is left alone and then settles on the nearest page.
  // The move is a spring: it answers at once, lands softly, and a second scroll on the way simply carries on
  // to the page after. While it runs, it draws each frame itself, so nothing trails behind the page.
  // On a touch screen the page follows the finger first (grab), and the spring takes over when it lets go.
  let gliding = false, aim = 0, turnedAt = 0, grab = null;
  const nearest = (y = scrollY) => o.pages().reduce((b, p, i) => Math.abs(p.y - y) < Math.abs(o.pages()[b].y - y) ? i : b, 0);
  const glide = { y: 0, v: 0, w: 9, t: 0 };
  const step = now => {
    const dt = Math.min(0.034, Math.max(0.001, (now - glide.t) / 1000)), w = glide.w;
    glide.t = now;
    if (grab) {
      if (Math.abs(grab.y - glide.y) > 0.1) {
        glide.y = grab.y;
        scrollTo({ top: glide.y, behavior: 'instant' });
        o.frame(dt);
      }
      return requestAnimationFrame(step);
    }
    const to = o.pages()[Math.min(aim, o.pages().length - 1)].y, x = glide.y - to, c = (glide.v + w * x) * dt, k = Math.exp(-w * dt);
    glide.v = (glide.v - w * c) * k;
    glide.y = to + (x + c) * k;
    const done = Math.abs(glide.y - to) < 0.8 && Math.abs(glide.v) < 20;
    scrollTo({ top: done ? to : glide.y, behavior: 'instant' });
    o.frame(dt);
    if (!done) return requestAnimationFrame(step);
    gliding = false;
    o.end();
  };
  function go(i) {
    aim = Math.max(0, Math.min(o.pages().length - 1, i));
    const d = Math.abs(o.pages()[aim].y - scrollY);
    if (!gliding && d < 1) return;
    glide.w = d > o.vh() * 2.6 ? 6.5 : d < o.vh() * 0.6 ? 10.5 : 9;
    if (gliding) return;
    gliding = true;
    Object.assign(glide, { y: scrollY, v: 0, t: performance.now() });
    requestAnimationFrame(step);
  }
  const turn = way => {
    // On the way to a page already, count from that one; from between two pages, go to the one ahead.
    const y = scrollY, i = gliding ? aim + way : way > 0 ? o.pages().findIndex(p => p.y > y + 2) : o.pages().filter(p => p.y < y - 2).length - 1;
    turnedAt = performance.now();
    if (i >= 0 && i < o.pages().length) go(i);
  };
  const toStep = (sec, k) => { const i = o.pages().findIndex(p => p.sec === sec); if (i >= 0) go(i + k); };
  function listen() {
    // A menu or a piece is open, the page is zoomed in, or the screen is too low to hold a section: scroll as usual.
    const loose = way => { const f = o.free?.() ?? Infinity; return !gliding && (scrollY > f + 2 || (way > 0 && scrollY > f - 2)); };
    const busy = () => o.vh() < 480 || html.matches('.has-piece, .menu-open') || (window.visualViewport && visualViewport.scale > 1.05);
    // Something under the pointer that still scrolls that way (a long answer in Questions) goes first.
    const inner = (el, way) => {
      for (; el && el !== document.body; el = el.parentElement) {
        if (el.scrollHeight > el.clientHeight + 2 && /auto|scroll/.test(getComputedStyle(el).overflowY) && (way > 0 ? el.scrollTop + el.clientHeight < el.scrollHeight - 2 : el.scrollTop > 2)) return true;
      }
      return false;
    };

    // A flick of a trackpad goes on sending smaller and smaller scrolls after the fingers have left. Those are
    // the same scroll. A new one is a scroll after a pause, one that grows again once the last has died down,
    // one the other way, or the next click of a wheel.
    // (Speed, not size, is compared: a busy browser joins several small scrolls into one big one.)
    let lastAt = 0, lastD = 0, rate = 0, peak = 0, low = 0, side = 0, inside = false;
    addEventListener('wheel', e => {
      if (e.ctrlKey || busy() || Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;
      const d = e.deltaY * (e.deltaMode === 1 ? 33 : e.deltaMode === 2 ? o.vh() : 1), a = Math.abs(d), way = Math.sign(d);
      if (loose(way)) {
        // The rest of the flick that brought the page here does not run on into the list.
        if (performance.now() - turnedAt < 1600 && e.timeStamp - lastAt < 160 && a <= lastD * 1.2) { e.preventDefault(); lastD = a; }
        else turnedAt = 0;
        lastAt = e.timeStamp; return;
      }
      if (!gliding && inner(e.target, d)) { lastAt = e.timeStamp; inside = true; return; }
      e.preventDefault();
      // The rest of a flick that reached the end of it does not turn the page: that takes a new scroll.
      if (inside && e.timeStamp - lastAt < 200) { lastAt = e.timeStamp; return; }
      inside = false;
      if (a < 3) return;
      const since = performance.now() - turnedAt, gap = e.timeStamp - lastAt;
      if (gap > 160) rate = 0;
      rate += (a / Math.min(50, Math.max(8, gap)) - rate) * 0.4;
      const fresh = way !== side || (since > 280 && (gap > 160 || (low < peak * 0.5 && rate > low * 1.8 + 0.6)))
        || (since > 420 && a >= 90 && a === lastD);
      lastAt = e.timeStamp; lastD = a;
      if (fresh) { side = way; peak = low = rate; turn(way); }
      else if (rate > peak) peak = low = rate;
      else low = Math.min(low, rate);
    }, { passive: false });

    // Touch: the page stays under the finger, up to the page before or after. Let go, and it carries on at the
    // finger's own speed to the next page, or goes back if the finger hardly moved or turned round.
    let t0 = null;
    const speedOf = (now, trail) => { const a = trail.find(p => now - p.t < 90), b = trail[trail.length - 1]; return a && b && b.t - a.t > 4 && now - b.t < 80 ? (a.y - b.y) / (b.t - a.t) * 1000 : 0; };
    const letGo = now => {
      const t = t0; t0 = null;
      if (!t || !grab) return;
      const v = now === null ? 0 : speedOf(now, t.trail), dy = t.y - t.trail[t.trail.length - 1].y;
      const way = now === null ? 0 : Math.abs(v) > 200 ? (v * dy > 0 ? Math.sign(v) : 0) : Math.abs(dy) > 50 ? Math.sign(dy) : 0;
      aim = Math.max(0, Math.min(o.pages().length - 1, t.base + way));
      const left = o.pages()[aim].y - glide.y, d = Math.abs(left);
      glide.w = d < o.vh() * 0.6 ? 10.5 : 9;
      glide.v = v * left > 0 ? Math.sign(v) * Math.min(Math.abs(v), glide.w * d) : 0; // never past the page
      turnedAt = performance.now();
      grab = null;
    };
    addEventListener('touchstart', e => {
      if (grab) letGo(null);
      const p = e.touches[0];
      t0 = e.touches.length === 1 && !busy() ? { x: p.clientX, y: p.clientY, axis: '', trail: [{ t: e.timeStamp, y: p.clientY }] } : null;
    }, { passive: true });
    addEventListener('touchmove', e => {
      if (!t0) return;
      if (e.touches.length > 1) { letGo(null); t0 = null; return; }
      const p = e.touches[0], dx = t0.x - p.clientX, dy = t0.y - p.clientY;
      if (!t0.axis && Math.hypot(dx, dy) > 4 && loose(Math.sign(dy))) { t0 = null; return; }
      if (!t0.axis && Math.hypot(dx, dy) > 4) {
        t0.axis = Math.abs(dx) > Math.abs(dy) ? 'x' : inner(e.target, dy) ? 'in' : 'y';
        if (t0.axis === 'y') {
          const y = scrollY, at = i => o.pages()[Math.max(0, Math.min(o.pages().length - 1, i))].y;
          t0.base = gliding ? aim : nearest();
          t0.from = y + p.clientY; // so nothing jumps when the finger takes hold
          grab = { y, lo: Math.min(y, at(t0.base - 1)), hi: Math.max(y, at(t0.base + 1)) };
          if (!gliding) { gliding = true; Object.assign(glide, { y, v: 0, t: performance.now() }); requestAnimationFrame(step); }
        }
      }
      if (t0.axis !== 'y') return;
      if (e.cancelable) e.preventDefault();
      t0.trail.push({ t: e.timeStamp, y: p.clientY });
      if (t0.trail.length > 12) t0.trail.shift();
      grab.y = Math.min(grab.hi, Math.max(grab.lo, t0.from - p.clientY));
    }, { passive: false });
    addEventListener('touchend', e => letGo(e.timeStamp), { passive: true });
    addEventListener('touchcancel', () => letGo(null), { passive: true });

    addEventListener('keydown', e => {
      if (e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey || busy() || e.target.closest?.('input, select, textarea, [contenteditable]')) return;
      if (e.key === ' ' && e.target.closest?.('a, button, summary')) return;
      const way = { ArrowDown: 1, PageDown: 1, ArrowUp: -1, PageUp: -1, ' ': e.shiftKey ? -1 : 1 }[e.key];
      if (way && loose(way) || (e.key === 'End' && o.free?.() < Infinity)) return;
      if (way) { e.preventDefault(); if (!e.repeat || performance.now() - turnedAt > 420) turn(way); }
      else if (e.key === 'Home' || e.key === 'End') { e.preventDefault(); go(e.key === 'Home' ? 0 : o.pages().length - 1); }
    });

    // Links within the page, and the keyboard's focus, go to the page that holds them.
    const pageOf = el => { const sec = el.closest('main > section, .ed-footer'); return sec ? o.pages().findIndex(p => p.sec === sec) : el.id === 'main' ? 0 : -1; };
    document.addEventListener('click', e => {
      const a = e.target.closest('a[href^="#"]'), el = a && a.hash.length > 1 && document.getElementById(a.hash.slice(1)), i = el ? pageOf(el) : -1;
      if (i < 0 || e.metaKey || e.ctrlKey) return;
      e.preventDefault(); go(i);
      if (a.matches('.skip-link')) { el.tabIndex = -1; el.focus({ preventScroll: true }); }
    });
    let settle = 0;
    const rest = (ms = 220) => { clearTimeout(settle); settle = setTimeout(() => { if (!gliding && !busy() && !loose(0)) go(nearest()); }, ms); };
    addEventListener('scroll', () => { if (!gliding) rest(); }, { passive: true });
    const reach = el => {
      if (gliding) return void setTimeout(() => { if (document.activeElement === el) reach(el); }, 120);
      const i = pageOf(el); if (i < 0 || busy()) return;
      const at = o.stepOf(el);
      if (at) return toStep(at.sec, at.i);
      const r = el.getBoundingClientRect(), mid = r.top + scrollY + r.height / 2 - o.vh() / 2, sec = o.pages()[i].sec;
      let best = i; o.pages().forEach((p, k) => { if (p.sec === sec && Math.abs(p.y - mid) < Math.abs(o.pages()[best].y - mid)) best = k; });
      go(best);
    };
    document.addEventListener('focusin', e => { if (e.target.matches(':focus-visible') && !e.target.closest('.piece')) reach(e.target); });
    rest(400);
  }

  return { listen, go, toStep, nearest, get gliding() { return gliding; } };
};
