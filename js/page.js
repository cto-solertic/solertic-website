// Inner pages (about.html, contact.html): the homepage's motion system, declared in markup.
//
//   [data-dot]              a stop for the travelling blue square, in page order:
//                           (none)    a small square (a title's full stop, a bullet)
//                           "section" fills the section, held while it is on screen
//                           "panel"   fills a panel (the contact form), held while in view
//                           "logo"    the square on the footer wordmark (the last stop)
//                           "fill"    inside a pinned stage: fills the whole screen while it is held
//                           data-dot-at="0.55" where on screen a small stop sits when the dot lands
//                           data-dot-from/-to  inside a pin: the part of it (0 to 1) the stop is held for
//                           data-dot-sticky   a bullet on a sticky card (held while the card is stuck)
//                           data-dot-hug      the dot rests behind the element and js/extras.js turns its words white there
//                           data-dot-stick    a square inside a sticky block: held while the block is stuck
//                           (section) data-dot-at="0.7"  fill the section once its top is this far down the screen
//   [data-dot-off]          the dot fades out while this region fills the screen (sheets that cover each other);
//                           a media query as its value limits it to those screens
//   [data-pin]              a section whose stage (.pin-stage or .mx-roll__stage) sticks;
//                           stops inside it are held for the whole pin
//   [data-roll]             a pinned list whose titles roll up through one line (see mix.css)
//   [data-scrub]            words darken as the block passes; data-scrub="pin" follows the pin
//   [data-reveal]           a picture that opens from the middle
//   .pg-stack .pg-card      sticky cards that pile up; the covered ones step back
//   .pg-odo                 a number whose digits roll up as the row comes in
//   .pg-do [data-peek]      rows that show a picture under the cursor (real pointers only)
//   [data-draw]             a rule (::before / ::after scaled by --d) that draws in as it comes up
//   [data-decode]           letters scramble, then resolve into the text, once, as it comes into view
//   a[data-placeholder]     a link still waiting for its real address: clicking it does nothing
//
// One smoothed scroll value (a critically damped spring) drives everything. Layout is
// measured on load and resize only. Under reduced motion (or ?static) nothing moves:
// every stop is drawn in place by the CSS, and the contact form still works.
(() => {
  const html = document.documentElement;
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

  // --- Films on the case studies: load near the screen, play only in view, stop with their button -------------
  // With reduced motion (or data saving) nothing starts by itself: the picture stays and the button plays the film.
  for (const film of $$('video[data-film]')) {
    const button = film.nextElementSibling;
    let held = matchMedia('(prefers-reduced-motion: reduce)').matches || !!navigator.connection?.saveData, seen = false;
    const set = () => {
      button.classList.toggle('is-paused', held);
      button.setAttribute('aria-label', held ? 'Play the film' : 'Pause the film');
      if (seen && !held) {
        if (!film.src) film.src = film.dataset.film;
        film.play().catch(() => {});
      } else film.pause();
    };
    film.muted = true;
    film.addEventListener('playing', () => film.classList.add('is-on'));
    // Safari needs a server that sends films in parts. If this one does not, fetch the whole film once and play that.
    film.addEventListener('error', () => {
      if (film.src.startsWith('blob:')) { button.hidden = true; return; }
      fetch(film.dataset.film).then(r => r.ok ? r.blob() : Promise.reject()).then(b => { film.src = URL.createObjectURL(new Blob([b], { type: 'video/mp4' })); set(); })
        .catch(() => { button.hidden = true; });
    });
    button.hidden = false;
    button.addEventListener('click', () => { held = !held; seen = true; set(); });
    new IntersectionObserver(([e]) => { seen = e.isIntersecting; set(); }, { threshold: 0.25 }).observe(film.parentElement);
    set();
  }

  // --- Contact form: compose the brief as an email (works with or without motion) ----
  const form = $('[data-mailto]');
  if (form) {
    const status = $('.pg-form__status', form);
    // Builds the mailto: link for the brief (kept separate so it can be checked).
    const buildHref = () => {
      const f = new FormData(form);
      const get = k => (f.get(k) || '').toString().trim();
      const needs = f.getAll('need').join(', ') || 'Not sure yet';
      const subject = `Quote request from ${get('name')}${get('org') ? ` (${get('org')})` : ''}`;
      const body = [
        `Name: ${get('name')}`,
        `Email: ${get('email')}`,
        `Organization: ${get('org') || '-'}`,
        form.querySelector('[name="country"]') && `Country or region: ${get('country') || '-'}`,
        `For: ${form.querySelector('#f-for')?.selectedOptions[0]?.textContent || 'Not sure yet'}`,
        form.querySelector('[name="need"]') && `What we need: ${needs}`,
        form.querySelector('[name="when"]') && `Deadline: ${get('when') || '-'}`,
        form.querySelector('[name="budget"]') && `Budget range: ${get('budget') || '-'}`,
        '',
        get('brief'),
      ].filter(l => l !== false && l !== null).join('\n');
      return `mailto:${form.dataset.mailto}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
    };
    form.buildHref = buildHref;
    const opened = Date.now();
    const button = $('button[type="submit"]', form);
    // Turnstile: Cloudflare's invisible check that a person is sending the form. Its token goes in
    // the form as cf-turnstile-response. Locally it uses Cloudflare's always-pass test key. If the check
    // fails there is no token, the Worker refuses the brief, and the page offers the email draft instead.
    const check = $('[data-turnstile]', form);
    let checkId = null;
    if (check) {
      const local = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname);
      window.onSolerticTurnstile = () => { checkId = window.turnstile.render(check, { sitekey: local ? '1x00000000000000000000BB' : check.dataset.turnstile, action: 'quote', 'error-callback': () => true }); };
      const s = document.createElement('script');
      s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=onSolerticTurnstile';
      s.async = true; s.defer = true;
      document.head.append(s);
    }
    const freshCheck = () => { try { if (checkId !== null) window.turnstile.reset(checkId); } catch {} };
    const say = (text, state) => { if (!status) return; status.textContent = text; status.dataset.state = state || ''; };
    // Sends the brief to /api/quote. If that cannot work (no server, offline), the brief opens as an
    // email draft instead, so the visitor never loses what they wrote.
    // Review C3: the page and campaign the visitor arrived from (kept for the visit by js/site.js).
    try {
      const src = JSON.parse(sessionStorage.getItem('solertic-source') || '{}');
      const put = (k, v) => { const el = form.querySelector(`[name="${k}"]`); if (el && v) el.value = v; };
      put('source', [src.landing, src.referrer && `from ${src.referrer}`].filter(Boolean).join(' '));
      put('campaign', src.campaign);
    } catch {}
    form.addEventListener('submit', async e => {
      e.preventDefault();
      if (!form.reportValidity() || form.classList.contains('is-sending')) return;
      const data = Object.fromEntries(new FormData(form));
      data.opened = opened;
      form.classList.add('is-sending'); button && (button.disabled = true);
      say('Sending your brief…', 'busy');
      try {
        const res = await fetch(form.dataset.endpoint || '/api/quote', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(data) });
        const body = await res.json().catch(() => ({}));
        if (res.ok && body.ok) {
          form.reset();
          say(body.preview ? 'This is the preview, so nothing was sent.' : 'Thank you. Your brief is with us, and we will reply by email.', 'sent');
        } else if (res.status === 422 || res.status === 429) {
          say(body.error || 'Please check the form and try again.', 'error');
        } else throw new Error(body.error || res.status);
      } catch {
        location.href = buildHref();
        say('We could not send it from here, so your email app should open with the brief written out. Press send there.', 'error');
      } finally {
        form.classList.remove('is-sending'); button && (button.disabled = false);
        freshCheck();
      }
    });
  }

  // Links still waiting for a real address (href="#") do nothing when clicked.
  document.addEventListener('click', e => {
    const a = e.target.closest('a[data-placeholder]');
    if (a && a.getAttribute('href') === '#') e.preventDefault();
  });

  // --- Header colour: follows the section under it ------------------------------------
  let tones = [], tone = null;
  const docTop = el => el.getBoundingClientRect().top + scrollY;
  const measureTones = () => { tones = $$('[data-tone]').map(el => ({ top: docTop(el), bottom: docTop(el) + el.offsetHeight, tone: el.dataset.tone })); };
  const chrome = y => {
    const t = tones.findLast(r => y + 36 >= r.top && y + 36 < r.bottom)?.tone || 'light';
    if (t !== tone) { html.classList.toggle('tone-dark', t === 'dark' || t === 'black'); html.classList.toggle('tone-black', t === 'black'); html.classList.toggle('tone-blue', t === 'blue'); tone = t; }
  };

  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches || /[?&]static\b/.test(location.search);
  if (reduce) {
    const run = () => { measureTones(); chrome(scrollY); };
    run();
    addEventListener('scroll', () => chrome(scrollY), { passive: true });
    // The page can still change height after this (fonts, the team opening), so measure again when it does.
    new ResizeObserver(run).observe(document.body);
    addEventListener('resize', run);
    return;
  }
  html.classList.add('pg-live', 'mx-live');

  // --- Easing and the dot's travel --------------------------------------------------------
  const EASE = 'cubic-bezier(0.16, 1, 0.3, 1)';
  const easeX = bezier(0.3, 0, 0.15, 1), easeY = bezier(0.6, 0, 0.25, 1), easeSize = bezier(0.45, 0, 0.2, 1);
  const win = (t, a, b) => clamp01((t - a) / (b - a));
  // Size and position don't move in lockstep, and x and y use different curves, so
  // it travels on a soft arc (the same move as on the homepage).
  function travel(from, to, t) {
    const growing = to.w * to.h > from.w * from.h;
    const ts = easeSize(growing ? win(t, 0.18, 1) : win(t, 0, 0.72));
    const tp = growing ? win(t, 0, 0.85) : win(t, 0.08, 1);
    const w = lerp(from.w, to.w, ts), h = lerp(from.h, to.h, ts);
    const cx = lerp(from.x + from.w / 2, to.x + to.w / 2, easeX(tp));
    const cy = lerp(from.y + from.h / 2, to.y + to.h / 2, easeY(tp));
    return { x: cx - w / 2, y: cy - h / 2, w, h, r: lerp(from.r, to.r, ts) };
  }
  const VB = { x: 0, y: 14, w: 3310 }, MARK_DOT = { x: 2639.4, y: 19.4, size: 145.3 };
  const wordmarkDot = (left, top, width) => {
    const k = width / VB.w, s = MARK_DOT.size * k;
    return { x: left + (MARK_DOT.x - VB.x) * k, y: top + (MARK_DOT.y - VB.y) * k, w: s, h: s, r: s * 0.14 };
  };

  // --- Split text into words ---------------------------------------------------------------
  const splitWords = (el, cls, wrap) => {
    const nodes = [...el.childNodes], words = [];
    el.textContent = '';
    for (const n of nodes) {
      if (n.nodeType === 3) {
        for (const part of n.textContent.split(/(\s+)/)) {
          if (!part) continue;
          if (/^\s+$/.test(part)) { el.append(' '); continue; }
          const w = document.createElement('span'); w.className = cls;
          if (wrap) { const inner = document.createElement('span'); inner.textContent = part; w.append(inner); words.push(inner); }
          else { w.textContent = part; words.push(w); }
          el.append(w);
        }
      } else { if (!wrap && n.classList && !n.hasAttribute('data-dot')) n.classList.add(cls); el.append(n); }
    }
    return words;
  };

  // Title: the words rise once on load (the square then drops in, below).
  const title = $('.pg-title');
  let titleDone = 0;
  if (title) {
    const stop = $('[data-dot]', title);
    const words = splitWords(title, 'rw', true);
    if (stop && words.length) {
      // Keep the square with the last word, so it never wraps alone.
      const lastWord = words[words.length - 1].parentElement, keep = document.createElement('span');
      keep.style.whiteSpace = 'nowrap';
      lastWord.before(keep);
      keep.append(lastWord, stop);
    }
    words.forEach((w, i) => w.animate([{ transform: 'translateY(110%)' }, { transform: 'none' }], { duration: 1000, delay: 120 + i * 60, easing: EASE, fill: 'both' }));
    titleDone = 120 + words.length * 60 + 380;
  }

  const scrubs = $$('[data-scrub]').map(el => ({ el, pinned: el.dataset.scrub === 'pin', words: splitWords(el, 'w', false), last: [] }));

  // --- The dot -------------------------------------------------------------------------------
  const dot = document.createElement('div');
  dot.className = 'dot';
  dot.setAttribute('aria-hidden', 'true');
  document.body.append(dot);
  dot.stops = () => stops.map(s => ({ at: Math.round(s.at), pinned: !!s.pinned, x: Math.round(s.rest.x), y: Math.round(s.rest.y), w: Math.round(s.rest.w) })); // for checking in devtools
  // It drops in after the title's words have risen.
  dot.animate([{ opacity: 0, translate: '0 -120px' }, { opacity: 1, translate: '0 0' }], { duration: 650, delay: titleDone, easing: EASE, fill: 'both' });

  // --- Rolls (pinned lists whose titles roll up through one line) -------------------------------
  const rolls = $$('[data-roll]').map(el => {
    const stage = $('.mx-roll__stage', el);
    const note = document.createElement('p');
    note.className = 'mx-roll__note';
    note.setAttribute('aria-hidden', 'true');
    stage.append(note);
    const rows = $$('.mx-roll__track li', el);
    // A line drawing above each step's paragraph (js/sketches.js).
    const art = el.matches('.mx-process') && window.SolerticSketches ? window.SolerticSketches.attach(el, note) : null;
    return { el, stage, rows, track: $('.mx-roll__track', el), note, art, notes: rows.map(li => $('p', li)?.innerHTML || ''),
      count: $('.mx-roll__count b', el), pics: $('.mx-roll__pics', el), strip: $('.mx-roll__strip', el), on: -1, lastO: [] };
  });

  // Each title is also a button that goes straight to its step (as on the homepage).
  const goStep = (r, j) => pager ? pager.toStep(r.el, j) : scrollTo({ top: Math.round(r.pin.start + (r.pin.end - r.pin.start) * j / (r.n - 1)), behavior: 'smooth' });
  for (const r of rolls) r.rows.forEach((li, j) => {
    const h = $('h3', li), b = document.createElement('button');
    b.type = 'button'; b.className = 'mx-roll__btn';
    b.append(...h.childNodes); h.append(b);
    b.addEventListener('click', () => goStep(r, j));
    b.addEventListener('focus', () => { if (!pager && b.matches(':focus-visible')) goStep(r, j); });
  });

  const cards = $$('.pg-card');
  const odos = $$('.pg-odo').map(el => ({ el, strip: $('.pg-odo__strip', el), n: +el.dataset.n || 0 }));
  const reveals = $$('[data-reveal]');
  const draws = $$('[data-draw]');
  const footMark = $('.ed-footer__mark');

  // --- Measure ---------------------------------------------------------------------------------------
  let pager = null, pages = [], free = Infinity;
  let vh = innerHeight, vw = innerWidth, maxScroll = 0, footRest = 0, pins = [], stops = [], odoRow = null;
  const radiusOf = (el, w, h) => {
    const v = getComputedStyle(el).borderTopLeftRadius;
    return v.endsWith('%') ? parseFloat(v) / 100 * Math.min(w, h) : parseFloat(v) || 0;
  };

  function measure() {
    vh = innerHeight; vw = innerWidth;
    maxScroll = Math.max(0, html.scrollHeight - vh);
    // Where the scroll rests at the footer. On phones the footer can be a little taller than the screen, by the
    // room under the wordmark, which nobody needs to scroll to: the dot is home before that.
    footRest = footMark ? Math.max(0, Math.round(maxScroll - parseFloat(getComputedStyle(footMark).paddingBottom)), Math.min(maxScroll, Math.round(docTop(footMark.parentElement)))) : maxScroll;
    measureTones();
    pins = $$('[data-pin]').map(el => ({ el, start: docTop(el), end: docTop(el) + Math.max(1, el.offsetHeight - vh), stage: $('.pin-stage, .mx-roll__stage', el) }));
    for (const s of scrubs) { s.top = docTop(s.el); s.h = s.el.offsetHeight; s.pin = pins.find(p => p.el.contains(s.el)); }
    for (const r of rolls) { r.pin = pins.find(p => p.el === r.el); r.n = r.rows.length; r.row = r.rows[0].offsetHeight; r.frameH = r.pics ? r.pics.offsetHeight : 0; }
    for (const el of reveals) el._top = docTop(el);
    for (const el of draws) el._top = docTop(el);
    if (footMark) { footMark._top = docTop(footMark); footMark._h = footMark.offsetHeight; }

    // Sticky cards: the scroll range in which each one is stuck.
    const stack = $('.pg-stack');
    const stackEnd = stack ? docTop(stack) + stack.offsetHeight : 0;
    // Measure the cards where they sit in the flow (not where they are stuck right now).
    cards.forEach(c => { c.style.transform = ''; c.style.position = 'relative'; c.style.top = '0px'; });
    cards.forEach((c, i) => {
      // Step back from the bullet, so the bullet (and the dot on it) stays put.
      const bullet = $('[data-dot-sticky]', c);
      if (bullet) {
        const cb = c.getBoundingClientRect(), bb = bullet.getBoundingClientRect();
        c.style.transformOrigin = `${(bb.left - cb.left + bb.width / 2).toFixed(1)}px ${(bb.top - cb.top + bb.height / 2).toFixed(1)}px`;
      }
      c.style.top = ''; c._stick = parseFloat(getComputedStyle(c).top) || 0; c.style.top = '0px';
      c._start = docTop(c) - c._stick;
      c._end = stackEnd - c._stick - c.offsetHeight;
      c._i = i;
    });
    cards.forEach((c, i) => { c._next = cards[i + 1]?._start ?? c._end; });
    odoRow = $('.pg-odos'); if (odoRow) { odoRow._top = docTop(odoRow); odoRow._h = odoRow.offsetHeight; }

    // Regions the dot fades out over: from when the region's top is halfway up the screen until its
    // bottom is a little higher, so it comes back close to its next stop.
    offs = $$('[data-dot-off]').filter(el => !el.dataset.dotOff || matchMedia(el.dataset.dotOff).matches).map(el => { const t = docTop(el); return { a: t - vh * 0.5, b: t + el.offsetHeight - vh * 0.38 }; });

    // The dot's stops, in page order.
    stops = [];
    for (const el of $$('[data-dot]')) {
      const kind = el.dataset.dot || 'stop';
      const b = el.getBoundingClientRect();
      if (kind === 'logo') {
        const svg = $('svg', el), sb = svg.getBoundingClientRect();
        const top = docTop(el) + parseFloat(getComputedStyle(el).paddingTop) - footRest;
        stops.push({ at: footRest, pinned: false, rest: wordmarkDot(sb.left, top, sb.width) });
        continue;
      }
      const pin = pins.find(p => p.el.contains(el));
      if (pin) {
        const s = pin.stage.getBoundingClientRect();
        // "fill" covers the whole stage (square corners); anything else is a brand square.
        const rect = { x: b.left, y: b.top - s.top, w: b.width, h: b.height, r: kind === 'fill' ? 0 : b.width * 0.14 };
        // data-dot-from / data-dot-to: the part of the pin (0 to 1) the dot holds this stop for.
        const from = +(el.dataset.dotFrom || 0), to = +(el.dataset.dotTo || 1);
        stops.push({ at: pin.start + from * (pin.end - pin.start), pinned: true, pin, rest: rect }, { at: pin.start + to * (pin.end - pin.start), pinned: true, pin, rest: rect });
        continue;
      }
      if (el.hasAttribute('data-dot-sticky')) {
        const card = el.closest('.pg-card'), cb = card.getBoundingClientRect();
        const rect = { x: b.left, y: card._stick + (b.top - cb.top), w: b.width, h: b.height, r: b.width * 0.14 };
        const pinR = { start: card._start, end: card._end };
        stops.push({ at: card._start, pinned: true, pin: pinR, rest: rect }, { at: Math.max(card._start + 1, card._next - 1), pinned: true, pin: pinR, rest: rect });
        continue;
      }
      if (kind === 'section') {
        const k = +(el.dataset.dotAt || 0), at = docTop(el) - vh * k;
        stops.push({ at, pinned: false, rest: { x: b.left, y: vh * k, w: b.width, h: b.height, r: 0 }, hold: Math.max(0, b.height - vh * 0.45) });
        continue;
      }
      // A square in a sticky block: held where the block sticks, for as long as it is stuck.
      if (el.hasAttribute('data-dot-stick')) {
        let box = el.parentElement;
        while (box && getComputedStyle(box).position !== 'sticky') box = box.parentElement;
        if (box) {
          const top = parseFloat(getComputedStyle(box).top) || 0;
          box.style.position = 'relative';
          const bb = box.getBoundingClientRect(), eb = el.getBoundingClientRect(), outer = box.parentElement;
          const start = bb.top + scrollY - top, end = outer.getBoundingClientRect().bottom + scrollY - top - bb.height;
          box.style.position = '';
          const rect = { x: eb.left, y: top + (eb.top - bb.top), w: eb.width, h: eb.height, r: eb.width * 0.14 };
          const pinR = { start, end };
          stops.push({ at: start, pinned: true, pin: pinR, rest: rect }, { at: Math.max(start + 1, end), pinned: true, pin: pinR, rest: rect });
          continue;
        }
      }
      if (kind === 'panel') {
        const at = docTop(el) - vh * 0.14;
        stops.push({ at, pinned: false, rest: { x: b.left, y: vh * 0.14, w: b.width, h: b.height, r: radiusOf(el, b.width, b.height) }, hold: Math.max(0, b.height - vh * 0.6) });
        continue;
      }
      // Never before the top of the page, so the dot starts on a title that is already on screen.
      // data-dot-at="page": the dot is on it when its section fills the screen.
      const at = Math.max(0, el.dataset.dotAt === 'page' ? docTop(el.closest('main > section')) : docTop(el) - vh * +(el.dataset.dotAt || 0.55));
      // A short title the dot hugs (data-dot-hug) gets the brand corner on its height, not its width.
      const r = el.hasAttribute('data-dot-hug') ? b.height * 0.14 : b.width * 0.14;
      stops.push({ at, pinned: false, rest: { x: b.left, y: b.top + scrollY - at, w: b.width, h: b.height, r } });
    }
    cards.forEach(c => { c.style.position = ''; c.style.top = ''; });
    // One scroll, one screen (About): one page for each section, or step; more if a section is taller than the screen.
    pages = [];
    if (pager) for (const sec of [...$$('main > section'), $('.ed-footer')]) {
      const page = y => { y = Math.round(Math.min(maxScroll, Math.max(0, y))); const p = pages[pages.length - 1]; if (!p || y > p.y + 2) pages.push({ y, sec }); };
      const roll = rolls.find(r => r.el === sec), top = docTop(sec), more = sec.offsetHeight - vh - (sec.contains(footMark) ? parseFloat(getComputedStyle(footMark).paddingBottom) : 0),  // room under the wordmark is no page of its own
        parts = more > 8 ? Math.ceil(more / (vh * 0.8)) : 0;
      if (roll) for (let k = 0; k < roll.n; k++) page(roll.pin.start + (roll.pin.end - roll.pin.start) * k / (roll.n - 1));
      else {
        // Parts that fill a screen each on phones (Insights): one page for each.
        const own = $$('[data-page]', sec).filter((el, i, all) => i && docTop(el) - docTop(all[i - 1]) > vh * 0.95);
        if (own.length) for (const y of [top, ...own.map(docTop)]) page(y);
        else for (let k = 0; k <= parts; k++) page(top + (parts ? more * k / parts : 0));
      }
      if (sec.matches('[data-free]')) { free = pages[pages.length - 1].y; break; } // from here on the page scrolls as usual
    }
    for (let i = 1; i < stops.length; i++) stops[i].at = Math.max(stops[i].at, stops[i - 1].at + 1);
    if (stops.length) stops[stops.length - 1].at = Math.max(stops[stops.length - 1].at, footRest);
    for (let i = stops.length - 2; i >= 0; i--) stops[i].at = Math.min(stops[i].at, stops[i + 1].at - 1);
  }

  // Where a stop's surface has moved on screen between the smoothed scroll (sy) and the
  // real one (y): the page moves with scroll; a stuck stage or card does not.
  const offsetAt = (s, y) => s.pinned ? -(y - Math.min(Math.max(y, s.pin.start), s.pin.end)) : -y;
  const shiftOf = (s, sy, y) => offsetAt(s, y) - offsetAt(s, sy);

  function dotAt(sy, y) {
    const first = stops[0], last = stops[stops.length - 1];
    // A pinned stop stays put while its stage is stuck, and moves with the page outside that range.
    const follow = (s, d) => {
      if (!s.pinned) return { ...s.rest, y: s.rest.y - d };
      const p = s.at + d;
      return { ...s.rest, y: s.rest.y - (p - Math.min(Math.max(p, s.pin.start), s.pin.end)) };
    };
    let rc, shift, by; // by: the stop it is resting on, or heading for
    if (sy <= first.at) { rc = follow(first, sy - first.at); shift = shiftOf(first, sy, y); by = first; }
    else if (sy >= last.at) { rc = follow(last, sy - last.at); shift = shiftOf(last, sy, y); by = last; }
    else {
      let i = 0;
      while (sy >= stops[i + 1].at) i++;
      const a = stops[i], b = stops[i + 1];
      const len = b.at - a.at, d = sy - a.at;
      const hold = a.hold != null ? Math.min(a.hold, len * 0.85) : Math.min(vh * 0.06, len * 0.1);
      if (d <= hold) { rc = follow(a, d); shift = shiftOf(a, sy, y); by = a; }
      else {
        const t = clamp01((d - hold) / (len - hold));
        let from = follow(a, hold);
        if (from.y + from.h < 0 || from.y > vh) from = { x: b.rest.x + b.rest.w / 2, y: b.rest.y + b.rest.h / 2, w: 0, h: 0, r: 0 };
        rc = travel(from, b.rest, t);
        shift = lerp(shiftOf(a, sy, y), shiftOf(b, sy, y), t);
        by = t < 0.5 ? a : b;
      }
    }
    return { ...rc, y: rc.y + shift, base: rc.y, page: !by.pinned };
  }

  // Resting on something that scrolls, the dot is part of the page and the browser moves the two together, so it
  // never trembles against the words on a phone. On a pinned stage it is fixed to the screen, like the stage.
  let onPage = null;
  const paint = (rc, y) => {
    if (rc.page !== onPage) { onPage = rc.page; dot.style.position = onPage ? 'absolute' : ''; }
    dot.style.transform = `translate3d(${rc.x.toFixed(2)}px, ${(rc.y + (onPage ? y : 0)).toFixed(2)}px, 0)`;
    dot.style.width = `${Math.max(0, rc.w).toFixed(2)}px`;
    dot.style.height = `${Math.max(0, rc.h).toFixed(2)}px`;
    // Brand: squares round at 14% of their width, to the nearest whole pixel.
    dot.style.borderRadius = `${Math.max(0, Math.round(rc.r))}px`;
  };

  // --- One frame -------------------------------------------------------------------------------------
  let prev = null, vel = { x: 0, y: 0 }, isAbove = null, isOff = false, offs = [];
  function draw(sy, y, dt) {
    for (const s of scrubs) {
      let p;
      if (s.pinned && s.pin) p = clamp01((sy - s.pin.start) / ((s.pin.end - s.pin.start) * 0.8));
      else p = (vh * 0.88 - (s.top - sy)) / (s.h + vh * 0.3);
      const n = s.words.length;
      for (let i = 0; i < n; i++) {
        const o = (0.16 + 0.84 * clamp01(p * n * 1.04 - i)).toFixed(2);
        if (s.last[i] !== o) { s.last[i] = o; s.words[i].style.setProperty('--o', o); }
      }
    }

    // Rolls: the titles move up a row at a time, resting on each; pictures move down.
    for (const r of rolls) {
      const p = clamp01((sy - r.pin.start) / (r.pin.end - r.pin.start));
      const raw = p * (r.n - 1);
      const i = Math.min(r.n - 2, Math.floor(raw));
      const f = pager && vh >= 480 ? raw : i + inOut(clamp01(raw - i)); // paged: it already rests on each step
      r.track.style.transform = `translate3d(0, ${(-(f * r.row) - r.row / 2).toFixed(1)}px, 0)`;
      r.rows.forEach((li, j) => {
        const o = (1 - 0.5 * clamp01(Math.abs(j - f))).toFixed(2);
        if (r.lastO[j] !== o) { r.lastO[j] = o; li.style.setProperty('--o', o); }
      });
      if (r.strip) r.strip.style.transform = `translate3d(0, ${(-(r.n - 1 - f) * r.frameH).toFixed(1)}px, 0)`;
      const on = Math.round(f);
      if (on !== r.on) {
        const first = r.on < 0;
        r.on = on;
        if (r.count) r.count.textContent = on + 1;
        r.rows.forEach((li, j) => { li.classList.toggle('is-on', j === on); $('button', li).setAttribute('aria-current', j === on ? 'step' : 'false'); });
        r.art?.show(on);
        if (first) r.note.innerHTML = r.notes[on];
        else {
          r.note.classList.add('is-swapping');
          clearTimeout(r.t);
          r.t = setTimeout(() => { r.note.innerHTML = r.notes[on]; r.note.classList.remove('is-swapping'); }, 150);
        }
      }
    }

    // Stacked cards: as the next card comes up over one, it steps back (scaling from its
    // bullet, so the bullet, and the dot on it, stay put).
    cards.forEach((c, i) => {
      const next = cards[i + 1];
      const k = next ? clamp01((sy - (next._start - vh * 0.8)) / (vh * 0.8)) : 0;
      c.style.transform = k ? `scale(${(1 - 0.05 * k).toFixed(4)})` : '';
      c.style.setProperty('--c', k.toFixed(3));
    });

    // Numbers: each column's digits roll up to their value as the row comes in.
    if (odoRow) {
      const p = clamp01((vh * 0.95 - (odoRow._top - sy)) / (vh * 0.55));
      odos.forEach((o, i) => {
        const t = inOut(clamp01(p * 1.35 - i * 0.12));
        o.strip.style.transform = `translate3d(0, ${(-t * o.n).toFixed(3)}em, 0)`;
      });
    }

    for (const el of reveals) {
      const p = out(clamp01((vh - (el._top - sy)) / (vh * 0.85)));
      el.style.setProperty('--ri', `${lerp(12, 0, p).toFixed(2)}%`);
      el.style.setProperty('--rs', lerp(1.14, 1, p).toFixed(4));
    }
    for (const el of draws) {
      const p = out(clamp01((vh * 0.96 - (el._top - sy)) / (vh * 0.3)));
      el.style.setProperty('--d', p.toFixed(3));
    }
    if (footMark) {
      const p = out(clamp01((vh - (footMark._top - sy)) / footMark._h));
      footMark.style.setProperty('--fy', `${lerp(45, 0, p).toFixed(2)}%`);
    }

    // The dot. While small it stretches a touch along its own travel.
    if (!stops.length) return 0;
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
    paint(rc, y);
    const off = offs.some(o => sy > o.a && sy < o.b);
    if (off !== isOff) { dot.style.filter = off ? 'opacity(0)' : ''; isOff = off; }
    if (small !== isAbove) { dot.style.zIndex = small ? 3 : ''; isAbove = small; }
    return speed;
  }

  // --- Letters that resolve (data-decode), once, as the text comes into view -------------------
  const GLYPHS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/+';
  const decode = el => {
    const final = el.textContent;
    el.setAttribute('aria-label', final);
    const t0 = performance.now(), D = 700 + final.length * 14;
    const step = now => {
      const t = clamp01((now - t0) / D);
      let outText = '';
      for (let i = 0; i < final.length; i++) {
        const ch = final[i];
        // Each letter settles in reading order; until then it flickers.
        const settle = (i / Math.max(1, final.length)) * 0.7 + 0.3;
        outText += ch === ' ' || t >= settle ? ch : GLYPHS[(Math.random() * GLYPHS.length) | 0];
      }
      el.textContent = outText;
      if (t < 1) requestAnimationFrame(step); else { el.textContent = final; el.removeAttribute('aria-label'); }
    };
    requestAnimationFrame(step);
  };
  const decoders = $$('[data-decode]');
  if (decoders.length) {
    const io = new IntersectionObserver(entries => {
      for (const e of entries) if (e.isIntersecting) { io.unobserve(e.target); decode(e.target); }
    }, { rootMargin: '0px 0px -12% 0px' });
    decoders.forEach(el => io.observe(el));
  }

  // --- A picture under the cursor (What we do), on real pointers only -----------------------------------
  const peekList = $('.pg-do');
  if (peekList && matchMedia('(hover: hover) and (pointer: fine)').matches) {
    const peek = document.createElement('figure');
    peek.className = 'pg-peek';
    peek.setAttribute('aria-hidden', 'true');
    const img = document.createElement('img');
    img.alt = '';
    peek.append(img);
    document.body.append(peek);
    let px = 0, py = 0, tx = 0, ty = 0, raf = 0, shown = false;
    const follow = () => {
      px += (tx - px) * 0.18; py += (ty - py) * 0.18;
      peek.style.transform = `translate3d(${px.toFixed(1)}px, ${py.toFixed(1)}px, 0)`;
      if (shown || Math.abs(tx - px) > 0.5 || Math.abs(ty - py) > 0.5) raf = requestAnimationFrame(follow); else raf = 0;
    };
    for (const row of $$('[data-peek]', peekList)) {
      row.addEventListener('pointerenter', e => {
        if (!shown) { px = tx = e.clientX; py = ty = e.clientY; }
        if (img.getAttribute('src') !== row.dataset.peek) img.src = row.dataset.peek;
        shown = true; peek.classList.add('is-on');
        if (!raf) raf = requestAnimationFrame(follow);
      });
      row.addEventListener('pointermove', e => { tx = e.clientX; ty = e.clientY; });
    }
    peekList.addEventListener('pointerleave', () => { shown = false; peek.classList.remove('is-on'); });
  }

  // --- Smoothed scroll ---------------------------------------------------------------------------------
  const SMOOTH = 0.15;
  let sy = scrollY, sv = 0, last = 0, running = false;
  function tick(now) {
    if (pager?.gliding) { running = false; return; } // the move draws its own frames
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

  // About, the two service pages and the opening of Work move one screen at a time, like the homepage (js/paging.js).
  if (html.matches('.pg-about, .pg-side, .pg-work, .pg-reads') && window.SolerticPaging) pager = window.SolerticPaging({
    pages: () => pages, vh: () => vh, free: () => free,
    frame: dt => { sy = scrollY; sv = 0; draw(sy, sy, dt); chrome(sy); },
    end: request,
    stepOf: el => { const r = rolls.find(r => r.el.contains(el)), i = r ? r.rows.findIndex(li => li.contains(el)) : -1; return i < 0 ? null : { sec: r.el, i }; },
  });
  remeasure();
  if (pager) { html.classList.add('is-paged'); pager.listen(); }
  addEventListener('scroll', request, { passive: true });
  addEventListener('resize', remeasure);
  new ResizeObserver(remeasure).observe(document.body);
  document.fonts?.ready.then(remeasure);
  addEventListener('load', remeasure);
})();
