// Mixed route, the homepage (index.html): the editorial layout, with the blue dot travelling it.
//
// One smoothed scroll value (a critically damped spring) drives everything:
//   - the dot-hero, full screen, shrinking away (the opening itself runs by time: see intro)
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
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || /[?&]static\b/.test(location.search)) {
    html.classList.remove('mx-intro');
    // The menu is white over the shaded pictures, navy past them.
    const hero = document.querySelector('.mx-hero');
    if (hero) new IntersectionObserver(e => html.classList.toggle('tone-dark', e.at(-1).isIntersecting), { rootMargin: '-36px 0px -94% 0px' }).observe(hero);
    return;
  }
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

  // --- Project grids: every picture of a project, edge to edge in rows (the pictures
  // beside "What we do"). Sizes come from img/reel/reel.json, made by source/build_reel.py.
  const phone = matchMedia('(max-width: 760px)').matches;
  const workData = fetch('img/reel/reel.json?v=2d85501e').then(r => r.json());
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
  // The space above the headline, as a share of the screen's height.
  // Null on wide screens, and where too little is left (a phone on its side): then the
  // pictures fill the whole panel.
  const heroZone = () => {
    const h1 = $('.mx-hero__title h1'), stage = $('.mx-hero__stage'), box = $('.mx-hero__panel');
    if (!h1 || !stage || !box || !matchMedia('(max-width: 760px)').matches) return null;
    const title = h1.parentElement; // offsets, not rects: the opening moves the title as it fades in
    const end = title.offsetTop + h1.offsetTop - 20;
    if (end - box.offsetTop < 90) return null;
    return { full: end / stage.offsetHeight, h: end };
  };
  // The open wall of work (js/wall.js) fills the dot while it is the hero.
  const wall = window.SolerticWall, reel = wall ? document.createElement('div') : null;
  let reelK = -1;
  if (reel) { reel.className = 'dot__reel'; reel.append(wall.el); dot.append(reel); }

  // The pictures beside "What we do": one card per service, three large pictures each, chosen for
  // computers and for phones apart (CARDS in source/build_reel.py).
  const gridCards = $$('[data-grid]');
  if (gridCards.length) workData.then(d => {
    for (const card of gridCards) {
      const p = d.find(x => x.slug === card.dataset.grid);
      const r = card.getBoundingClientRect();
      if (p?.plan) {
        const trio = document.createElement('div'), W = r.width || 400, H = r.height || 300;
        trio.className = 'dot__mosaic';
        p.plan[phone ? 'phone' : 'wide'].forEach(({ file, size: [w, h], pos }, i) => {
          const im = new Image(), wide = W * (phone ? (i ? 0.4 : 0.6) : i ? 0.5 : 1), tall = H * (phone && !i ? 1 : 0.52);
          im.alt = ''; im.decoding = 'async'; im.style.objectPosition = pos;
          im.src = picUrl({ files: [file], pics: [[w, h]] }, 0, Math.max(wide, tall * w / h) * Math.min(2, devicePixelRatio || 1));
          trio.append(im);
        });
        card.replaceChildren(trio);
        card.closest('.mx-roll__pics')?.classList.add('has-pics'); // the sky under the menu comes with them
      }
      // Ready to show before the section arrives, so the first scroll to it does not stutter.
      for (const im of $$('img', card)) im.decode?.().catch(() => {});
    }
  });

  // From Solertic: two rows that go round, the top one to the right and the bottom one to the left. Each row
  // is followed by a copy of itself and moves by exactly its own width. They keep going under the pointer, and
  // stop while a piece has the keyboard's focus, off screen, and with the pause button (WCAG 2.2.2).
  const works = $('.mx-home .mx-works');
  if (works) {
    const button = $('.mx-works__pause', works), held = new Set(['away']);
    const loops = $$('.mx-works__row', works).map(row => {
      const own = [...row.children];
      for (const li of own) {
        const copy = li.cloneNode(true), a = $('a', copy);
        copy.setAttribute('aria-hidden', 'true'); a.tabIndex = -1; $('img', copy).alt = '';
        row.append(copy);
      }
      row.classList.add('is-moving');
      const right = row.dataset.way === 'right', ends = ['translate3d(0, 0, 0)', 'translate3d(-50%, 0, 0)'];
      const move = row.animate({ transform: right ? ends.reverse() : ends }, { duration: own.length * (innerWidth < 761 ? 7500 : 8500), iterations: Infinity });
      return { row, right, own, move };
    });
    const hold = (why, yes) => {
      held[yes ? 'add' : 'delete'](why);
      for (const l of loops) if (held.size) l.move.pause(); else l.move.play();
    };
    hold('away', true);
    new IntersectionObserver(([e]) => {
      if (e.isIntersecting) for (const im of $$('img', works)) im.loading = 'eager'; // before they slide in
      hold('away', !e.isIntersecting);
    }, { rootMargin: '30%' }).observe(works);
    const grid = $('.mx-works__grid', works);
    grid.addEventListener('focusin', e => {
      if (!e.target.matches(':focus-visible')) return;
      hold('focus', true);
      // Bring the piece to the logo's left edge.
      const l = loops.find(l => l.row.contains(e.target)), li = e.target.closest('li'), half = l.row.scrollWidth / 2;
      const edge = works.firstElementChild.getBoundingClientRect().left;
      const share = Math.max(0, li.offsetLeft - l.own[0].offsetLeft - edge) / half, time = l.move.effect.getTiming().duration;
      l.move.currentTime = Math.min((l.right ? 1 - share : share) * time, time - 1);
    });
    grid.addEventListener('focusout', () => hold('focus', false));
    button.addEventListener('click', () => {
      const off = button.getAttribute('aria-pressed') !== 'true';
      button.setAttribute('aria-pressed', String(off));
      button.setAttribute('aria-label', off ? 'Play the moving rows' : 'Pause the moving rows');
      hold('button', off);
    });
  }

  // What Our Clients Say: a blue panel goes from one client to the next. It holds a white copy of the list, which moves the
  // other way by as much, so the words change color exactly where the panel passes. It goes to the one under the pointer
  // or with the keyboard's focus, and waits there. On phones the list is a strip, and the one in view is blue.
  const voices = $('.mx-voices');
  if (voices) {
    const stage = $('.mx-voices__stage', voices), list = $('.mx-voices__list', voices), all = [...list.children], button = $('.mx-voices__pause', voices);
    all.forEach((li, i) => li.style.setProperty('--i', i));
    const glass = document.createElement('div'), copy = list.cloneNode(true), held = new Set(['away']), strip = matchMedia('(max-width: 760px)');
    glass.className = 'mx-voices__glass'; glass.setAttribute('aria-hidden', 'true');
    for (const a of $$('a', copy)) a.removeAttribute('href');
    glass.append(copy); stage.append(glass); voices.classList.add('has-glass', 'is-waiting');
    let on = 0, timer = 0;
    const place = how => {
      if (strip.matches) return;
      const s = stage.getBoundingClientRect(), r = all[on].getBoundingClientRect(), x = r.left - s.left, y = r.top - s.top;
      glass.classList.toggle('is-set', how === 'set'); glass.classList.toggle('is-by-hand', how === 'hand');
      if (how === 'set') { Object.assign(glass.style, { width: r.width + 'px', height: r.height + 'px' }); Object.assign(copy.style, { width: s.width + 'px', height: s.height + 'px' }); }
      glass.style.transform = `translate3d(${x}px, ${y}px, 0)`; copy.style.transform = `translate3d(${-x}px, ${-y}px, 0)`;
    };
    // Along the first row and back along the second, so it always moves to the one beside it.
    const path = () => { const n = getComputedStyle(list).gridTemplateColumns.split(' ').length; return all.map((_, i) => { const row = Math.floor(i / n); return row % 2 ? row * n + n - 1 - i % n : i; }); };
    const wait = () => { clearTimeout(timer); if (!held.size && !strip.matches) timer = setTimeout(() => { const p = path(); on = p[(p.indexOf(on) + 1) % p.length]; place(); wait(); }, 4200); };
    const hold = (why, yes) => { held[yes ? 'add' : 'delete'](why); wait(); };
    const choose = li => { const i = all.indexOf(li); if (i >= 0 && i !== on) { on = i; place('hand'); } };
    new ResizeObserver(() => place('set')).observe(stage);
    new IntersectionObserver(([e]) => {
      hold('away', !e.isIntersecting);
      if (e.isIntersecting && voices.classList.contains('is-waiting')) { voices.classList.replace('is-waiting', 'is-told'); }
    }, { threshold: 0.55 }).observe(stage);
    list.addEventListener('pointerover', e => { if (e.pointerType === 'mouse') { hold('pointer', true); choose(e.target.closest('.mx-voice')); } });
    list.addEventListener('pointerleave', () => hold('pointer', false));
    list.addEventListener('focusin', e => { if (e.target.matches(':focus-visible')) { hold('focus', true); choose(e.target.closest('.mx-voice')); } });
    list.addEventListener('focusout', () => hold('focus', false));
    button.addEventListener('click', () => {
      const off = button.getAttribute('aria-pressed') !== 'true';
      button.setAttribute('aria-pressed', String(off));
      button.setAttribute('aria-label', off ? 'Play the moving panel' : 'Pause the moving panel');
      hold('button', off);
    });
    const near = new IntersectionObserver(es => { for (const e of es) e.target.classList.toggle('is-on', e.isIntersecting); }, { root: list, threshold: 0.6 });
    const phones = () => { for (const li of all) { if (strip.matches) near.observe(li); else { near.unobserve(li); li.classList.remove('is-on'); } } place('set'); wait(); };
    strip.addEventListener('change', phones); phones();
  }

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
  // What We Do and How We Work: each title is also a button that goes straight to its step.
  for (const r of rolls) r.rows.forEach((li, j) => {
    const h = $('h3', li), b = document.createElement('button');
    b.type = 'button'; b.className = 'mx-roll__btn';
    b.append(...h.childNodes); h.append(b);
    b.addEventListener('click', () => pager.toStep(r.el, j));
  });
  // Why Solertic: four columns on one screen. On phones they are sheets, one open at a time (css/mix.css): each one waits
  // at the bottom with only its name showing, and slides up over the one before it with the scroll. Only
  // transforms change. Pressing a name opens that sheet.
  const deck = $('.mx-why') && { el: $('.mx-why'), stage: $('.mx-why__stage'), track: $('.mx-why__track'), cards: $$('.mx-why__item'), at: [], on: -1, live: false, seen: false };
  if (deck) {
    deck.el.classList.add('is-drawing');
    deck.cards.forEach((c, j) => $('.mx-why__tab', c).addEventListener('click', () => pager.toStep(deck.el, j)));
  }
  // The two doors: the dot rests as their title's full stop and fills the door under the pointer.
  const doorStop = $('.mx-doors__stop'), doors = $$('.mx-door');
  let doorOn = null, doorLast = null, doorK = 0, doorX = null;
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
  let vh = innerHeight, vw = innerWidth, maxScroll = 0, footRest = 0;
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
    if (reel) { reel.classList.toggle('dot__reel--top', !!L.zone); wall.size(html.clientWidth, vh, L.zone ? L.zone.h + 24 : vh); }
    if (deck) {
      deck.live = matchMedia('(max-width: 760px)').matches;
      deck.el.classList.toggle('is-deck', deck.live);
      deck.pin = pinOf(deck.el);
      deck.at = [];
      if (deck.live) {
        deck.edge = $('.mx-why__tab', deck.cards[0]).offsetHeight;
        deck.size = deck.track.clientHeight;
      } else { deck.on = -1; for (const c of deck.cards) { c.style.transform = ''; c.classList.remove('is-on'); } }
    }
    maxScroll = Math.max(0, html.scrollHeight - vh);
    // Where the scroll rests at the footer. On phones the footer can be a little taller than the screen, by the
    // room under the wordmark, which nobody needs to scroll to: the dot is home before that.
    footRest = Math.max(0, Math.round(maxScroll - parseFloat(getComputedStyle(footMark).paddingBottom)), Math.min(maxScroll, Math.round(docTop(footMark.parentElement))));
    const heroPin = { start: 0, end: Math.max(1, hero.offsetHeight - vh) };
    L.hero = { len: heroPin.end, hold: heroPin.end * 0.3 };

    for (const s of scrubs) { s.top = docTop(s.el); s.h = s.el.offsetHeight; }
    for (const r of rolls) {
      r.pin = pinOf(r.el);
      r.n = r.rows.length;
      r.row = r.rows[0].offsetHeight;
      r.frameH = r.pics ? r.pics.offsetHeight : 0;
      // What we do on phones: titles in a line, pictures that cross-fade (css/mix.css), nothing slides.
      r.flat = r.el.id === 'services' && matchMedia('(max-width: 760px)').matches;
      // On wide screens the line about each service opens under its title: the room it takes, in px.
      r.lines = r.el.id === 'services' && !r.flat ? r.rows.map(li => $('p', li).offsetHeight + 14) : null;
      if (r.flat) for (const li of r.rows) li.style.transform = '';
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
    stops.push(pinned({ x: panel.offsetLeft, y: panel.offsetTop, w: panel.offsetWidth, h: panel.offsetHeight, r: 0 }, 0, heroPin, 'hero'));
    stops.push(pinned(full, L.hero.hold, heroPin, 'expand'));
    const stopsIn = $$('.mx-stop').filter(el => el !== doorStop);
    // It is on each title when that section fills the screen.
    if (doorStop) stops.push(free(doorStop, docTop(doorStop.closest('section'))));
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
      stops.push(free(worksStop, docTop(worksStop.closest('section'))));
    }
    const voicesStop = $('.mx-voices [data-dot]');
    if (voicesStop) stops.push(free(voicesStop, docTop(voicesStop.closest('section'))));
    const pro = rolls[1];
    stops.push(pinned(full, pro.pin.start, pro.pin), pinned(full, pro.pin.end, pro.pin));
    // Why Solertic and Questions: the dot rests as each title's full stop.
    for (const el of stopsIn.filter(el => el !== statement && el !== worksStop && el !== voicesStop)) {
      if (deck?.live && deck.el.contains(el)) {
        const r = inStage(el, deck.stage), rest = { ...r, r: r.w * 0.14 };
        stops.push(pinned(rest, deck.pin.start, deck.pin), pinned(rest, deck.pin.end, deck.pin));
      } else stops.push(free(el, docTop(el.closest('section'))));
    }
    const contact = $('.mx-contact');
    // The dot holds the whole contact section until it is mostly scrolled past.
    stops.push({ ...free(contact, docTop(contact), 0), hold: Math.max(0, contact.offsetHeight - vh * 0.45) });
    const svg = $('svg', footMark);
    const svgTop = docTop(footMark) + parseFloat(getComputedStyle(footMark).paddingTop) - footRest;
    stops.push({ at: footRest, pinned: false, rest: wordmarkDot(svg.getBoundingClientRect().left, svgTop, svg.getBoundingClientRect().width) });

    // The pages: where the scroll rests. One for each section; one for each step of a pinned section;
    // and, if a section is taller than the screen, as many as it takes to read all of it.
    L.pages = [];
    const page = (y, sec) => { y = Math.round(Math.min(maxScroll, Math.max(0, y))); const p = L.pages[L.pages.length - 1]; if (!p || y > p.y + 2) L.pages.push({ y, sec }); };
    for (const sec of [...$$('main > section'), $('.ed-footer')]) {
      const roll = rolls.find(r => r.el === sec) || (deck?.live && deck.el === sec ? { pin: deck.pin, n: deck.cards.length } : null);
      if (sec === hero) page(0, sec);
      else if (roll) for (let k = 0; k < roll.n; k++) page(roll.pin.start + (roll.pin.end - roll.pin.start) * k / (roll.n - 1), sec);
      else {
        const top = docTop(sec), more = sec.offsetHeight - vh - (sec.contains(footMark) ? parseFloat(getComputedStyle(footMark).paddingBottom) : 0),  // room under the wordmark is no page of its own
        parts = more > 8 ? Math.ceil(more / (vh * 0.8)) : 0;
        for (let k = 0; k <= parts; k++) page(top + (parts ? more * k / parts : 0), sec);
      }
    }

    for (let i = 1; i < stops.length; i++) stops[i].at = Math.max(stops[i].at, stops[i - 1].at + 1);
    stops[stops.length - 1].at = Math.max(stops[stops.length - 1].at, footRest);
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

  let dotBox = { left: 0, top: 0, right: 0, bottom: 0 }; // where it was last drawn: asking the page would make it lay itself out again
  const paint = rc => {
    dotBox = { left: rc.x, top: rc.y, right: rc.x + rc.w, bottom: rc.y + rc.h };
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
    // The dot-hero fills the screen from the start, so the navy ground of the opening can go: the page
    // behind it is white when the dot shrinks away.
    band.style.visibility = 'hidden';
    // The reel holds through the hero, then gives way to the blue as the dot shrinks away.
    if (reel) {
      if (L.zone) set(reel, '--pics', `${(L.zone.full * 100).toFixed(2)}%`);
      const k = +(1 - clamp01((sy - L.hero.len) / (vh * 0.35))).toFixed(3);
      if (k !== reelK) { reelK = k; reel.style.opacity = k; reel.style.visibility = k > 0 ? '' : 'hidden'; }
      wall.run(k > 0 && !pager.gliding);
      wall.rest(sy > L.hero.len + vh * 2.5);
      wall.lean(+clamp01(sy / (L.hero.len + vh * 0.35)).toFixed(3));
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
      const f = vh < 480 ? i + inOut(clamp01(raw - i)) : raw; // the pages already rest on each step
      if (!r.flat) {
        let down = 0, at = f * r.row; // how far the open lines push the titles below; where the title in view is
        if (r.lines) {
          r.rows.forEach((li, j) => {
            const open = Math.max(0, 1 - Math.abs(j - f));
            li.style.transform = `translate3d(0, ${down.toFixed(1)}px, 0)`;
            li.style.setProperty('--e', clamp01(open * 2 - 1).toFixed(2)); // one is gone before the next one shows
            down += r.lines[j] * open;
          });
          const i = Math.min(r.n - 1, Math.floor(f)), k = f - i;
          at += k * (1 - k) * r.lines[i];
        }
        r.track.style.transform = `translate3d(0, ${(-at - r.row / 2).toFixed(1)}px, 0)`;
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
        r.rows.forEach((li, j) => { li.classList.toggle('is-on', j === on); $('button', li).setAttribute('aria-current', j === on ? 'step' : 'false'); });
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

    if (deck?.live) {
      const n = deck.cards.length, f = clamp01((sy - deck.pin.start) / (deck.pin.end - deck.pin.start)) * (n - 1), on = Math.round(f);
      deck.cards.forEach((c, j) => {
        const x = Math.round(lerp(deck.size - (n - j) * deck.edge, j * deck.edge, j ? clamp01(f - j + 1) : 1));
        if (deck.at[j] !== x) { deck.at[j] = x; c.style.transform = `translate3d(0, ${x}px, 0)`; }
      });
      if (on !== deck.on) {
        deck.on = on;
        deck.cards.forEach((c, j) => { c.classList.toggle('is-on', j === on); $('.mx-why__tab', c).setAttribute('aria-current', j === on ? 'step' : 'false'); });
      }
    }
    // The drawings draw themselves in the first time the section is in view.
    if (deck && !deck.seen && sy > deck.pin.start - vh * 0.45) { deck.seen = true; deck.el.classList.add('is-seen'); }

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
    if (!dd || dk < 0.02) doorX = null;
    let sliding = false;
    if (dd && dk > 0) {
      const e = inOut(dk);
      const target = { x: dd.x, y: dd.top - y, w: dd.w, h: dd.h, r: dd.r };
      // From one half straight to the other, the blue slides across (side by side, or stacked on phones).
      doorX ||= { x: target.x, y: dd.top };
      const go = dt ? 1 - Math.exp(-dt / 0.08) : 1;
      doorX.x += (target.x - doorX.x) * go; doorX.y += (dd.top - doorX.y) * go;
      sliding = Math.abs(target.x - doorX.x) + Math.abs(dd.top - doorX.y) > 0.5;
      if (!sliding) doorX = { x: target.x, y: dd.top };
      target.x = doorX.x; target.y = doorX.y - y;
      Object.assign(rc, mixRect(rc, target, e));
    }
    paint(rc);
    const settling = goal !== doorK || sliding;
    const above = small && !(dd && dk > 0.02);
    if (above !== isAbove) { dot.style.zIndex = above ? 3 : ''; isAbove = above; }
    const off = (L.offs || []).some(o => sy > o.a && sy < o.b);
    if (off !== isOff) { dot.style.filter = off ? 'opacity(0)' : ''; isOff = off; }
    return settling ? Math.max(speed, 2) : speed;
  }

  // Header colour and the pill follow the real scroll.
  let tone = null, place = -1, heroInk = null;
  const heroText = [$('.mx-hero__title')].filter(Boolean);
  let markOn = null;
  function chrome(y) {
    let t;
    // The About S is white while the dot covers it, navy otherwise.
    if (aboutMark) {
      const d = dotBox, b = aboutMark.getBoundingClientRect();
      const ix = Math.max(0, Math.min(d.right, b.right) - Math.max(d.left, b.left)), iy = Math.max(0, Math.min(d.bottom, b.bottom) - Math.max(d.top, b.top));
      const on = ix * iy > b.width * b.height * 0.8;
      if (on !== markOn) { markOn = on; aboutMark.classList.toggle('is-on', on); }
    }
    // The hero text is white on the navy shade over the pictures (and on the dot once it is blue), and turns
    // navy when the dot has shrunk away from behind it, on the white page.
    if (heroText.length && y < L.hero.len + vh) {
      const d = dotBox, b = heroText[0].getBoundingClientRect();
      const ix = Math.max(0, Math.min(d.right, b.right) - Math.max(d.left, b.left)), iy = Math.max(0, Math.min(d.bottom, b.bottom) - Math.max(d.top, b.top));
      const ink = ix * iy > b.width * b.height * 0.6 ? 'light' : 'dark';
      if (ink !== heroInk) { heroInk = ink; for (const el of heroText) el.classList.toggle('is-ink', ink === 'dark'); }
    }
    // Over the pictures the header sits on the navy shade: white, no bar, until the dot shrinks away from under it.
    if (y < L.hero.len) t = dotBox.top < 30 ? 'dark' : 'light';
    else t = L.tones.findLast(r => y + 36 >= r.top && y + 36 < r.bottom)?.tone || 'light';
    if (t !== tone) {
      html.classList.toggle('tone-dark', t === 'dark' || t === 'black'); html.classList.toggle('tone-black', t === 'black');
      html.classList.toggle('tone-blue', t === 'blue');
      tone = t;
    }
    // What We Do on wide screens: its pictures reach the top edge, under a little sky, so no bar there either.
    const svc = rolls[0], open = svc && svc.el.id === 'services' && !svc.flat && y >= svc.pin.start - 2 && y <= svc.pin.end + 2;
    html.classList.toggle('mx-head-solid', y >= L.hero.len - 1 && !open);
    let idx = 0;
    for (let i = 0; i < L.places.length; i++) if (L.places[i].top - y <= vh * 0.5) idx = i;
    if (idx !== place) {
      place = idx;
      const label = L.places[idx].label;
      pillLabel.classList.add('is-swapping');
      clearTimeout(pillLabel._t);
      pillLabel._t = setTimeout(() => { pillLabel.textContent = label; pillLabel.classList.remove('is-swapping'); }, 150);
    }
    // Narrower screens: the buttons that filter the wall sit where the pill would, so it waits until
    // the hero is past.
    pill.classList.toggle('is-on', (vw > 1240 || y > L.hero.len) && y + vh * 0.85 < L.footTop);
  }
  pillNext.addEventListener('click', () => {
    const here = pager.nearest(), i = L.pages.findIndex((p, i) => i > here && p.sec !== L.pages[here].sec);
    if (i > 0) pager.go(i);
  });

  // --- Smoothed scroll -------------------------------------------------------------------------
  const SMOOTH = 0.15;
  let sy = scrollY, sv = 0, last = 0, running = false;
  function tick(now) {
    if (pager.gliding) { running = false; return; } // the glide draws its own frames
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

  // --- Pages: one scroll, one screen (js/paging.js) ---------------------------------------------
  const pager = window.SolerticPaging({
    pages: () => L.pages, vh: () => vh,
    frame: dt => { sy = scrollY; sv = 0; draw(sy, sy, dt); chrome(sy); },
    end: request,
    stepOf: el => { if (deck?.live && deck.el.contains(el)) { const i = deck.cards.findIndex(c => c.contains(el)); return { sec: deck.el, i: i < 0 ? Math.max(0, deck.on) : i }; } const r = rolls.find(r => r.el.contains(el)), i = r ? r.rows.findIndex(li => li.contains(el)) : -1; return i < 0 ? null : { sec: r.el, i }; },
  });

  function start() {
    remeasure();
    // Either half fills with the dot's blue while it is pointed at (css/mix.css).
    for (const d of doors) {
      const on = () => { doorOn = d; doorLast = d; d.classList.add('is-filled'); request(); };
      const off = () => { if (doorOn === d) doorOn = null; d.classList.remove('is-filled'); request(); };
      d.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') on(); });
      d.addEventListener('pointerleave', off);
      d.addEventListener('focus', on);
      d.addEventListener('blur', off);
    }
    addEventListener('scroll', request, { passive: true });
    pager.listen();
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
      for (const el of $$('.mx-hero__title, .mx-wall__bar, .mx-wall__hint')) A(el, [{ opacity: 0, transform: 'translateY(12px)' }, { opacity: 1, transform: 'none' }], { duration: 600, delay: 320, easing: EASE });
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
