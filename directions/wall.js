// Direction 3, Open Wall. Columns of work that repeat for ever in both directions: drag to move, let go and it
// glides on; left alone it drifts. A filter rehangs the wall with one service's work; a click opens a piece.
(() => {
  const D = JSON.parse(document.getElementById('data').textContent), html = document.documentElement;
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
  const wall = $('#wall'), stage = $('.open__stage'), open = $('.open'), show = $('#show'), mo = html.classList.contains('mo');
  const mod = (a, n) => ((a % n) + n) % n;
  let cols = [], cw = 0, gap = 0, W = 0, vw = 0, vh = 0, px = 0, py = 0, vx = 0, vy = 0, drag = null, moved = 0, f = '', seen = true, last = 0;
  html.classList.add('wall-on');

  function hang() {
    vw = stage.clientWidth; vh = stage.clientHeight; gap = vw < 700 ? 8 : 12;
    const seenCols = vw < 700 ? 2.3 : vw < 1100 ? 3.4 : 4.4;
    cw = Math.round((vw - gap * Math.floor(seenCols)) / seenCols);
    const n = Math.ceil(vw / (cw + gap)) + 1; W = n * (cw + gap);
    const list = D.tiles.filter(t => !f || t.t.includes(f));
    // Each column takes the next pictures, never the same one as its neighbour at the same height.
    let k = 0, N = 0; cols = [];
    wall.textContent = '';
    for (let c = 0; c < n; c++) {
      const col = { x: c * (cw + gap), y0: (c % 2 ? -0.42 : 0) * cw, sp: [1, 0.72, 1.18, 0.86][c % 4], h: 0, tiles: [] };
      const min = vh + cw * 1.5;
      while (col.h < min) {
        const t = list[k++ % list.length], h = Math.round(cw * Math.min(1.25, Math.max(0.62, t.r)));
        const b = document.createElement('button');
        b.type = 'button'; b.className = 'tile'; b.style.cssText = `width:${cw}px;height:${h}px;--n:${N}`;
        b.dataset.name = D.info[t.s].title; b.setAttribute('aria-label', `Open ${D.info[t.s].title}`);
        if (N++ >= list.length) { b.tabIndex = -1; b.setAttribute('aria-hidden', 'true'); }
        const u = `../img/reel/${t.s}`;
        b.innerHTML = `<img src="${u}/${t.n}.webp" srcset="${u}/m/${t.n}.webp 480w, ${u}/${t.n}.webp 960w" sizes="${cw}px" alt="" draggable="false" decoding="async">`;
        b.addEventListener('click', () => { if (moved < 6) openPiece(t, b); });
        wall.append(b); col.tiles.push({ b, y: col.h, h }); col.h += h + gap;
      }
      if (list.length < 5) k += 1;
      cols.push(col);
    }
    place();
  }
  function place() {
    for (const c of cols) {
      const x = mod(c.x + px + cw, W) - cw;
      for (const t of c.tiles) t.b.style.transform = `translate3d(${x.toFixed(1)}px,${(mod(t.y + c.y0 + py * c.sp + t.h + gap, c.h) - t.h - gap).toFixed(1)}px,0)`;
    }
  }
  // As the page scrolls on, the wall leans back and the next section slides over it.
  function lean() {
    const k = Math.min(1, Math.max(0, scrollY / (open.offsetHeight - vh || 1)));
    seen = scrollY < open.offsetHeight;
    html.classList.toggle('is-down', scrollY > open.offsetHeight - 72);
    html.classList.toggle('is-mid', scrollY > 40);
    if (!mo) return;
    wall.style.transform = k ? `rotateX(${(k * 24).toFixed(2)}deg) scale(${(1 - k * 0.12).toFixed(4)})` : '';
    $('.open__txt').style.cssText = $('.flt').style.cssText = $('.hint').style.cssText = k ? `opacity:${Math.max(0, 1 - k * 2.4).toFixed(3)};translate:0 ${(-k * 60).toFixed(1)}px${k > 0.42 ? ';visibility:hidden' : ''}` : '';
  }
  function tick(now) {
    requestAnimationFrame(tick);
    const dt = Math.min(0.05, (now - last) / 1000 || 0.016); last = now;
    if (!seen || document.hidden || show.open) return;
    if (!drag) {
      px += vx * dt; py += vy * dt;
      const k = Math.exp(-dt * 2.6); vx *= k; vy *= k;
      if (mo) { py -= 16 * dt; px -= 5 * dt; }
      else if (Math.abs(vx) + Math.abs(vy) < 1) return;
    }
    place();
  }
  wall.addEventListener('pointerdown', e => { if (e.button) return; drag = { x: e.clientX, y: e.clientY, t: performance.now(), id: e.pointerId, touch: e.pointerType === 'touch' }; moved = 0; vx = vy = 0; });
  addEventListener('pointermove', e => {
    if (!drag || e.pointerId !== drag.id) return;
    const dx = e.clientX - drag.x, dy = drag.touch ? 0 : e.clientY - drag.y, t = performance.now(), dt = Math.max(8, t - drag.t) / 1000;
    moved += Math.abs(dx) + Math.abs(dy);
    if (moved > 6 && !wall.classList.contains('is-drag')) { wall.classList.add('is-drag'); $('.hint').classList.add('is-off'); }
    px += dx; py += dy; vx = vx * 0.6 + dx / dt * 0.4; vy = vy * 0.6 + dy / dt * 0.4;
    Object.assign(drag, { x: e.clientX, y: e.clientY, t });
  });
  const up = () => { if (!drag) return; if (performance.now() - drag.t > 80) vx = vy = 0; const m = 2600; vx = Math.max(-m, Math.min(m, vx)); vy = Math.max(-m, Math.min(m, vy)); drag = null; wall.classList.remove('is-drag'); };
  addEventListener('pointerup', up); addEventListener('pointercancel', up);
  // The keyboard moves through the pieces; the wall brings each one into view.
  wall.addEventListener('focusin', e => {
    stage.scrollTop = stage.scrollLeft = wall.scrollTop = wall.scrollLeft = 0;
    if (!e.target.matches(':focus-visible')) return;
    const r = e.target.getBoundingClientRect(); vx = vy = 0;
    const c = cols.find(c => c.tiles.some(t => t.b === e.target)); if (!c) return;
    px += vw * 0.62 - (r.left + r.width / 2); py += (vh * 0.42 - (r.top + r.height / 2)) / c.sp; place();
  });
  $$('.flt button').forEach(b => b.addEventListener('click', () => {
    if (b.dataset.f === f) return;
    f = b.dataset.f; $$('.flt button').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    if (!mo) return hang();
    wall.classList.add('is-out'); setTimeout(() => { wall.classList.remove('is-out'); hang(); }, 230);
  }));

  // Opening a piece: its picture grows from where it hangs; closing sends it back.
  let from = null;
  function openPiece(t, b) {
    const i = D.info[t.s], im = $('.show__pic img'), u = `../img/reel/${t.s}`;
    from = b; im.src = `${u}/${t.n}.webp`; im.srcset = `${u}/${t.n}.webp 960w, ${u}/l/${t.n}.webp 1600w`; im.sizes = '66vw'; im.alt = i.title;
    $('#show-t').textContent = i.title; $('.show__what').textContent = i.what; $('.show__idea').textContent = i.idea; $('.show .btn').href = `../work/${t.s}`;
    const r = b.getBoundingClientRect(); show.showModal();
    if (mo) show.animate([{ clipPath: `inset(${Math.max(0, r.top)}px ${Math.max(0, innerWidth - r.right)}px ${Math.max(0, innerHeight - r.bottom)}px ${Math.max(0, r.left)}px)` }, { clipPath: 'inset(0px 0px 0px 0px)' }], { duration: 620, easing: 'cubic-bezier(0.77, 0, 0.175, 1)' });
  }
  const shut = () => {
    if (!mo || !from) return show.close();
    const r = from.getBoundingClientRect();
    show.animate([{ clipPath: 'inset(0px 0px 0px 0px)' }, { clipPath: `inset(${Math.max(0, r.top)}px ${Math.max(0, innerWidth - r.right)}px ${Math.max(0, innerHeight - r.bottom)}px ${Math.max(0, r.left)}px)` }], { duration: 420, easing: 'cubic-bezier(0.77, 0, 0.175, 1)' }).onfinish = () => show.close();
  };
  $('.show__x').addEventListener('click', shut); show.addEventListener('cancel', e => { e.preventDefault(); shut(); });

  // The big service lines show their picture by the pointer.
  $$('.lines a').forEach(a => a.addEventListener('pointermove', e => { const r = a.getBoundingClientRect(); a.style.setProperty('--mx', `${((e.clientX - r.left) / r.width - 0.5) * 120}px`); a.style.setProperty('--my', `${((e.clientY - r.top) / r.height - 0.5) * 50}px`); }));

  let wasW = 0;
  addEventListener('resize', () => { if (stage.clientWidth !== wasW) { wasW = stage.clientWidth; hang(); } lean(); });
  addEventListener('scroll', lean, { passive: true });
  wasW = stage.clientWidth; hang(); lean(); requestAnimationFrame(tick);
})();
