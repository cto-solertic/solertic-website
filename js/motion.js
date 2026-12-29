// Movement shared by every page. It runs when <html> has the class "mo", which a line in the head sets:
// on by default, off when the visitor's system asks for less motion, and either way if the visitor
// chooses with the switch in the footer (kept in this browser). Without it every page is complete and still.
//   - titles         rise line by line (TITLES)
//   - blocks         rise as they arrive, neighbours one after another (BLOCKS)
//   - pictures       drift inside their frame ([data-drift] and FRAMES)
//   - .stream        columns of work that keep moving; .tick, the line of client names
//   - .ft__mark      the wordmark's letters rise when the page ends
// Only transforms and opacity move, and nothing runs off screen. window.MO is what js/home.js uses.
(() => {
  const html = document.documentElement;
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const live = html.classList.contains('mo');

  // --- The switch in the footer ---------------------------------------------------------------
  const sw = document.querySelector('.ft__motion');
  if (sw) {
    sw.hidden = false;
    sw.setAttribute('aria-pressed', String(live));
    sw.querySelector('span').textContent = live ? 'on' : 'off';
    sw.addEventListener('click', () => {
      try { localStorage.setItem('solertic-motion', live ? 'off' : 'on'); } catch {}
      const u = new URL(location.href); u.searchParams.delete('motion');
      u.hash === '' ? location.replace(u) : (history.replaceState(null, '', u.pathname + u.search), location.reload());
    });
  }
  if (!live) return;

  // --- One loop for everything tied to the scroll: it eases toward the real position, so a notched
  //     wheel moves things as smoothly as a trackpad. It stops when the page is still. -------------
  const jobs = [];
  let y = scrollY, running = false, last = 0;
  const tick = t => {
    const dt = Math.min(50, t - last || 16); last = t;
    const to = scrollY;
    y += (to - y) * (1 - Math.exp(-dt / 85));
    if (Math.abs(to - y) < 0.4) y = to;
    for (const j of jobs) j.draw(y);
    if (y !== to) requestAnimationFrame(tick); else running = false;
  };
  const wake = () => { if (!running) { running = true; last = performance.now(); requestAnimationFrame(tick); } };
  const measureAll = () => { for (const j of jobs) j.measure?.(); for (const j of jobs) j.draw(y); };
  addEventListener('scroll', wake, { passive: true });
  let rt; new ResizeObserver(() => { clearTimeout(rt); rt = setTimeout(measureAll, 80); }).observe(document.body);
  const top = el => { let t = 0; for (let e = el; e; e = e.offsetParent) t += e.offsetTop; return t; };

  // Calls fn(true) when el comes on screen and fn(false) when it leaves.
  const seen = (el, fn, margin = '0px') => new IntersectionObserver(es => fn(es[es.length - 1].isIntersecting), { rootMargin: margin }).observe(el);
  // Loops stop off screen, in a hidden tab and when the visitor pauses them.
  const paused = () => html.classList.contains('is-paused') || document.hidden;
  window.MO = { add: j => { jobs.push(j); j.measure?.(); j.draw(y); }, wake, seen, top, paused };

  // --- Titles ------------------------------------------------------------------------------------
  const TITLES = 'h1, .hm-h2, .pg-h2, .mx-h2, .sd-block__title, .sd-hero__big, .hm-line, .cs-idea .cs-statement:not([data-scrub]), .cs-chapter h3, .close__lead, .close h2, .ab-where h2';
  const split = el => {
    const words = [];
    const walk = n => {
      for (const c of [...n.childNodes]) {
        if (c.nodeType === 1) { if (c.tagName !== 'BR') walk(c); continue; }
        if (c.nodeType !== 3 || !c.textContent.trim()) continue;
        const f = document.createDocumentFragment();
        for (const part of c.textContent.split(/([ \n\t]+)/)) {
          if (!part) continue;
          if (/^[ \n\t]+$/.test(part)) { f.append(' '); continue; }
          const o = document.createElement('span'), i = document.createElement('span');
          o.className = 'ln'; i.textContent = part; o.append(i); f.append(o); words.push(o);
        }
        c.replaceWith(f);
      }
    };
    walk(el);
    let line = -1, at = null;
    const tops = words.map(w => w.offsetTop);
    words.forEach((w, i) => { if (at === null || Math.abs(tops[i] - at) > 4) { line++; at = tops[i]; } w.style.setProperty('--l', line); });
    el.classList.add('is-split');
  };
  const show = new IntersectionObserver(es => {
    let n = 0;
    for (const e of es) if (e.isIntersecting) { e.target.style.setProperty('--n', Math.min(n++, 5)); e.target.classList.add('is-in'); show.unobserve(e.target); }
  }, { rootMargin: '0px 0px -10% 0px' });
  const start = () => {
    for (const el of $$(TITLES)) { split(el); show.observe(el); }
    for (const el of $$('.ab-values li')) { el.classList.add('is-armed'); show.observe(el); }
    // --- Blocks: only those still below the screen, so nothing visible blinks ---------------------
    const BLOCKS = '.hm-door, .hm-works__row li, .hm-why__grid article, .hm-pack, .mx-faq, .close__note, .sd-aud, .sd-face-wrap, .sd-packs > *, .sd-cards > *, .sd-plans > *, .ab-member, .ab-lead, .ab-where__text p, .cs-facts > div, .cs-chapter .cs-row p, .cs-credits > div, .wk-card, .lg-sec, .ct-form > *, .ct-cols > *, .ft__nav a, .ft__contact > *, [data-rise]';
    for (const el of $$(BLOCKS)) if (el.getBoundingClientRect().top > innerHeight * 0.96) { el.classList.add('rise'); show.observe(el); el.addEventListener('transitionend', e => { if (e.target === el && e.propertyName === 'transform') el.classList.remove('rise', 'is-in'); }); }
  };
  (document.fonts?.ready ? Promise.race([document.fonts.ready, new Promise(r => setTimeout(r, 500))]) : Promise.resolve()).then(() => { start(); html.classList.add('mo-go'); });

  // --- Pictures drift inside their frame ------------------------------------------------------------
  const FRAMES = '.hm-door__pic img, .hm-works__pic img, .wk-card__img img, .cs-fig--hero img, .cs-grid .cs-fig img, [data-drift]';
  for (const img of $$(FRAMES)) {
    const box = img.parentElement;
    let a = 0, h = 0;
    img.classList.add('drift');
    MO.add({
      measure() { a = top(box); h = box.offsetHeight; },
      draw(y) {
        const p = (y + innerHeight - a) / (innerHeight + h);
        if (p > -0.1 && p < 1.1) img.style.setProperty('--dy', `${((p - 0.5) * 11).toFixed(2)}%`);
      },
    });
  }
  // The big letters on the sky move a little slower than the page.
  for (const l of $$('.sky__letter')) MO.add({ draw(y) { if (y < innerHeight * 1.2) l.style.translate = `0 ${(y * 0.16).toFixed(1)}px`; } });

  // --- Streams and the line of names: a second copy follows the first, so the loop has no seam ------------
  for (const s of $$('.stream__in, .tick__in')) {
    for (const k of [...s.children]) { const c = k.cloneNode(true); c.setAttribute('aria-hidden', 'true'); s.append(c); }
    s.classList.add('is-loop');
    seen(s.parentElement, on => s.classList.toggle('is-off', !on), '100px');
  }
  const ICONS = '<svg class="hi" viewBox="0 0 24 24" width="24" height="24" fill="none" aria-hidden="true"><path d="M4 7C4 5.58579 4 4.87868 4.43934 4.43934C4.87868 4 5.58579 4 7 4C8.41421 4 9.12132 4 9.56066 4.43934C10 4.87868 10 5.58579 10 7V17C10 18.4142 10 19.1213 9.56066 19.5607C9.12132 20 8.41421 20 7 20C5.58579 20 4.87868 20 4.43934 19.5607C4 19.1213 4 18.4142 4 17V7Z" stroke="currentColor" stroke-width="1.5"/><path d="M14 7C14 5.58579 14 4.87868 14.4393 4.43934C14.8787 4 15.5858 4 17 4C18.4142 4 19.1213 4 19.5607 4.43934C20 4.87868 20 5.58579 20 7V17C20 18.4142 20 19.1213 19.5607 19.5607C19.1213 20 18.4142 20 17 20C15.5858 20 14.8787 20 14.4393 19.5607C14 19.1213 14 18.4142 14 17V7Z" stroke="currentColor" stroke-width="1.5"/></svg><svg class="hi" viewBox="0 0 24 24" width="24" height="24" fill="none" aria-hidden="true"><path d="M18.8906 12.846C18.5371 14.189 16.8667 15.138 13.5257 17.0361C10.296 18.8709 8.6812 19.7884 7.37983 19.4196C6.8418 19.2671 6.35159 18.9776 5.95624 18.5787C5 17.6139 5 15.7426 5 12C5 8.2574 5 6.3861 5.95624 5.42132C6.35159 5.02245 6.8418 4.73288 7.37983 4.58042C8.6812 4.21165 10.296 5.12907 13.5257 6.96393C16.8667 8.86197 18.5371 9.811 18.8906 11.154C19.0365 11.7084 19.0365 12.2916 18.8906 12.846Z" stroke="currentColor" stroke-linejoin="round" stroke-width="1.5"/></svg>';
  for (const s of $$('.stream')) {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'mo-pause'; b.setAttribute('aria-pressed', 'false'); b.setAttribute('aria-label', 'Pause the moving pictures'); b.innerHTML = ICONS;
    b.addEventListener('click', () => b.setAttribute('aria-pressed', String(html.classList.toggle('is-paused'))));
    (s.closest('.hm-hero__stage') || s.parentElement).append(b);
  }
  // The names speed up with the scroll.
  for (const t of $$('.tick')) {
    let prev = y, k = 0, busy = false;
    const lean = () => { k *= 0.92; t.style.setProperty('--lean', `${(-k).toFixed(1)}px`); if (Math.abs(k) > 0.3) requestAnimationFrame(lean); else busy = false; };
    MO.add({ draw(y) { k = Math.max(-160, Math.min(160, k + (y - prev) * 0.35)); prev = y; if (!busy && Math.abs(k) > 0.3) { busy = true; requestAnimationFrame(lean); } } });
  }

  // --- The wordmark at the end of the page: its eight letters rise, then the dot lands on the i --------------
  const mark = document.querySelector('.ft__mark svg'), use = mark?.querySelector('use');
  if (use) {
    const href = use.getAttribute('href'), NS = 'http://www.w3.org/2000/svg';
    const cuts = [0, 494, 1041, 1316, 1806, 2240, 2582, 2847, 3310];
    const defs = document.createElementNS(NS, 'defs'); mark.prepend(defs);
    const add = (id, x, y0, w, h, cls, n) => {
      const cp = document.createElementNS(NS, 'clipPath'); cp.id = id;
      const r = document.createElementNS(NS, 'rect'); for (const [k, v] of Object.entries({ x, y: y0, width: w, height: h })) r.setAttribute(k, v);
      cp.append(r); defs.append(cp);
      const g = document.createElementNS(NS, 'g'), c = document.createElementNS(NS, 'g'), u = use.cloneNode();
      u.setAttribute('href', href); u.setAttribute('width', 3310); u.setAttribute('height', 702);
      c.setAttribute('clip-path', `url(#${id})`); c.append(u); g.append(c); g.setAttribute('class', cls); g.style.setProperty('--i', n); mark.append(g);
    };
    for (let i = 0; i < 8; i++) add(`ftc${i}`, cuts[i], i === 6 ? 180 : 0, cuts[i + 1] - cuts[i], 702, 'ft__l', i);
    add('ftcd', cuts[6], 0, cuts[7] - cuts[6], 180, 'ft__l ft__l--dot', 8);
    use.remove();
    const box = mark.parentElement;
    box.classList.add('is-armed');
    new IntersectionObserver((es, o) => { if (es[0].isIntersecting) { box.classList.add('is-in'); o.disconnect(); } }, { threshold: 0.25 }).observe(box);
  }

  // --- A project's picture grows into its page (browsers with cross-page transitions; others just load) -----
  addEventListener('click', e => {
    const a = e.target.closest('a[href*="work/"], .cs-next__link'), img = a?.querySelector('.wk-card__img, .hm-works__pic, .cs-next__img');
    if (!img || e.metaKey || e.ctrlKey) return;
    for (const f of $$('.cs-fig--hero')) f.style.viewTransitionName = 'none';
    img.style.viewTransitionName = 'shot';
  });
  addEventListener('pageshow', e => { if (e.persisted) for (const el of $$('[style*="view-transition-name"]')) el.style.viewTransitionName = ''; });
})();
