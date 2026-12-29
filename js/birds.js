// About, Where We Are: small blue jays fly through the section from one side to the other and circle the CN Tower
// on the way. They only fly while the section is on screen, and the button pauses them. With reduced motion a few
// stay in the air by the tower, still.
(() => {
  const sec = document.querySelector('.ab-where'), sky = sec?.querySelector('.ab-sky svg'), button = sec?.querySelector('.ab-birds__pause');
  if (!sky) return;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches || /[?&]static\b/.test(location.search);
  const TOWER = { x: 300 / 1200, y: 100 / 340 }; // its pod, on the drawing
  const rnd = (a, b) => a + Math.random() * (b - a);

  // A blue jay from the side, facing right: tail, crest, white belly and cheek, dark collar, barred wing.
  const WING = 'M33 15.500C30 3 20-9 5-15 5-4 10 8 20 17.500Z';
  const JAY = `<svg viewBox="0 0 48 36"><g class="ab-bird__wing"><path fill="#0B1F45" transform="translate(3 -1)" d="${WING}"/></g><path fill="#0A5CE6" d="M0 23 13 16.500C18 13 25 12 31 12L33.500 4.500 38 11C41 12 43 14 43.500 16.500L42 20C37 25 28 27 19 24L2 29Z"/><path fill="#D5E8FB" d="M43 17C41 25 30 28.500 18 24 27 24 33 21 36 15 39 14 42 15 43 17Z"/><path fill="none" stroke="#0B1F45" stroke-width="1.600" d="M35 11.500C33 15 34 19 37 22.500"/><path fill="#0B1F45" d="M43 15.500 48 17.500 43 19Z"/><circle cx="39.500" cy="15.500" r="1.200" fill="#0B1F45"/><g class="ab-bird__wing"><path fill="#0A5CE6" d="${WING}"/><path fill="#5CB8FF" d="M27 6C22-3 14-10 5-15 6-8 8-2 11 3 15 5 21 6 27 6Z"/><path fill="none" stroke="#0B1F45" stroke-width="1.300" d="M8-9 14 0M12-7 18 1M17-4 22 3"/></g></svg>`;

  const layer = document.createElement('div');
  layer.className = 'ab-birds'; layer.setAttribute('aria-hidden', 'true');
  sec.append(layer);
  let W = 0, H = 0, sky0 = 0, cx = 0, cy = 0, R = 0, size = 0;
  const measure = () => {
    const s = sec.getBoundingClientRect(), d = sky.getBoundingClientRect();
    W = s.width; H = s.height;
    sky0 = (sec.querySelector('.ab-where__text')?.getBoundingClientRect().bottom || s.top) - s.top + 24; // the birds stay under the words
    cx = d.left - s.left + d.width * TOWER.x; cy = d.top - s.top + d.height * TOWER.y;
    R = Math.max(40, Math.min(110, d.width * 0.085)); size = W < 761 ? 17 : 26;
    layer.style.setProperty('--bird', `${size}px`);
  };

  // One flight: in from a side, round the tower two or three times, climbing a little, and out of the other side.
  // Points are joined by a smooth curve and walked at an even speed. d is depth: 1 in front of the tower, -1 behind it.
  const flight = way => {
    const r = R * rnd(0.75, 1.25), top = Math.max(sky0 + R * 0.5, cy + rnd(-0.3, 0.3) * R), laps = 2 + (Math.random() < 0.5 ? 1 : 0), key = [];
    const y0 = Math.random() < 0.5 ? rnd(Math.min(sky0, top), top) : Math.min(H * 0.8, top + rnd(-0.6, 0.5) * R * 2), edge = way > 0 ? -50 : W + 50, far = way > 0 ? W + 50 : -50;
    const put = (x, y, d) => key.push({ x, y, d });
    put(edge, y0, 0.4); put(edge + (cx - edge) * 0.35, y0 + rnd(-26, 26), 0.5); put(edge + (cx - edge) * 0.72, top + r * 0.5, 0.8);
    for (let i = 0; i <= laps * 12; i++) { const a = Math.PI / 2 - i / 12 * Math.PI * 2; put(cx + way * Math.cos(a) * r, top + Math.sin(a) * r * 0.3 - i / (laps * 12) * R * 0.5, Math.sin(a)); }
    const y1 = Math.max(sky0, top - R * rnd(0.4, 2.4));
    put(cx + (far - cx) * 0.22, top - R * 0.3, 0.8); put(cx + (far - cx) * 0.6, (top + y1) / 2 + rnd(-22, 22), 0.6); put(far, y1, 0.4);
    const pts = [], n = key.length, at = i => key[Math.max(0, Math.min(n - 1, i))];
    for (let i = 0; i < n - 1; i++) for (let k = 0; k < 8; k++) {
      const t = k / 8, [a, b, c, d] = [at(i - 1), at(i), at(i + 1), at(i + 2)];
      const f = q => 0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t * t * t);
      pts.push({ x: f('x'), y: f('y'), d: f('d') });
    }
    let s = 0;
    pts.forEach((p, i) => { if (i) s += Math.hypot(p.x - pts[i - 1].x, p.y - pts[i - 1].y); p.s = s; });
    return { pts, len: s, i: 0 };
  };
  const place = (b, dist) => {
    const { pts } = b.path;
    while (b.path.i < pts.length - 2 && pts[b.path.i + 1].s < dist) b.path.i++;
    const p = pts[b.path.i], q = pts[b.path.i + 1], t = Math.max(0, Math.min(1, (dist - p.s) / (q.s - p.s || 1)));
    const x = p.x + (q.x - p.x) * t, y = p.y + (q.y - p.y) * t, d = p.d + (q.d - p.d) * t, dx = q.x - p.x, dy = q.y - p.y, l = Math.hypot(dx, dy) || 1;
    // It turns on itself as it rounds the tower: seen from the side, then narrower, then from the other side.
    const goal = Math.max(-1, Math.min(1, dx / l * 1.5));
    b.face += (goal - b.face) * 0.18;
    const face = Math.sign(b.face || 1) * Math.max(0.3, Math.abs(b.face)), tilt = Math.max(-24, Math.min(24, Math.atan2(dy, Math.abs(dx) + l * 0.4) * 57.3)), k = (0.85 + 0.2 * d) * b.size;
    b.el.style.transform = `translate3d(${x.toFixed(1)}px, ${y.toFixed(1)}px, 0) scale(${(face * k).toFixed(3)}, ${k.toFixed(3)}) rotate(${tilt.toFixed(1)}deg)`;
    b.el.style.opacity = (0.8 + 0.2 * Math.min(1, d + 1)).toFixed(2);
  };

  const flock = Array.from({ length: still ? 3 : innerWidth < 761 ? 5 : 7 }, (_, i) => {
    const el = document.createElement('div');
    el.className = 'ab-bird'; el.innerHTML = JAY; layer.append(el);
    el.querySelector('.ab-bird__wing').style.animationDuration = `${rnd(0.17, 0.24).toFixed(2)}s`;
    return { el, n: i, wait: i * 1.3, gone: 0, face: 1, size: rnd(0.85, 1.15), speed: 0, path: null, rest: 0 };
  });
  measure();
  if (still) {
    const hold = () => { measure(); flock.forEach((b, i) => { const a = [[1.5, -0.35, -1], [-1.35, 0.2, 1], [2.5, -0.9, 1]][i]; b.el.style.transform = `translate(${cx + a[0] * R}px, ${cy + a[1] * R}px) scale(${a[2]}, 1)`; }); };
    hold(); addEventListener('resize', hold); addEventListener('load', hold);
    return;
  }

  let seen = false, paused = false, running = false, last = 0;
  const tick = now => {
    if (!seen || paused || document.hidden) { running = false; return; }
    requestAnimationFrame(tick);
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    for (const b of flock) {
      if (b.wait > 0) { b.wait -= dt; b.el.style.visibility = 'hidden'; continue; }
      if (!b.path) { const way = b.n % 3 === 2 ? -1 : 1; b.path = flight(way); b.gone = 0; b.face = way; b.speed = (W < 761 ? 78 : 135) * rnd(0.88, 1.15); b.el.style.visibility = ''; }
      b.gone += b.speed * dt;
      if (b.gone >= b.path.len) { b.path = null; b.wait = rnd(0.5, 4); continue; }
      // A few beats, then a short glide.
      b.rest -= dt;
      if (b.rest < -rnd(0.9, 2.4)) b.rest = rnd(0.25, 0.6);
      b.el.classList.toggle('is-gliding', b.rest > 0);
      place(b, b.gone);
    }
  };
  const start = () => { layer.classList.toggle('is-still', !seen || paused); if (!running && seen && !paused) { running = true; last = performance.now(); requestAnimationFrame(tick); } };
  sec.classList.add('has-birds');
  button?.addEventListener('click', () => {
    paused = !paused;
    button.setAttribute('aria-pressed', String(paused));
    button.setAttribute('aria-label', paused ? 'Play the birds' : 'Pause the birds');
    start();
  });
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; start(); }, { threshold: 0.05 }).observe(sec);
  document.addEventListener('visibilitychange', start);
  let w0 = W;
  new ResizeObserver(() => { measure(); if (Math.abs(W - w0) > 2) { w0 = W; for (const b of flock) b.path = null; } }).observe(sec);
})();
