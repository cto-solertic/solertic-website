// The open wall: the work in the homepage's opening (index.html, .mx-hero).
//
// Columns of pictures that repeat for ever in both directions. Drag to move them, let go and they glide on;
// left alone they drift, each column at its own pace. The buttons rehang the wall with one service's work,
// and a click opens a piece (the dialog #piece). Pictures and words: img/reel/wall.json (source/build_wall.py).
//
// With motion, js/mix.js puts the wall inside the blue dot, which sits under the page: so the pointer is
// followed on the hero panel above it, and the picture under it is found by position. Without motion the
// wall hangs in the panel itself and moves only when dragged.
(() => {
  const html = document.documentElement, $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
  const panel = $('.mx-hero__panel[data-wall]'), show = $('#piece');
  if (!panel || !show) return;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches || /[?&]static\b/.test(location.search);
  const mod = (a, n) => ((a % n) + n) % n;
  const name = $('.mx-wall__name'), hint = $('.mx-wall__hint'), pause = $('.mx-wall__pause');
  const wall = document.createElement('div'), sheet = document.createElement('div');
  wall.className = 'wall'; sheet.className = 'wall__sheet'; wall.append(sheet);

  let D = null, cols = [], cw = 0, gap = 0, W = 0, vw = 0, vh = 0, H = 0;
  let px = 0, py = 0, vx = 0, vy = 0, drag = null, moved = 0, filter = '', on = true, paused = false, over = null, last = 0, away = false, leant = 0;

  function hang() {
    if (!D || !vw) return;
    point(null); wall.classList.remove('is-hung');
    gap = vw < 760 ? 6 : 10;
    const across = vw < 760 ? 2.3 : vw < 1100 ? 3.4 : 4.4;
    cw = Math.round((vw - gap * Math.floor(across)) / across);
    const n = Math.ceil(vw / (cw + gap)) + 1, list = D.tiles.filter(t => !filter || t.shows.includes(filter));
    W = n * (cw + gap); cols = []; sheet.textContent = '';
    let k = 0, i = 0;
    for (let c = 0; c < n; c++) {
      const col = { x: c * (cw + gap), y: (c % 2 ? -0.42 : 0) * cw, pace: [1, 0.72, 1.18, 0.86][c % 4], h: 0, tiles: [] };
      while (col.h < H + cw * 1.5) {
        const t = list[k++ % list.length], h = Math.round(cw * Math.min(1.25, Math.max(0.62, t.ratio))), el = document.createElement('div'), im = new Image();
        el.className = 'wall__tile'; el.style.cssText = `width:${cw}px;height:${h}px;--n:${i++}`;
        im.alt = ''; im.decoding = 'async'; im.draggable = false; im.sizes = `${cw}px`;
        im.srcset = `img/reel/${t.slug}/m/${t.pic}.webp 480w, img/reel/${t.slug}/${t.pic}.webp 960w`;
        el.append(im); sheet.append(el); col.tiles.push({ t, el, h, y: col.h }); col.h += h + gap;
      }
      if (list.length < 5) k += 1;  // few pictures: shift each column, so neighbours differ
      cols.push(col);
    }
    place();
  }
  function place() {
    for (const c of cols) {
      c.sx = mod(c.x + px + cw, W) - cw;
      for (const t of c.tiles) {
        t.sy = mod(t.y + c.y + py * c.pace + t.h + gap, c.h) - t.h - gap;
        t.el.style.transform = `translate3d(${c.sx.toFixed(1)}px,${t.sy.toFixed(1)}px,0)`;
      }
    }
  }
  function tick(now) {
    requestAnimationFrame(tick);
    const dt = Math.min(0.05, (now - last) / 1000 || 0.016); last = now;
    if (!on || document.hidden || show.open || !cols.length) return;
    if (!drag) {
      const drift = !still && !paused && !$('.mx-wall__list :focus-visible');
      if (!drift && Math.abs(vx) + Math.abs(vy) < 1) return;
      px += vx * dt; py += vy * dt;
      const k = Math.exp(-dt * 2.6); vx *= k; vy *= k;
      if (drift) { py -= 16 * dt; px -= 5 * dt; }
    }
    place();
  }

  // --- The pointer, on the panel over the wall ------------------------------------------------
  const at = e => {
    const r = panel.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
    for (const c of cols) if (x >= c.sx && x < c.sx + cw + gap) for (const t of c.tiles) if (y >= t.sy && y < t.sy + t.h + gap) return t;
    return null;
  };
  // The picture under the pointer steps forward, and its project's name follows the pointer.
  function point(t, x, y) {
    if (t !== over) {
      over?.el.classList.remove('is-over'); over = t; t?.el.classList.add('is-over');
      name.classList.toggle('is-on', !!t);
      if (t) name.textContent = D.projects[t.t.slug].title;
    }
    if (t && x != null) name.style.transform = `translate(${Math.min(x + 16, vw - name.offsetWidth - 12).toFixed(0)}px,${(y + 20).toFixed(0)}px)`;
  }
  panel.addEventListener('pointerdown', e => {
    if (e.button || !cols.length) return;
    drag = { x: e.clientX, y: e.clientY, t: performance.now(), id: e.pointerId, touch: e.pointerType === 'touch' };
    moved = 0; vx = vy = 0;
  });
  addEventListener('pointermove', e => {
    if (!drag || e.pointerId !== drag.id) return;
    const dx = e.clientX - drag.x, dy = drag.touch ? 0 : e.clientY - drag.y, t = performance.now(), dt = Math.max(8, t - drag.t) / 1000;
    moved += Math.abs(dx) + Math.abs(dy);
    if (moved > 6) { panel.classList.add('is-drag'); hint?.classList.add('is-off'); point(null); getSelection()?.removeAllRanges(); }
    px += dx; py += dy; vx = vx * 0.6 + dx / dt * 0.4; vy = vy * 0.6 + dy / dt * 0.4;
    Object.assign(drag, { x: e.clientX, y: e.clientY, t });
    if (still) place();
  });
  const drop = () => {
    if (!drag) return;
    if (still || performance.now() - drag.t > 80) vx = vy = 0;
    const most = 2600; vx = Math.max(-most, Math.min(most, vx)); vy = Math.max(-most, Math.min(most, vy));
    drag = null; panel.classList.remove('is-drag');
  };
  addEventListener('pointerup', drop); addEventListener('pointercancel', drop);
  panel.addEventListener('pointermove', e => { if (e.pointerType === 'mouse' && !drag) { const r = panel.getBoundingClientRect(); point(at(e), e.clientX - r.left, e.clientY - r.top); } });
  panel.addEventListener('pointerleave', () => point(null));
  panel.addEventListener('click', e => { if (moved >= 6) return; const t = at(e); if (t) open(t); });

  // --- The buttons ----------------------------------------------------------------------------
  $$('.mx-wall__filter button').forEach(b => b.addEventListener('click', () => {
    if (b.dataset.show === filter) return;
    filter = b.dataset.show; $$('.mx-wall__filter button').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    if (still) return hang();
    sheet.classList.add('is-out'); setTimeout(() => { sheet.classList.remove('is-out'); hang(); }, 230);
  }));
  // Pictures that move by themselves need a pause (WCAG 2.2.2).
  pause?.addEventListener('click', () => {
    paused = !paused; vx = vy = 0;
    pause.setAttribute('aria-pressed', String(paused));
    pause.setAttribute('aria-label', paused ? 'Play the moving pictures' : 'Pause the moving pictures');
  });
  // The keyboard: one link per project. The wall brings one of its pictures into view.
  const find = slug => {
    let best = null, far = 1e9;
    for (const c of cols) for (const t of c.tiles) if (t.t.slug === slug) {
      const d = Math.hypot(c.sx + cw / 2 - vw * 0.68, t.sy + t.h / 2 - H * 0.42);
      if (d < far) { far = d; best = { c, t }; }
    }
    return best;
  };
  for (const a of $$('.mx-wall__list a')) {
    const slug = a.getAttribute('href').split('/').pop();
    a.addEventListener('focus', () => {
      let f = find(slug);
      if (!f && filter) { $('.mx-wall__filter [data-show=""]').click(); if (still) f = find(slug); }
      if (!f) return;
      vx = vy = 0; px += vw * 0.68 - (f.c.sx + cw / 2); py += (H * 0.42 - (f.t.sy + f.t.h / 2)) / f.c.pace; place();
      point(f.t, f.c.sx + 12, f.t.sy + 8);
    });
    a.addEventListener('blur', () => point(null));
    a.addEventListener('click', e => { const f = find(slug); if (!f || e.metaKey || e.ctrlKey) return; e.preventDefault(); open(f.t); });
  }

  // --- An opened piece: its picture grows from where it hangs, and goes back there ---------------
  let from = null;
  const GROW = 'cubic-bezier(0.77, 0, 0.175, 1)', FULL = 'inset(0px 0px 0px 0px)';
  const box = () => {
    const r = panel.getBoundingClientRect(), c = cols.find(c => c.tiles.includes(from)), x = r.left + (c?.sx || 0), y = r.top + from.sy, p = v => `${Math.max(0, v).toFixed(0)}px`;
    return `inset(${p(y)} ${p(innerWidth - x - cw)} ${p(innerHeight - y - from.h)} ${p(x)})`;
  };
  function open(t) {
    from = t;
    const p = D.projects[t.t.slug], im = $('.piece__pic img'), u = `img/reel/${t.t.slug}`;
    im.src = `${u}/${t.t.pic}.webp`; im.srcset = `${u}/${t.t.pic}.webp 960w, ${u}/l/${t.t.pic}.webp 1600w`; im.alt = p.title;
    $('#piece-title').textContent = p.title; $('.piece__what').textContent = p.what; $('.piece__idea').textContent = p.idea; $('.piece__link').href = `work/${t.t.slug}`;
    html.classList.add('has-piece'); show.showModal();
    if (!still) show.animate([{ clipPath: box() }, { clipPath: FULL }], { duration: 620, easing: GROW });
  }
  const shut = () => {
    if (still || !from) return show.close();
    show.animate([{ clipPath: FULL }, { clipPath: box() }], { duration: 420, easing: GROW, fill: 'forwards' }).onfinish = e => { show.close(); e.target.cancel(); };
  };
  $('.piece__close').addEventListener('click', shut);
  show.addEventListener('cancel', e => { e.preventDefault(); shut(); });
  show.addEventListener('close', () => html.classList.remove('has-piece'));

  // --- For js/mix.js ----------------------------------------------------------------------------
  // size: the screen, and how far down the pictures go (phones: to the headline). lean: 0 to 1, the wall
  // tips back as the page leaves it. run: whether it is on screen. rest: put away (its pictures are some thirty
  // layers that a phone would otherwise carry along the whole page), and back without hanging itself again.
  const size = (w, h, tall = h) => { if (w === vw && Math.abs(h - vh) < 120 && Math.abs(tall - H) < 120) return; vw = w; vh = h; H = tall; wall.style.width = `${w}px`; wall.style.height = `${h}px`; hang(); };
  window.SolerticWall = { el: wall, size, run: v => { if (v !== on) { on = v; if (!v) point(null); } },
    rest: v => { if (v === away) return; away = v; if (v) wall.classList.add('is-hung'); wall.style.display = v ? 'none' : ''; },
    lean: k => { if (k === leant) return; leant = k; sheet.style.transform = k ? `perspective(1400px) rotateX(${(k * 24).toFixed(2)}deg) scale(${(1 - k * 0.1).toFixed(4)})` : ''; } };
  if (still) {
    panel.append(wall);
    const fit = () => { const t = $('.mx-hero__title'); size(panel.offsetWidth, panel.offsetHeight, innerWidth <= 760 ? Math.max(200, t.offsetTop) : panel.offsetHeight); };
    addEventListener('resize', fit); fit();
  }
  html.classList.add('has-wall');
  fetch('img/reel/wall.json?v=593eaf48').then(r => r.json()).then(d => { D = d; hang(); requestAnimationFrame(tick); });
})();
