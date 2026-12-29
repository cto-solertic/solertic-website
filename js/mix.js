// Mixed route, the homepage (index.html): the editorial layout, with the blue dot travelling it.
//
// One smoothed scroll value (a critically damped spring) drives everything:
//   - the dot-hero growing to full screen (the opening itself runs by time: see intro)
//   - words darkening as you read
//   - two pinned "rolls" whose titles move up through one line (Services, Process)
//   - the drifting gallery, the opening image, the rising footer wordmark
//   - the dot, which moves between stops ([data-dot]) and rests on each
//
// Each stop has a scroll position (`at`) where the dot sits on it exactly and
// the rect it fills on screen then (`rest`). Stops inside a pinned stage are
// "pinned": their rect is fixed to the screen while the stage is stuck.
// Layout is measured on load and resize only; a frame is arithmetic.
(() => {
  const html = document.documentElement;
  // ?static shows the page as people with reduced motion see it (for checking).
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || /[?&]static\b/.test(location.search)) { html.classList.remove('mx-intro'); return; }
  html.classList.add('ed-live', 'mx-live');

  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const clamp01 = v => Math.min(1, Math.max(0, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const inOut = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  const out = t => 1 - Math.pow(1 - t, 3);
  const bezier = (x1, y1, x2, y2) => t => {
    const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx;
    const cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
    let u = t;
    for (let i = 0; i < 8; i++) {
      const x = ((ax * u + bx) * u + cx) * u - t, d = (3 * ax * u + 2 * bx) * u + cx;
      if (Math.abs(x) < 1e-5 || !d) break;
      u -= x / d;
    }
    u = clamp01(u);
    return ((ay * u + by) * u + cy) * u;
  };
  const easeX = bezier(0.3, 0, 0.15, 1), easeY = bezier(0.6, 0, 0.25, 1), easeSize = bezier(0.45, 0, 0.2, 1);
  const easeIntro = bezier(0.77, 0, 0.175, 1);
  const win = (t, a, b) => clamp01((t - a) / (b - a));

  // A move between two rects: size and position don't move in lockstep, and
  // x and y use different curves, so it travels on a soft arc.
  function travel(from, to, t) {
    const growing = to.w * to.h > from.w * from.h;
    const ts = easeSize(growing ? win(t, 0.18, 1) : win(t, 0, 0.72));
    const tp = growing ? win(t, 0, 0.85) : win(t, 0.08, 1);
    const w = lerp(from.w, to.w, ts), h = lerp(from.h, to.h, ts);
    const cx = lerp(from.x + from.w / 2, to.x + to.w / 2, easeX(tp));
    const cy = lerp(from.y + from.h / 2, to.y + to.h / 2, easeY(tp));
    return { x: cx - w / 2, y: cy - h / 2, w, h, r: lerp(from.r, to.r, ts) };
  }
  const mixRect = (a, b, t) => ({ x: lerp(a.x, b.x, t), y: lerp(a.y, b.y, t), w: lerp(a.w, b.w, t), h: lerp(a.h, b.h, t), r: lerp(a.r, b.r, t) });

  // The wordmark's own square (img/brand.svg).
  const VB = { x: 0, y: 14, w: 3310 }, MARK_DOT = { x: 2639.4, y: 19.4, size: 145.3 };
  const wordmarkDot = (left, top, width) => {
    const k = width / VB.w, s = MARK_DOT.size * k;
    return { x: left + (MARK_DOT.x - VB.x) * k, y: top + (MARK_DOT.y - VB.y) * k, w: s, h: s, r: s * 0.14 };
  };

  // --- Words that darken as you read --------------------------------------------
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

  // --- Elements -----------------------------------------------------------------------
  const dot = document.createElement('div');
  dot.className = 'dot';
  dot.setAttribute('aria-hidden', 'true');
  document.body.append(dot);

  // --- Project grids: every picture of a project, edge to edge in rows (the landing reel and the
  // pictures beside "What we do"). Sizes come from img/reel/reel.json, made by source/build_reel.py.
  const phone = matchMedia('(max-width: 760px)').matches;
  const workData = fetch('img/reel/reel.json').then(r => r.json());
  // Three copies of each picture (480, 960 and 1600px on the long side): take the smallest one that
  // is still sharp at the width the picture is drawn, in device pixels. Phones stop at 960 to stay light.
  const SIZES = [[480, 'm/'], [960, ''], [1600, 'l/']];
  const picUrl = (p, i, need) => {
    const [w, h] = p.pics[i], long = Math.max(w, h);
    const pick = SIZES.find(([px]) => (w * px / long) >= need * 0.95 || (phone && px >= 960)) || SIZES[SIZES.length - 1];
    // A set drawn from several projects names each picture's copy as "<project>/<NN>".
    const [dir, n] = p.files ? p.files[i].split('/') : [p.slug, p.nn ? p.nn[i] : String(i + 1).padStart(2, '0')];
    return `img/reel/${dir}/${pick[1]}${n}.webp`;
  };
  // Rows of pictures, edge to edge. For each row count, split the pictures in order into rows of
  // about equal total width; keep the split whose natural shape is closest to the slide's, so
  // filling the slide trims as little as possible off any picture.
  const layout = (pics, W, H) => {
    const ar = pics.map(([w, h]) => w / h);
    let best = null;
    for (let k = 1; k <= ar.length; k++) {
      const target = ar.reduce((a, b) => a + b, 0) / k, rows = [];
      let row = [], sum = 0;
      ar.forEach((a, i) => {
        const left = ar.length - i, need = k - rows.length - 1;
        if (row.length && (sum + a / 2 > target || left <= need) && rows.length < k - 1) { rows.push(row); row = []; sum = 0; }
        row.push(i); sum += a;
      });
      rows.push(row);
      // Height of the stack of rows at the slide's width, against the slide's height.
      const A = rows.map(r => r.reduce((s, i) => s + ar[i], 0));
      const off = Math.abs(Math.log(W * A.reduce((s, a) => s + 1 / a, 0) / H))
        // and rows of about even height (a thin strip of tiny pictures reads badly)
        + 0.35 * Math.max(...A.map(a => Math.abs(Math.log(A.reduce((s, x) => s + x, 0) / A.length / a))));
      if (!best || off < best.off) best = { rows, A, off, S: A.reduce((s, a) => s + 1 / a, 0) };
    }
    return best;
  };

  // A grid for a box of W x H px (its shape sets the rows; the rows stretch with the box). The box can
  // grow (the landing panel opens to the full screen), so pictures are chosen for the largest size, big.
  const projectGrid = (p, W, H, big = { w: W, h: H }) => {
    const L = layout(p.pics, W, H);
    const dpr = Math.min(2, devicePixelRatio || 1);
    const grid = document.createElement('div');
    grid.className = 'dot__grid';
    const imgs = [];
    L.rows.forEach((row, j) => {
      const line = document.createElement('div');
      line.className = 'dot__row';
      // Rows share the height as their pictures would (weights scaled to sum to 1: below 1, flex leaves space empty).
      line.style.flex = `${(1 / L.A[j] / L.S).toFixed(5)} 1 0`;
      for (const i of row) {
        const [w, h] = p.pics[i], im = new Image();
        im.alt = ''; im.decoding = 'async';
        // Drawn width: the cell's width, or wider when the cell is taller than the picture (it fills by cropping).
        const cellW = big.w * (w / h) / L.A[j], rowH = big.h / (L.A[j] * L.S);
        im.src = picUrl(p, i, Math.max(cellW, rowH * w / h) * dpr);
        im.style.flex = `${(w / h / L.A[j]).toFixed(5)} 1 0`;
        line.append(im); imgs.push(im);
      }
      grid.append(line);
    });
    return { grid, imgs };
  };

  // A landing slide: the project's chosen pictures (img/reel/hero.json, from source/build_hero.py), most
  // valuable first. Tiles come from one of a few layouts, taken in turn so slides differ: one big tile,
  // two medium, the rest small. Every tile is landscape, close to the photos' own shape, so cropping
  // never has to blow a picture up (which made them blurry).
  // Each tile: [column, row, columns spanned, rows spanned] on a 12 x 8 grid (wide) or 6 x 11 (tall).
  const SMALL_BOTTOM = (n, row) => n === 7 ? [[1, row, 3, 2], [4, row, 3, 2], [7, row, 3, 2], [10, row, 3, 2]] : [[1, row, 4, 2], [5, row, 4, 2], [9, row, 4, 2]];
  const WIDE = [
    n => [[1, 1, 8, 6], [9, 1, 4, 3], [9, 4, 4, 3], ...SMALL_BOTTOM(n, 7)],   // big left, smalls under
    n => [[5, 1, 8, 6], [1, 1, 4, 3], [1, 4, 4, 3], ...SMALL_BOTTOM(n, 7)],   // big right, smalls under
    n => [[1, 3, 8, 6], [9, 3, 4, 3], [9, 6, 4, 3], ...SMALL_BOTTOM(n, 1)],   // smalls on top, big left
  ];
  const TALL = [
    n => [[1, 1, 6, 4], [1, 5, 6, 3], [1, 8, 3, 2], [4, 8, 3, 2], ...(n === 7 ? [[1, 10, 2, 2], [3, 10, 2, 2], [5, 10, 2, 2]] : [[1, 10, 3, 2], [4, 10, 3, 2]])],
    n => [[1, 1, 6, 4], [1, 5, 3, 2], [4, 5, 3, 2], [1, 7, 6, 3], ...(n === 7 ? [[1, 10, 2, 2], [3, 10, 2, 2], [5, 10, 2, 2]] : [[1, 10, 3, 2], [4, 10, 3, 2]])],
  ];
  // Phones: the text covers the lower half of the panel, so the pictures keep to the space above the
  // headline (heroZone) and the text sits on plain navy. Six pictures, every tile about 3:2:
  // on tall screens a full-width picture, a pair and a row of three; on short ones a 3 x 3 block.
  const TOP_TALL = [
    () => [[1, 1, 6, 6], [1, 7, 3, 3], [4, 7, 3, 3], [1, 10, 2, 2], [3, 10, 2, 2], [5, 10, 2, 2]],  // big, pair, three
    () => [[1, 3, 6, 6], [1, 9, 3, 3], [4, 9, 3, 3], [1, 1, 2, 2], [3, 1, 2, 2], [5, 1, 2, 2]],     // three, big, pair
    () => [[1, 4, 6, 6], [1, 1, 3, 3], [4, 1, 3, 3], [1, 10, 2, 2], [3, 10, 2, 2], [5, 10, 2, 2]],  // pair, big, three
  ];
  const TOP_SHORT = [
    () => [[1, 1, 2, 2], [3, 1, 1, 1], [3, 2, 1, 1], [1, 3, 1, 1], [2, 3, 1, 1], [3, 3, 1, 1]],     // big left
    () => [[2, 1, 2, 2], [1, 1, 1, 1], [1, 2, 1, 1], [1, 3, 1, 1], [2, 3, 1, 1], [3, 3, 1, 1]],     // big right
    () => [[1, 2, 2, 2], [3, 2, 1, 1], [3, 3, 1, 1], [1, 1, 1, 1], [2, 1, 1, 1], [3, 1, 1, 1]],     // smalls on top
  ];
  const TOP_STRIP = [ // very short screens (iPhone SE): one big and four small
    () => [[1, 1, 2, 2], [3, 1, 1, 1], [4, 1, 1, 1], [3, 2, 1, 1], [4, 2, 1, 1]],
    () => [[3, 1, 2, 2], [1, 1, 1, 1], [2, 1, 1, 1], [1, 2, 1, 1], [2, 2, 1, 1]],
  ];
  // The space above the headline, as a share of the panel's height: at rest, and once it fills the
  // screen. Null on wide screens, and where too little is left (a phone on its side): then the
  // pictures fill the whole panel.
  const heroZone = () => {
    const h1 = $('.mx-hero__title h1'), stage = $('.mx-hero__stage'), box = $('.mx-hero__panel');
    if (!h1 || !stage || !box || !matchMedia('(max-width: 760px)').matches) return null;
    const title = h1.parentElement; // offsets, not rects: the opening moves the title as it fades in
    const end = title.offsetTop + h1.offsetTop - 20;
    if (end - box.offsetTop < 90) return null;
    return { rest: (end - box.offsetTop) / box.offsetHeight, full: end / stage.offsetHeight, h: end };
  };
  const heroGrid = (p, W, H, turn = 0) => {
    const zone = heroZone();
    if (zone) H = zone.h;
    const n = Math.min(7, Math.max(6, p.pics.length)), wide = W >= H * 0.9;
    // [layouts, columns, rows, class] for the box's shape
    const [set, cols, rows, kind] = !zone ? (wide ? [WIDE, 12, 8, 'wide'] : [TALL, 6, 11, 'tall'])
      : W < H * 1.05 ? [TOP_TALL, 6, 11, 'tall'] : W < H * 1.85 ? [TOP_SHORT, 3, 3, 'top-short'] : [TOP_STRIP, 4, 2, 'top-strip'];
    const tiles = set[turn % set.length](n);
    const grid = document.createElement('div');
    grid.className = `dot__grid dot__grid--hero dot__grid--${kind}`;
    const dpr = Math.min(2, devicePixelRatio || 1);
    const imgs = p.pics.slice(0, tiles.length).map(([w, h], i) => {
      const [c, r, cs, rs] = tiles[i];
      const im = new Image();
      im.alt = ''; im.decoding = 'async';
      im.style.gridArea = `${r} / ${c} / span ${rs} / span ${cs}`;
      // The picture is drawn at least as wide as its tile, and wider when the tile is taller than the picture.
      const tw = W * cs / cols, th = H * rs / rows;
      im.src = picUrl(p, i, Math.max(tw, th * w / h) * dpr);
      grid.append(im);
      return im;
    });
    return { grid, imgs };
  };

  // The landing reel: while the dot is the hero it is filled with the work, one project at a time,
  // every picture of the project on one slide, as a project grid filling the slide.
  // Two slides take turns; the next one comes in only once all its pictures are ready.
  const reel = $('.mx-hero__panel')?.hasAttribute('data-reel') ? document.createElement('div') : null;
  let reelOn = false, reelK = -1;
  // The bar under the slides: the project on screen (linked to its case study), the count, and a pause
  // button (moving content needs a pause: WCAG 2.2.2). The grids also wait while the pointer or the
  // keyboard is on the bar.
  // Captions as "Client, work type" (review H2).
  const NAMES = { web: 'Websites', 'purplebird-brand': 'PurpleBird, brand and website', 'cei-brand': 'CEI Impact, brand and website',
    'kebabco-brand': 'Kebab & Co, brand and website', 'zaytoun-brand': 'Zaytoun International Market, brand and website',
    'ohw-dashboard': 'OHW, MEAL dashboard', 'snapsolutions-platform': 'SnapSolutions, brand and website',
    'adroit-templates': 'Adroit Associates, brand and documents', 'ohw-brand': 'OHW, brand identity', 'ipas-booklet': 'Ipas Ethiopia, research booklet' };
  const bar = $('.mx-slides__bar'), cap = $('.mx-slides__cap'), num = $('.mx-slides__count'), pauseBtn = $('.mx-slides__pause');
  // The page's own caption names the still picture shown without motion (css/mix.css); the slides start with OHW.
  if (cap) { cap.href = 'work/ohw-dashboard'; cap.firstElementChild.textContent = NAMES['ohw-dashboard']; }
  let reelPaused = false, reelHeld = false;
  if (pauseBtn) pauseBtn.addEventListener('click', () => {
    reelPaused = !reelPaused;
    pauseBtn.setAttribute('aria-pressed', String(reelPaused));
    pauseBtn.setAttribute('aria-label', reelPaused ? 'Play the slideshow' : 'Pause the slideshow');
  });
  if (bar) for (const [ev, v] of [['pointerenter', true], ['pointerleave', false], ['focusin', true], ['focusout', false]]) bar.addEventListener(ev, () => { reelHeld = v; });
  if (reel) {
    reel.className = 'dot__reel';
    const slides = [document.createElement('div'), document.createElement('div')];
    slides.forEach(s => { s.className = 'dot__slide'; reel.append(s); });
    dot.append(reel);
    const WIPE = { duration: 700, easing: 'cubic-bezier(0.77, 0, 0.175, 1)', fill: 'forwards' };
    const SETTLE = { duration: 700, easing: 'cubic-bezier(0.23, 1, 0.32, 1)', fill: 'forwards' };

    let data = null, at = 0, front = 0, busy = false;
    const build = async slide => {
      const p = data[at];
      const r = reel.getBoundingClientRect();
      const { grid, imgs } = heroGrid(p, Math.max(r.width, innerWidth), Math.max(r.height, innerHeight), at);
      await Promise.all(imgs.map(im => im.decode()));
      slide.replaceChildren(grid);
    };
    const show = async () => {
      if (busy || !data) return;
      busy = true;
      const back = slides[1 - front];
      back.classList.remove('is-prev'); // hidden at once, ready to be uncovered
      try { await build(back); } catch (e) { at = (at + 1) % data.length; busy = false; return; }
      // The old slide stays put underneath; the new one is wiped in over it, left to right, settling a touch.
      slides[front].classList.replace('is-on', 'is-prev');
      back.getAnimations().forEach(a => a.cancel());
      back.classList.add('is-on');
      back.animate([{ maskPosition: '100% 0', webkitMaskPosition: '100% 0' }, { maskPosition: '0% 0', webkitMaskPosition: '0% 0' }], WIPE);
      back.firstChild.animate([{ transform: 'scale(1.03)' }, { transform: 'none' }], SETTLE);
      front = 1 - front;
      if (cap) {
        const p = data[at];
        cap.href = p.files ? 'work' : `work/${p.slug}`;
        cap.replaceChildren(Object.assign(document.createElement('b'), { textContent: NAMES[p.slug] || p.slug }));
        num.replaceChildren(Object.assign(document.createElement('b'), { textContent: String(at + 1) }), ` / ${data.length}`);
      }
      at = (at + 1) % data.length;
      // Fetch the next project's pictures while this one shows (the same sizes the slide will ask for).
      { const r = reel.getBoundingClientRect(); heroGrid(data[at], Math.max(r.width, innerWidth), Math.max(r.height, innerHeight), at); }
      busy = false;
    };
    // Review H2: flagship work first, one slide per project (the mixed 'web' set repeated projects).
    const TIER = ['ohw-dashboard', 'kebabco-brand', 'zaytoun-brand', 'snapsolutions-platform', 'purplebird-brand', 'cei-brand',
      'adroit-templates', 'ohw-brand', 'ipas-booklet'];
    fetch('img/reel/hero.json').then(r => r.json()).then(d => { data = d.filter(x => TIER.includes(x.slug)).sort((a, b) => TIER.indexOf(a.slug) - TIER.indexOf(b.slug)); show(); });
    setInterval(() => { if (reelOn && !reelPaused && !reelHeld && !document.hidden) show(); }, 1400);
  }

  // A mosaic for a card of W x H px: a few pictures big (the project's cover first), the rest as small
  // tiles filling every cell left. Cells are about square. The bigs have fixed places: the first at the
  // top left (3 x 3 on wide grids, else 2 x 2), the second at the bottom right, a third at the bottom left.
  // Of the grids that work, prefer two or three bigs, then few pictures left out (a large project may
  // lose a few small tiles); cells left over after the last tile, on its row, are filled by widening it.
  const mosaic = (p, W, H) => {
    const n = p.pics.length;
    const plan = (C, R, F) => {
      const s1 = C >= 6 && R >= 4 ? 3 : 2;
      const spots = [[0, 0, s1], [R - 2, C - 2, 2], [R - 2, 0, 2]].slice(0, F);
      const used = Array.from({ length: R }, () => Array(C).fill(false));
      for (const [r, c, z] of spots) {
        if (r < 0 || c < 0 || r + z > R || c + z > C) return null;
        for (let y = r; y < r + z; y++) for (let x = c; x < c + z; x++) { if (used[y][x]) return null; used[y][x] = true; }
      }
      const free = [];
      for (let y = 0; y < R; y++) for (let x = 0; x < C; x++) if (!used[y][x]) free.push([y, x]);
      const m = n - F;
      if (m >= free.length) return { C, R, spots, free, cells: free.map(f => [...f, 1]), drop: m - free.length };
      // Fewer pictures than cells: widen the last ones along their row, if the spare cells follow them.
      const cells = free.slice(0, m).map(f => [...f, 1]);
      for (const [y, x] of free.slice(m)) {
        const last = cells[cells.length - 1];
        if (!last || last[0] !== y || last[1] + last[2] !== x) return null;
        last[2]++;
      }
      return { C, R, spots, free, cells, drop: 0 };
    };
    let best = null;
    for (let C = 3; C <= 9; C++) {
      const R = Math.max(3, Math.round(C * H / W));
      for (let F = 1; F <= Math.min(3, n); F++) {
        const L = plan(C, R, F);
        if (!L) continue;
        // Bigs matter most; a few small tiles may be left out of a large project; widened tiles look odd.
        const spare = L.cells.reduce((s, c) => s + c[2] - 1, 0);
        const score = Math.abs(F - (n > 8 ? 3 : 2)) * 3 + L.drop * 0.6 + spare + Math.max(0, L.cells.length - 18) * 0.2;
        if (!best || score < best.score) best = { ...L, F, score };
      }
    }
    if (!best) return projectGrid(p, W, H).grid;
    const { C, R, F, spots, cells } = best;
    // Big: for a project, the cover (last in the list), then the first picture and one from the middle;
    // for a set, its first pictures (listed best first). Small: the rest, in order.
    const bigs = (p.files ? [0, 1, 2] : [n - 1, 0, Math.floor(n / 2)]).filter((v, k, a) => a.indexOf(v) === k).slice(0, F);
    const smalls = [...Array(n).keys()].filter(i => !bigs.includes(i)).slice(0, cells.length);
    const dpr = Math.min(2, devicePixelRatio || 1), cell = W / C;
    const grid = document.createElement('div');
    grid.className = 'dot__mosaic';
    grid.style.gridTemplateColumns = `repeat(${C}, 1fr)`;
    grid.style.gridTemplateRows = `repeat(${R}, 1fr)`;
    const put = (i, r, c, w, h) => {
      const im = new Image();
      im.alt = ''; im.decoding = 'async';
      im.style.gridArea = `${r + 1} / ${c + 1} / span ${h} / span ${w}`;
      const [pw, ph] = p.pics[i];
      im.src = picUrl(p, i, Math.max(cell * w, cell * h * pw / ph) * dpr);
      grid.append(im);
    };
    bigs.forEach((i, k) => put(i, spots[k][0], spots[k][1], spots[k][2], spots[k][2]));
    smalls.forEach((i, k) => put(i, cells[k][0], cells[k][1], cells[k][2], 1));
    return grid;
  };

  // The pictures beside "What we do": one card per service, each a mosaic of a project's pictures.
  const gridCards = $$('[data-grid]');
  if (gridCards.length) workData.then(d => {
    for (const card of gridCards) {
      const p = d.find(x => x.slug === card.dataset.grid);
      const r = card.getBoundingClientRect();
      if (p) card.replaceChildren(mosaic(p, r.width || 4, r.height || 3));
    }
  });

  const mark = $('.ed-mark'), nav = $('.ed-nav'), band = $('.mx-band');
  const hero = $('.mx-hero'), panel = $('.mx-hero__panel');
  const aboutMark = $('.ed-about__mark');
  const scrubs = $$('[data-scrub]').map(el => ({ el, words: $$('.w', el), last: [] }));
  const rolls = $$('[data-roll]').map(el => {
    const stage = $('.mx-roll__stage', el);
    const note = document.createElement('p');
    note.className = 'mx-roll__note';
    note.setAttribute('aria-hidden', 'true');
    stage.append(note);
    const rows = $$('.mx-roll__track li', el);
    return { el, stage, rows, track: $('.mx-roll__track', el), note, notes: rows.map(li => $('p', li)?.textContent || ''),
      count: $('.mx-roll__count b', el), pics: $('.mx-roll__pics', el), strip: $('.mx-roll__strip', el), on: -1, lastO: [],
      // How a project runs: a hand-drawn sketch above each step's paragraph (js/sketches.js).
      art: el.matches('.mx-process') && window.SolerticSketches ? window.SolerticSketches.attach(el, note) : null };
  });
  // Phones: the What we do titles sit in a line; tapping one goes to it.
  for (const r of rolls) r.rows.forEach((li, j) => li.addEventListener('click', () => {
    if (!r.flat || !r.pin) return;
    scrollTo({ top: r.pin.start + (r.pin.end - r.pin.start) * j / Math.max(1, r.n - 1) + 2, behavior: 'smooth' });
  }));
  // The two doors: the dot rests as their title's full stop and fills the door under the pointer.
  const doorStop = $('.mx-doors__stop'), doors = $$('.mx-door');
  let doorOn = null, doorLast = null, doorK = 0;
  const gallery = $('.ed-gallery');
  const items = $$('.ed-gallery__items li').map(el => {
    const d = parseFloat(el.style.getPropertyValue('--d')) || 1;
    if (d < 0.75) el.dataset.deep = '';
    if (d >= 1.1) el.dataset.near = '';
    return { el, d, y: parseFloat(el.style.getPropertyValue('--y')) / 100 || 0 };
  });
  const capsImg = $('[data-reveal]');
  const footMark = $('.ed-footer__mark');
  const pill = $('.ed-pill'), pillLabel = $('.ed-pill__label'), pillNext = $('.ed-pill__next');

  // --- Measure ---------------------------------------------------------------------------
  let vh = innerHeight, vw = innerWidth, maxScroll = 0;
  const L = {};
  let stops = [];
  const docTop = el => el.getBoundingClientRect().top + scrollY;
  const pinOf = section => ({ start: docTop(section), end: docTop(section) + Math.max(1, section.offsetHeight - vh) });
  const inStage = (el, stage) => {
    const r = el.getBoundingClientRect(), s = stage.getBoundingClientRect();
    return { x: r.left, y: r.top - s.top, w: r.width, h: r.height };
  };

  function measure() {
    vh = innerHeight; vw = innerWidth;
    L.zone = reel && heroZone();
    if (reel) reel.classList.toggle('dot__reel--top', !!L.zone);
    maxScroll = Math.max(0, html.scrollHeight - vh);
    const heroPin = { start: 0, end: Math.max(1, hero.offsetHeight - vh) };
    L.hero = { len: heroPin.end, r: Math.min(18, Math.max(10, vw * 0.012)) };

    for (const s of scrubs) { s.top = docTop(s.el); s.h = s.el.offsetHeight; }
    for (const r of rolls) {
      r.pin = pinOf(r.el);
      r.n = r.rows.length;
      r.row = r.rows[0].offsetHeight;
      r.frameH = r.pics ? r.pics.offsetHeight : 0;
      // What we do on phones: titles in a line, pictures that cross-fade (css/mix.css), nothing slides.
      r.flat = r.el.id === 'services' && matchMedia('(max-width: 760px)').matches;
      if (r.flat) { r.track.style.transform = ''; if (r.strip) r.strip.style.transform = ''; }
    }
    if (gallery) {
      L.gal = pinOf(gallery);
      if (matchMedia('(max-width: 760px)').matches) {
        // Phones: two lanes, filled in order like a masonry wall (each card goes under the shorter
        // lane), all moving at one pace. Cards keep a gap, so neither cards nor captions collide,
        // and there is always a card coming, so no long empty stretches.
        const lanes = [0, vh * 0.2], GAP = 40;
        for (const it of items) {
          if (it.el.matches('[data-deep]')) { it.h = 0; it.base = -9999; it.k = 1; continue; }
          const k = lanes[0] <= lanes[1] ? 0 : 1;
          it.el.dataset.lane = k;
          it.h = it.el.offsetHeight;
          it.base = vh * 0.8 + lanes[k];
          lanes[k] += it.h + GAP;
          it.k = 1;
        }
      } else {
        for (const it of items) { delete it.el.dataset.lane; it.h = it.el.offsetHeight; it.base = vh * (0.95 + it.y); }
        // One shared pace, scaled by depth: the slowest card just leaves the top as the stage ends,
        // so cards keep their order and spacing instead of bunching up at the end.
        const dMin = Math.min(...items.map(it => it.d));
        for (const it of items) it.k = it.d / dMin;
      }
      L.galSpan = Math.max(...items.map(it => it.base + it.h + 40));
    }
    if (capsImg) L.caps = docTop(capsImg);
    L.foot = { top: docTop(footMark), h: footMark.offsetHeight };
    L.tones = $$('[data-tone]').map(el => ({ top: docTop(el), bottom: docTop(el) + el.offsetHeight, tone: el.dataset.tone }));
    L.places = $$('[data-pill]').map(el => ({ top: docTop(el), label: el.dataset.pill }));
    L.footTop = docTop($('.ed-footer'));

    // The dot's stops, in page order.
    const full = { x: 0, y: 0, w: vw, h: vh, r: 0 };
    const free = (el, at, r = null) => {
      const b = el.getBoundingClientRect();
      return { el, at, pinned: false, rest: { x: b.left, y: b.top + scrollY - at, w: b.width, h: b.height, r: r ?? b.width * 0.14 } };
    };
    const pinned = (rect, at, pin, kind) => ({ at, pinned: true, pin, kind, rest: rect });
    stops = []; L.offs = [];
    stops.push(pinned({ x: panel.offsetLeft, y: panel.offsetTop, w: panel.offsetWidth, h: panel.offsetHeight, r: L.hero.r }, 0, heroPin, 'hero'));
    stops.push(pinned(full, L.hero.len * 0.85, heroPin, 'expand'));
    const stopsIn = $$('.mx-stop').filter(el => el !== doorStop);
    // It reaches the title as the doors come into view and stays there while they pass.
    if (doorStop) stops.push({ ...free(doorStop, docTop(doorStop) - vh * 0.3), hold: $('.mx-doors__grid').offsetHeight * 0.9 });
    L.doors = doors.map(el => ({ el, x: el.getBoundingClientRect().left, top: docTop(el), w: el.offsetWidth, h: el.offsetHeight, r: parseFloat(getComputedStyle(el).borderTopLeftRadius) || 0 }));
    // About: the dot settles behind the S (which turns white on it), then goes on to the statement's full stop.
    if (aboutMark) stops.push({ ...free(aboutMark, docTop(aboutMark) - vh * 0.55), hold: vh * 0.2 });
    // The About statement (if the page has one) and From Solertic are found by name; the rest of the
    // titles (Why Solertic, Popular Starting Points, Questions) follow in page order.
    const statement = $('.ed-about .mx-stop'), worksStop = $('#gallery-title .mx-stop');
    if (statement) stops.push(free(statement, docTop(statement) - vh * 0.6));
    const svc = rolls[0], marker = $('.mx-roll__marker', svc.el);
    const mr = inStage(marker, svc.stage);
    const mRect = { ...mr, r: mr.w * 0.14 };
    stops.push(pinned(mRect, svc.pin.start, svc.pin), pinned(mRect, svc.pin.end, svc.pin));
    if (gallery) {
      const gStage = $('.ed-gallery__stage');
      const gr = inStage(worksStop, gStage);
      // The gallery title is centred with a transform; at the pinned moment the stage sits at the top.
      const gRect = { ...gr, r: gr.w * 0.14 };
      stops.push(pinned(gRect, L.gal.start + (L.gal.end - L.gal.start) * 0.06, L.gal), pinned(gRect, L.gal.end, L.gal));
    } else {
      // From Solertic: the dot is the title's full stop and rides up with it for a while; then it
      // fades out while the picture grid passes, so it never sits on a picture, and comes back for
      // the next section.
      const t = free(worksStop, docTop(worksStop) - vh * 0.6), hold = vh * 0.3;
      stops.push({ ...t, hold });
      const grid = $('.mx-works__grid');
      if (grid) (L.offs ||= []).push({ a: t.at + hold, b: docTop(grid) + grid.offsetHeight - vh * 0.08 });
    }
    const pro = rolls[1];
    stops.push(pinned(full, pro.pin.start, pro.pin), pinned(full, pro.pin.end, pro.pin));
    // Why Solertic, Popular starting points and Questions: the dot rests as each title's full stop.
    for (const el of stopsIn.filter(el => el !== statement && el !== worksStop)) stops.push(free(el, docTop(el) - vh * 0.6));
    const contact = $('.mx-contact');
    // The dot holds the whole contact section until it is mostly scrolled past.
    stops.push({ ...free(contact, docTop(contact), 0), hold: Math.max(0, contact.offsetHeight - vh * 0.45) });
    const svg = $('svg', footMark);
    const svgTop = docTop(footMark) + parseFloat(getComputedStyle(footMark).paddingTop) - maxScroll;
    stops.push({ at: maxScroll, pinned: false, rest: wordmarkDot(svg.getBoundingClientRect().left, svgTop, svg.getBoundingClientRect().width) });

    for (let i = 1; i < stops.length; i++) stops[i].at = Math.max(stops[i].at, stops[i - 1].at + 1);
    stops[stops.length - 1].at = Math.max(stops[stops.length - 1].at, maxScroll);
    for (let i = stops.length - 2; i >= 0; i--) stops[i].at = Math.min(stops[i].at, stops[i + 1].at - 1);
  }

  // Where a stop's surface has moved on screen between the smoothed scroll (sy)
  // and the real one (y): the page moves with scroll; a stuck stage does not.
  const offsetAt = (s, y) => s.pinned ? -(y - Math.min(Math.max(y, s.pin.start), s.pin.end)) : -y;
  const shiftOf = (s, sy, y) => offsetAt(s, y) - offsetAt(s, sy);

  function dotAt(sy, y) {
    const first = stops[0], last = stops[stops.length - 1];
    const follow = (s, d) => s.pinned ? s.rest : { ...s.rest, y: s.rest.y - d };
    let rc, shift;
    if (sy <= first.at) { rc = follow(first, sy - first.at); shift = shiftOf(first, sy, y); }
    else if (sy >= last.at) { rc = follow(last, sy - last.at); shift = shiftOf(last, sy, y); }
    else {
      let i = 0;
      while (sy >= stops[i + 1].at) i++;
      const a = stops[i], b = stops[i + 1];
      const len = b.at - a.at, d = sy - a.at;
      if (b.kind === 'expand') {
        // The opening: the dot-hero grows to the full screen with the wordmark's move.
        rc = mixRect(a.rest, b.rest, inOut(clamp01(d / len)));
        shift = shiftOf(a, sy, y);
      } else {
        const hold = a.kind === 'expand' ? 0 : a.hold != null ? Math.min(a.hold, len * 0.85) : Math.min(vh * 0.06, len * 0.1);
        if (d <= hold) { rc = follow(a, d); shift = shiftOf(a, sy, y); }
        else {
          const t = clamp01((d - hold) / ((len - hold) * (a.kind === 'expand' ? 0.7 : 1)));
          rc = travel(follow(a, hold), b.rest, t);
          shift = lerp(shiftOf(a, sy, y), shiftOf(b, sy, y), t);
        }
      }
    }
    return { ...rc, y: rc.y + shift, base: rc.y };
  }

  const paint = rc => {
    dot.style.transform = `translate3d(${rc.x.toFixed(2)}px, ${rc.y.toFixed(2)}px, 0)`;
    dot.style.width = `${Math.max(0, rc.w).toFixed(2)}px`;
    dot.style.height = `${Math.max(0, rc.h).toFixed(2)}px`;
    // Brand: squares round at 14% of their width, to the nearest whole pixel.
    dot.style.borderRadius = `${Math.max(0, Math.round(rc.r))}px`;
  };

  // --- One frame ---------------------------------------------------------------------------
  const set = (el, prop, v) => { if (el._c?.[prop] !== v) { (el._c ||= {})[prop] = v; el.style.setProperty(prop, v); } };
  let prev = null, vel = { x: 0, y: 0 }, isAbove = null, isOff = false;

  function draw(sy, y, dt) {
    // Opening: the dot-hero grows to the full screen as you scroll (the logo is already in the header).
    const e = inOut(clamp01(sy / (L.hero.len * 0.85)));
    // The navy ground goes once the dot covers the whole screen, so the page
    // behind it is white when the dot shrinks away.
    band.style.visibility = e > 0.999 ? 'hidden' : '';
    // The reel holds through the hero, then gives way to the blue as the dot shrinks away.
    if (reel) {
      if (L.zone) set(reel, '--pics', `${((L.zone.rest + (L.zone.full - L.zone.rest) * e) * 100).toFixed(2)}%`);
      const k = +(1 - clamp01((sy - L.hero.len) / (vh * 0.35))).toFixed(3);
      if (k !== reelK) { reelK = k; reel.style.opacity = k; reel.style.visibility = k > 0 ? '' : 'hidden'; }
      reelOn = k > 0;
    }

    for (const s of scrubs) {
      const p = (vh * 0.88 - (s.top - sy)) / (s.h + vh * 0.24);
      const n = s.words.length;
      for (let i = 0; i < n; i++) {
        const o = (0.16 + 0.84 * clamp01(p * n * 1.08 - i)).toFixed(2);
        if (s.last[i] !== o) { s.last[i] = o; s.words[i].style.setProperty('--o', o); }
      }
    }

    // Rolls: the titles move up a row at a time, resting on each.
    for (const r of rolls) {
      const p = clamp01((sy - r.pin.start) / (r.pin.end - r.pin.start));
      const raw = p * (r.n - 1);
      const i = Math.min(r.n - 2, Math.floor(raw));
      const f = i + inOut(clamp01(raw - i));
      if (!r.flat) {
        r.track.style.transform = `translate3d(0, ${(-(f * r.row) - r.row / 2).toFixed(1)}px, 0)`;
        r.rows.forEach((li, j) => {
          const o = (1 - 0.5 * clamp01(Math.abs(j - f))).toFixed(2);
          if (r.lastO[j] !== o) { r.lastO[j] = o; li.style.setProperty('--o', o); }
        });
        if (r.strip) r.strip.style.transform = `translate3d(0, ${(-(r.n - 1 - f) * r.frameH).toFixed(1)}px, 0)`;
      }
      const on = Math.round(f);
      if (on !== r.on) {
        const first = r.on < 0;
        r.on = on;
        // The title in view, and its picture (the strip runs in reverse order).
        r.rows.forEach((li, j) => li.classList.toggle('is-on', j === on));
        // Phones: the title row is wider than the screen, so slide the title in view to the left.
        if (r.flat) { const win = r.track.parentElement, li = r.rows[on]; win.scrollTo({ left: Math.max(0, li.offsetLeft - r.rows[0].offsetLeft), behavior: first ? 'auto' : 'smooth' }); }
        if (r.strip) [...r.strip.children].forEach((c, j) => c.classList.toggle('is-on', j === r.n - 1 - on));
        r.count.textContent = on + 1;
        r.art?.show(on);
        if (first) r.note.textContent = r.notes[on];
        else {
          r.note.classList.add('is-swapping');
          clearTimeout(r.t);
          r.t = setTimeout(() => { r.note.textContent = r.notes[on]; r.note.classList.remove('is-swapping'); }, 150);
        }
      }
    }

    if (L.gal) {
      const p = clamp01((sy - L.gal.start) / (L.gal.end - L.gal.start));
      for (const it of items) {
        const travelPx = p * L.galSpan * it.k;
        it.el.style.transform = `translate3d(0, ${(it.base - travelPx).toFixed(1)}px, 0)`;
      }
    }
    if (capsImg) {
      const p = out(clamp01((vh - (L.caps - sy)) / (vh * 0.85)));
      set(capsImg, '--ri', `${lerp(12, 0, p).toFixed(2)}%`);
      set(capsImg, '--rs', lerp(1.14, 1, p).toFixed(4));
    }
    {
      const p = out(clamp01((vh - (L.foot.top - sy)) / L.foot.h));
      set(footMark, '--fy', `${lerp(45, 0, p).toFixed(2)}%`);
    }

    // The dot. While small it stretches a touch along its own travel
    // (measured against what it rides on, so plain scrolling doesn't count).
    const rc = dotAt(sy, y);
    const ref = { x: rc.x + rc.w / 2, y: rc.base + rc.h / 2 };
    if (prev && dt) {
      const k = 1 - Math.exp(-dt / 0.06);
      vel.x += ((ref.x - prev.x) / dt - vel.x) * k;
      vel.y += ((ref.y - prev.y) / dt - vel.y) * k;
    }
    prev = ref;
    const small = rc.w < 160 && rc.h < 160;
    const speed = Math.hypot(vel.x, vel.y);
    if (small && speed > 40) {
      const s = Math.min(0.2, speed / 9000);
      const fx = 1 + s * Math.abs(vel.x) / speed, fy = 1 + s * Math.abs(vel.y) / speed, n = Math.sqrt(fx * fy);
      const w = rc.w * fx / n, h = rc.h * fy / n;
      rc.x -= (w - rc.w) / 2; rc.y -= (h - rc.h) / 2; rc.w = w; rc.h = h;
    }
    // A door under the pointer: the dot leaves its path and fills it (and comes back after).
    const goal = doorOn ? 1 : 0;
    doorK = dt ? doorK + (goal - doorK) * (1 - Math.exp(-dt / 0.1)) : goal;
    if (Math.abs(goal - doorK) < 0.001) doorK = goal;
    const dk = doorK;
    const dd = L.doors && L.doors.find(d => d.el === (doorOn || doorLast));
    if (dd && dk > 0) {
      const e = inOut(dk);
      const target = { x: dd.x, y: dd.top - y, w: dd.w, h: dd.h, r: dd.r };
      Object.assign(rc, mixRect(rc, target, e));
    }
    paint(rc);
    const settling = goal !== doorK;
    const above = small && !(dd && dk > 0.02);
    if (above !== isAbove) { dot.style.zIndex = above ? 3 : ''; isAbove = above; }
    const off = (L.offs || []).some(o => sy > o.a && sy < o.b);
    if (off !== isOff) { dot.style.filter = off ? 'opacity(0)' : ''; isOff = off; }
    return settling ? Math.max(speed, 2) : speed;
  }

  // Header colour and the pill follow the real scroll.
  let tone = null, place = -1, heroInk = null;
  const heroText = [$('.mx-hero__title'), $('.mx-slides__bar')].filter(Boolean);
  let markOn = null;
  function chrome(y) {
    let t;
    // The About S is white while the dot covers it, navy otherwise.
    if (aboutMark) {
      const d = dot.getBoundingClientRect(), b = aboutMark.getBoundingClientRect();
      const ix = Math.max(0, Math.min(d.right, b.right) - Math.max(d.left, b.left)), iy = Math.max(0, Math.min(d.bottom, b.bottom) - Math.max(d.top, b.top));
      const on = ix * iy > b.width * b.height * 0.8;
      if (on !== markOn) { markOn = on; aboutMark.classList.toggle('is-on', on); }
    }
    // The hero text is white while the reel or the blue is behind it. Once the dot shrinks off it (white
    // page) it turns navy, with a navy button.
    if (heroText.length) {
      const d = dot.getBoundingClientRect(), b = heroText[0].getBoundingClientRect();
      const ix = Math.max(0, Math.min(d.right, b.right) - Math.max(d.left, b.left)), iy = Math.max(0, Math.min(d.bottom, b.bottom) - Math.max(d.top, b.top));
      const ink = !reel || ix * iy > b.width * b.height * 0.97 ? 'light' : 'dark';
      if (ink !== heroInk) { heroInk = ink; for (const el of heroText) el.classList.toggle('is-ink', ink === 'dark'); }
    }
    if (y < L.hero.len) {
      // Over the reel the header is white; once the panel shrinks off the top of the screen the
      // page behind the header is white again, so the header goes dark with it.
      const d = dot.getBoundingClientRect();
      const covered = d.top < 8 && d.left < 8 && d.right > vw - 8;
      t = reel ? (y < L.hero.len * 0.85 || covered ? 'dark' : 'light') : inOut(clamp01(y / (L.hero.len * 0.85))) < 0.82 ? 'dark' : 'blue';
    }
    else t = L.tones.findLast(r => y + 36 >= r.top && y + 36 < r.bottom)?.tone || 'light';
    if (t !== tone) {
      html.classList.toggle('tone-dark', t === 'dark' || t === 'black'); html.classList.toggle('tone-black', t === 'black');
      html.classList.toggle('tone-blue', t === 'blue');
      tone = t;
    }
    html.classList.toggle('mx-head-solid', y >= L.hero.len - 1);
    let idx = 0;
    for (let i = 0; i < L.places.length; i++) if (L.places[i].top - y <= vh * 0.5) idx = i;
    if (idx !== place) {
      place = idx;
      const label = L.places[idx].label;
      pillLabel.classList.add('is-swapping');
      clearTimeout(pillLabel._t);
      pillLabel._t = setTimeout(() => { pillLabel.textContent = label; pillLabel.classList.remove('is-swapping'); }, 150);
    }
    // Phones: the bar under the slides sits where the pill would, so the pill waits until the hero is past.
    pill.classList.toggle('is-on', y > L.hero.len * (vw <= 760 ? 1 : 0.7) && y + vh * 0.85 < L.footTop);
  }
  pillNext.addEventListener('click', () => {
    const next = L.places.find(p => p.top > scrollY + 8);
    if (next) scrollTo({ top: next.top, behavior: 'smooth' });
  });

  // --- Smoothed scroll -------------------------------------------------------------------------
  const SMOOTH = 0.15;
  let sy = scrollY, sv = 0, last = 0, running = false;
  function tick(now) {
    const dt = Math.min(0.05, Math.max(0.001, (now - last) / 1000 || 0.016));
    last = now;
    const y = scrollY;
    if (Math.abs(y - sy) > vh * 1.2) { sy = y - Math.sign(y - sy) * vh * 1.2; sv = 0; }
    const omega = 2 / SMOOTH, x = omega * dt, decay = 1 / (1 + x + 0.48 * x * x + 0.235 * x * x * x);
    const change = sy - y, temp = (sv + omega * change) * dt;
    sv = (sv - omega * temp) * decay;
    sy = y + (change + temp) * decay;
    if (Math.abs(sy - y) < 0.05 && Math.abs(sv) < 0.5) { sy = y; sv = 0; }
    const speed = draw(sy, y, dt);
    chrome(y);
    running = sy !== y || speed > 1;
    if (running) requestAnimationFrame(tick);
  }
  const request = () => { if (!running) { running = true; last = performance.now(); requestAnimationFrame(tick); } };
  const remeasure = () => { measure(); sy = scrollY; sv = 0; prev = null; vel = { x: 0, y: 0 }; draw(sy, scrollY, 0); chrome(scrollY); };

  function start() {
    remeasure();
    for (const d of doors) {
      const on = () => { doorOn = d; doorLast = d; request(); };
      const off = () => { if (doorOn === d) doorOn = null; request(); };
      d.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') on(); });
      d.addEventListener('pointerleave', off);
      d.addEventListener('focus', on);
      d.addEventListener('blur', off);
    }
    addEventListener('scroll', request, { passive: true });
    // The opening in single scrolls: the first scroll down from the top glides the page by itself until
    // the slides fill the screen; the next one glides on to We Work With (its client line first).
    // Scrolling up goes back the same steps. Input waits while it moves.
    const doorsTitle = $('#doors-title'), landAt = $('.mx-proof') || doorsTitle;
    if (doorsTitle) {
      const land = () => Math.max(0, Math.round(docTop(landAt) - (parseFloat(getComputedStyle(html).scrollPaddingTop) || 0) - 24));
      const KEYS = [' ', 'ArrowDown', 'ArrowUp', 'PageDown', 'PageUp', 'Home', 'End'];
      const hold = e => e.preventDefault();
      const holdKeys = e => { if (KEYS.includes(e.key)) e.preventDefault(); };
      let gliding = false, lastY = scrollY, touching = false, lastInput = 0;
      // A glide starts only from the visitor's own scrolling (wheel, finger, keys), never from momentum
      // left over after a glide, the bounce at the top, or the browser bar showing and hiding.
      const input = () => { lastInput = performance.now(); };
      addEventListener('wheel', input, { passive: true });
      addEventListener('touchstart', () => { touching = true; input(); }, { passive: true });
      addEventListener('touchmove', input, { passive: true });
      addEventListener('touchend', () => { touching = false; input(); }, { passive: true });
      addEventListener('keydown', e => { if (KEYS.includes(e.key)) input(); });
      const glide = to => {
        gliding = true;
        const from = scrollY, t0 = performance.now(), dur = Math.min(1400, 700 + Math.abs(to - from) * 0.35);
        addEventListener('wheel', hold, { passive: false });
        addEventListener('touchmove', hold, { passive: false });
        addEventListener('keydown', holdKeys);
        const step = now => {
          const t = Math.min(1, (now - t0) / dur);
          scrollTo({ top: from + (to - from) * inOut(t), behavior: 'instant' });
          if (t < 1) { requestAnimationFrame(step); return; }
          removeEventListener('wheel', hold); removeEventListener('touchmove', hold); removeEventListener('keydown', holdKeys);
          lastY = scrollY;
          setTimeout(() => { gliding = false; lastY = scrollY; lastInput = 0; }, 450);
        };
        requestAnimationFrame(step);
      };
      // Resting points: the top, the slides at full screen, then We Work With. A scroll between two of
      // them glides on to the next one in its direction.
      addEventListener('scroll', () => {
        if (gliding) return;
        const y = scrollY, end = land(), down = y > lastY;
        lastY = y;
        if (y <= 0 || y >= end - 1) return;
        if (!touching && performance.now() - lastInput > 250) return;
        const full = Math.min(end - 1, Math.round(L.hero.len * 0.85));
        const pts = [0, full, end];
        glide(down ? pts.find(p => p > y + 1) ?? end : [...pts].reverse().find(p => p < y - 1) ?? 0);
      }, { passive: true });
    }
    // "From the studio": scrolling down into it and stopping part way, the page moves on quickly by
    // itself until the gallery fills the screen with its title in the middle.
    if (gallery && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
      let snapT = 0, lastY = scrollY, down = false, snapping = false;
      addEventListener('scroll', () => {
        down = scrollY > lastY; lastY = scrollY;
        clearTimeout(snapT);
        if (snapping) return;
        snapT = setTimeout(() => {
          const top = L.gal.start - scrollY;
          if (!down || top < vh * 0.06 || top > vh * 0.82) return;
          snapping = true;
          scrollTo({ top: L.gal.start, behavior: 'smooth' });
          setTimeout(() => { snapping = false; }, 700);
        }, 120);
      }, { passive: true });
    }
    addEventListener('resize', remeasure);
    new ResizeObserver(remeasure).observe(document.body);
    document.fonts?.ready.then(remeasure);
    addEventListener('load', remeasure);
    // Gallery cards are stacked by their heights (phones), so measure again as each picture arrives
    // (lazy pictures load late; before that a card is only as tall as its caption).
    let galT = 0;
    for (const it of items) it.el.querySelector('img')?.addEventListener('load', () => { clearTimeout(galT); galT = setTimeout(remeasure, 60); });
  }

  // --- Intro ---------------------------------------------------------------------------------
  // About 1.3 s, once a session (?intro replays it; any click, key, wheel or touch skips to the end):
  //   on navy, the letters rise one by one in the middle of the screen and the square drops onto the
  //   i; then the wordmark flies into its place in the header while the dot-hero, already showing the
  //   work, rises in from below, and the nav comes in as the logo lands.
  function intro() {
    scrollTo(0, 0);
    measure();
    const EASE = 'cubic-bezier(0.16, 1, 0.3, 1)', FLY = 'cubic-bezier(0.77, 0, 0.175, 1)';
    const easeExpo = bezier(0.16, 1, 0.3, 1);
    const svg = $('svg', mark), letters = $$('.mx-l', svg), idot = $('.mx-idot', svg), menu = $('.ed-menu');
    const r = mark.getBoundingClientRect();
    const bigW = Math.min(vw * (vw < 760 ? 0.8 : 0.56), 1000), k = bigW / r.width;
    const big = `translate(${((vw - bigW) / 2 - r.left).toFixed(1)}px, ${((vh - r.height * k) / 2 - r.top).toFixed(1)}px) scale(${k.toFixed(4)})`;
    const anims = [], timers = [];
    let raf = 0, done = false;
    const A = (el, kf, o) => { const a = el.animate(kf, { fill: 'both', ...o }); anims.push(a); return a; };
    const at = (ms, fn) => timers.push(setTimeout(fn, ms));
    const rest = stops[0].rest;
    const below = { ...rest, y: vh + 8 };

    mark.style.transform = big;
    paint(below);
    letters.forEach((el, j) => A(el, [{ transform: 'translateY(105%)' }, { transform: 'none' }], { duration: 520, delay: 60 + j * 32, easing: EASE }));
    const dropAt = 60 + (letters.length - 1) * 32 + 240;
    A(idot, [{ opacity: 0, transform: 'translateY(-140%)' }, { opacity: 1, transform: 'none' }], { duration: 300, delay: dropAt, easing: EASE });
    const flyAt = dropAt + 240;
    at(flyAt, () => {
      A(mark, [{ transform: big }, { transform: 'none' }], { duration: 560, easing: FLY });
      mark.style.transform = '';
      // The dot-hero rises in from below with the work already in it.
      const t0 = performance.now() + 60, D = 640;
      const rise = now => {
        const t = clamp01((now - t0) / D);
        paint(mixRect(below, rest, easeExpo(t)));
        if (t < 1 && !done) raf = requestAnimationFrame(rise);
      };
      raf = requestAnimationFrame(rise);
      for (const el of $$('.mx-hero__title, .mx-slides__bar')) A(el, [{ opacity: 0, transform: 'translateY(12px)' }, { opacity: 1, transform: 'none' }], { duration: 600, delay: 320, easing: EASE });
      // The nav: in a quick cascade as the wordmark lands.
      const items = $$('.ed-nav > a').concat(menu ? [menu] : []).filter(el => el.offsetWidth);
      nav.style.visibility = 'visible';
      if (menu) menu.style.visibility = 'visible';
      items.forEach((el, j) => A(el, [{ opacity: 0, transform: 'translateY(-6px)' }, { opacity: 1, transform: 'none' }], { duration: 300, delay: 380 + j * 40, easing: EASE }));
    });
    at(flyAt + 760, () => finish());

    function finish() {
      if (done) return;
      done = true;
      cancelAnimationFrame(raf);
      timers.forEach(clearTimeout);
      for (const t of ['pointerdown', 'keydown', 'wheel', 'touchstart']) window.removeEventListener(t, skip);
      mark.style.transform = '';
      nav.style.visibility = '';
      if (menu) menu.style.visibility = '';
      html.classList.toggle('mx-intro', false);
      anims.forEach(x => x.cancel());
      try { sessionStorage.setItem('solertic-mix-intro', '1'); } catch (e) {}
      start();
    }
    const skip = () => finish();
    for (const t of ['pointerdown', 'keydown', 'wheel', 'touchstart']) window.addEventListener(t, skip, { passive: true });
  }

  if (html.classList.contains('mx-intro')) intro(); else start();
})();
