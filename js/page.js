// Inner pages (about.html, contact.html): the homepage's motion language, lighter.
//   - the header takes the colour of the section under it
//   - the title's words rise into place once, then its orange square lands
//   - statements darken as you read, the wide picture opens from the middle,
//     the footer wordmark rises out of its band
//   - the contact form writes a ready email in the visitor's own email app
// Under reduced motion (or ?static) the effects are skipped; the form still works.
(() => {
  const html = document.documentElement;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const clamp01 = v => Math.min(1, Math.max(0, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const out = t => 1 - Math.pow(1 - t, 3);

  // --- Contact form: compose the brief as an email -----------------------------
  const form = $('[data-mailto]');
  if (form) {
    const status = $('.pg-form__status', form);
    // Builds the mailto: link for the brief (kept separate so it can be checked).
    const buildHref = () => {
      const f = new FormData(form);
      const get = k => (f.get(k) || '').toString().trim();
      const needs = f.getAll('need').join(', ') || 'Not sure yet';
      const subject = `Project brief from ${get('name')}${get('org') ? ` (${get('org')})` : ''}`;
      const body = [
        `Name: ${get('name')}`,
        `Email: ${get('email')}`,
        `Organization: ${get('org') || '-'}`,
        `What we need: ${needs}`,
        `When: ${get('when')}`,
        '',
        get('brief'),
      ].join('\n');
      return `mailto:${form.dataset.mailto}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
    };
    form.buildHref = buildHref;
    form.addEventListener('submit', e => {
      e.preventDefault();
      if (!form.reportValidity()) return;
      location.href = buildHref();
      if (status) status.textContent = 'Your email app should open with the brief written out. Press send there.';
    });
  }

  // --- Header colour: follows the section under it ----------------------------------
  const toned = $$('[data-tone]');
  let tones = [], tone = null;
  const measureTones = () => { tones = toned.map(el => { const r = el.getBoundingClientRect(); return { top: r.top + scrollY, bottom: r.bottom + scrollY, tone: el.dataset.tone }; }); };
  const chrome = () => {
    const probe = scrollY + 36;
    const t = tones.findLast(r => probe >= r.top && probe < r.bottom)?.tone || 'light';
    if (t !== tone) { html.classList.toggle('tone-dark', t === 'dark'); html.classList.toggle('tone-orange', t === 'orange'); tone = t; }
  };

  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches || /[?&]static\b/.test(location.search);
  if (reduce) {
    measureTones(); chrome();
    addEventListener('scroll', chrome, { passive: true });
    addEventListener('resize', () => { measureTones(); chrome(); });
    return;
  }
  html.classList.add('pg-live');

  // --- Title: words rise, then the square lands ---------------------------------------
  const EASE = 'cubic-bezier(0.16, 1, 0.3, 1)';
  const title = $('.pg-title');
  if (title) {
    const stop = $('.mx-stop', title);
    const nodes = [...title.childNodes];
    title.textContent = '';
    const words = [];
    for (const n of nodes) {
      if (n.nodeType === 3) {
        for (const part of n.textContent.split(/(\s+)/)) {
          if (!part) continue;
          if (/^\s+$/.test(part)) { title.append(' '); continue; }
          const w = document.createElement('span'); w.className = 'rw';
          const inner = document.createElement('span'); inner.textContent = part;
          w.append(inner); title.append(w); words.push(inner);
        }
      } else title.append(n);
    }
    // Keep the square with the last word, so it never wraps alone.
    if (stop && words.length) {
      const lastWord = words[words.length - 1].parentElement;
      const keep = document.createElement('span');
      keep.style.whiteSpace = 'nowrap';
      lastWord.before(keep);
      keep.append(lastWord, stop);
    }
    words.forEach((w, i) => w.animate([{ transform: 'translateY(110%)' }, { transform: 'none' }], { duration: 1000, delay: 120 + i * 60, easing: EASE, fill: 'both' }));
    stop?.animate([{ opacity: 0, transform: 'translateY(-140%)' }, { opacity: 1, transform: 'none' }], { duration: 650, delay: 120 + words.length * 60 + 380, easing: EASE, fill: 'both' });
  }

  // --- Words that darken as you read -------------------------------------------------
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
  const scrubs = $$('[data-scrub]').map(el => ({ el, words: $$('.w', el), last: [] }));
  const reveals = $$('[data-reveal]');
  const footMark = $('.ed-footer__mark');
  let vh = innerHeight;

  function measure() {
    vh = innerHeight;
    for (const s of scrubs) { const r = s.el.getBoundingClientRect(); s.top = r.top + scrollY; s.h = r.height; }
    for (const el of reveals) el._top = el.getBoundingClientRect().top + scrollY;
    if (footMark) { footMark._top = footMark.getBoundingClientRect().top + scrollY; footMark._h = footMark.offsetHeight; }
    measureTones();
  }

  function draw() {
    const y = scrollY;
    for (const s of scrubs) {
      const p = (vh * 0.88 - (s.top - y)) / (s.h + vh * 0.3);
      const n = s.words.length;
      for (let i = 0; i < n; i++) {
        const o = (0.16 + 0.84 * clamp01(p * n * 1.08 - i)).toFixed(2);
        if (s.last[i] !== o) { s.last[i] = o; s.words[i].style.setProperty('--o', o); }
      }
    }
    for (const el of reveals) {
      const p = out(clamp01((vh - (el._top - y)) / (vh * 0.85)));
      el.style.setProperty('--ri', `${lerp(12, 0, p).toFixed(2)}%`);
      el.style.setProperty('--rs', lerp(1.14, 1, p).toFixed(4));
    }
    if (footMark) {
      const p = out(clamp01((vh - (footMark._top - y)) / footMark._h));
      footMark.style.setProperty('--fy', `${lerp(45, 0, p).toFixed(2)}%`);
    }
    chrome();
  }

  let queued = false;
  const frame = () => { queued = false; draw(); };
  const request = () => { if (!queued) { queued = true; requestAnimationFrame(frame); } };
  const remeasure = () => { measure(); draw(); };
  remeasure();
  addEventListener('scroll', request, { passive: true });
  addEventListener('resize', remeasure);
  new ResizeObserver(remeasure).observe(document.body);
  document.fonts?.ready.then(remeasure);
  addEventListener('load', remeasure);
})();
