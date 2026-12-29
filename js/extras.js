// Small motions on the homepage and the business and development pages, with or without the travelling dot:
//   - .sd-menu     the section menu marks the section in view
//   - .sd-flip     cards that turn over to show what is included
//   - .sd-hero     the opening that holds: headline first, then the supporting line
//   - [data-dot-hug] blocks whose words turn white while the blue dot sits behind them
//   - .sd-sheet    sheets that slide up over each other; the covered one steps back and blurs
//   - .sd-prow     price list rows that pop out in place to show more, and settle back
//   - [data-art]   blue line drawings that draw themselves in as they arrive, and again under the pointer
//   - .mx-faq      questions that slide open, with the answer streaming in very fast, like generated text
// With reduced motion, drawings show at once and questions open plainly.
(() => {
  const html = document.documentElement;

  // --- Section menu (business and development pages): the section in view is marked --------
  const menu = document.querySelector('.sd-menu');
  if (menu) {
    const links = [...menu.querySelectorAll('a[href^="#"]')];
    const targets = links.map(a => document.getElementById(a.getAttribute('href').slice(1))).filter(Boolean);
    let on = null;
    const mark = () => {
      const line = innerHeight * 0.35;
      let cur = null;
      for (const t of targets) if (t.getBoundingClientRect().top <= line) cur = t;
      if (cur === on) return;
      on = cur;
      links.forEach(a => {
        const is = cur && a.getAttribute('href') === `#${cur.id}`;
        a.classList.toggle('is-on', !!is);
        // On narrow screens the menu scrolls sideways: bring the marked one into it (never the page).
        if (is) a.parentElement.scrollTo({ left: Math.max(0, a.offsetLeft - 24), behavior: 'smooth' });
      });
    };
    addEventListener('scroll', () => requestAnimationFrame(mark), { passive: true });
    mark();
  }

  // --- Cards that turn over (business and development pages) --------------------------------
  // The front says what it is and what it costs; "See what is included" turns it to the back.
  // The face that is turned away is inert, so keyboard and screen readers only meet the one in view.
  const flips = [...document.querySelectorAll('.sd-flip')];
  if (flips.length) {
    html.classList.add('js-flip');
    for (const card of flips) {
      const front = card.querySelector('.sd-face--front'), back = card.querySelector('.sd-face--back');
      const set = on => {
        card.classList.toggle('is-flipped', on);
        front.inert = on; back.inert = !on;
        card.querySelectorAll('.sd-turn').forEach(b => b.setAttribute('aria-expanded', String(on)));
        (on ? back : front).querySelector('.sd-turn')?.focus({ preventScroll: true });
      };
      back.inert = true;
      card.querySelectorAll('.sd-turn').forEach(b => b.addEventListener('click', () => set(!card.classList.contains('is-flipped'))));
    }
  }

  // --- The opening that holds (business and development pages) ------------------------------
  // First the headline and the buttons; a third of the way through the hold, the supporting line.
  const steps = document.querySelector('.sd-hero');
  if (steps && steps.hasAttribute('data-pin')) {
    const tick = () => {
      const r = steps.getBoundingClientRect(), p = -r.top / Math.max(1, r.height - innerHeight);
      steps.classList.toggle('is-2', p > 0.4);
    };
    addEventListener('scroll', () => requestAnimationFrame(tick), { passive: true });
    tick();
  }

  // --- Sheets (business and development pages) -------------------------------------------------
  // Each sticks under the menu; a sheet taller than the screen sticks by its bottom edge, so all of
  // it is read before the next one slides up over it. The covered sheet steps back and blurs.
  const sheets = [...document.querySelectorAll('.sd-sheet')];
  if (sheets.length) {
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const menuEl = document.querySelector('.sd-menu');
    let stick = 0, vh = innerHeight;
    const size = () => {
      vh = innerHeight;
      stick = menuEl ? (parseFloat(getComputedStyle(menuEl).top) || 0) + menuEl.offsetHeight : 0;
      for (const s of sheets) {
        s._top = Math.min(stick, vh - s.offsetHeight);
        s.style.setProperty('--sheet-top', `${s._top.toFixed(1)}px`);
        s.style.setProperty('--sheet-o', `${(vh * 0.5 - s._top).toFixed(1)}px`);
      }
      tick();
    };
    const tick = () => {
      if (still) return;
      for (let i = 0; i < sheets.length - 1; i++) {
        const s = sheets[i], top = sheets[i + 1].getBoundingClientRect().top;
        const k = Math.round(Math.min(1, Math.max(0, (vh - top) / Math.max(1, vh - stick))) * 1000) / 1000;
        if (k === s._k) continue;
        s._k = k;
        s.style.setProperty('--k', k);
        s.style.transform = k ? `scale(${(1 - 0.07 * k).toFixed(4)})` : '';
        s.style.filter = k > 0.01 ? `blur(${(k * 6).toFixed(2)}px)` : '';
      }
    };
    let queued = false;
    addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(() => { queued = false; tick(); }); } }, { passive: true });
    addEventListener('resize', size);
    new ResizeObserver(size).observe(document.body);
    size();
  }

  // --- Price list rows that pop out (business and development pages) ------------------------
  // A row lifts where it is into a card over the others and opens to show what it is; clicking it
  // again, clicking anywhere else or Escape settles it back into the list.
  const plist = document.querySelector('.sd-plist__rows');
  if (plist) {
    html.classList.add('js-prow');
    let open = null;
    const set = (li, on) => {
      li.classList.toggle('is-open', on);
      li.querySelector('.sd-prow__btn').setAttribute('aria-expanded', String(on));
      li.querySelector('.sd-prow__more').inert = !on;
    };
    const close = () => { if (open) { set(open, false); open = null; plist.classList.remove('has-open'); } };
    for (const li of plist.querySelectorAll('.sd-prow')) {
      li.querySelector('.sd-prow__more').inert = true;
      li.querySelector('.sd-prow__btn').addEventListener('click', () => {
        const was = open === li;
        close();
        if (!was) { open = li; set(li, true); plist.classList.add('has-open'); }
      });
    }
    document.addEventListener('click', e => { if (open && !open.contains(e.target)) close(); });
    document.addEventListener('keydown', e => {
      if (e.key !== 'Escape' || !open) return;
      const btn = open.querySelector('.sd-prow__btn');
      close(); btn.focus();
    });
  }

  // --- Titles the blue dot hugs: white while it sits behind them, navy otherwise ----------
  const hugs = [...document.querySelectorAll('[data-dot-hug]')];
  if (hugs.length) {
    const check = () => {
      const dot = document.querySelector('.dot');
      if (!dot) return;
      const d = dot.getBoundingClientRect();
      for (const h of hugs) {
        const b = h.getBoundingClientRect();
        const ix = Math.max(0, Math.min(d.right, b.right) - Math.max(d.left, b.left)), iy = Math.max(0, Math.min(d.bottom, b.bottom) - Math.max(d.top, b.top));
        h.classList.toggle('is-hugged', ix * iy > b.width * b.height * 0.6);
      }
    };
    const loop = () => { check(); requestAnimationFrame(loop); };
    requestAnimationFrame(loop);
  }

  // --- Insights filters: show one kind of piece (article, guide, video) or all ---------------
  const inFilters = [...document.querySelectorAll('.in-filter')];
  if (inFilters.length) {
    const cards = [...document.querySelectorAll('.in-card')];
    for (const b of inFilters) b.addEventListener('click', () => {
      const kind = b.dataset.kind;
      inFilters.forEach(x => x.setAttribute('aria-pressed', String(x === b)));
      cards.forEach(c => { c.hidden = kind !== 'all' && c.dataset.kind !== kind; });
    });
  }

  // --- Team (About): a card out of the chosen portrait ---------------------------------------
  // The card is placed over the grid, starting at the portrait chosen (it opens toward the side with
  // room); the others stay where they are underneath. It grows out of the portrait: clipped to the
  // portrait's box at first, then to the whole card. Button, Escape or a click outside close it, and
  // focus goes back to the portrait.
  const teamWrap = document.querySelector('.ab-team-wrap');
  if (teamWrap) {
    html.classList.add('js-team');
    const card = teamWrap.querySelector('.ab-card'), cardImg = card.querySelector('.ab-card__photo img');
    const cName = card.querySelector('.ab-card__name'), cRole = card.querySelector('.ab-card__role span'), cBio = card.querySelector('.ab-card__bio');
    const btns = [...teamWrap.querySelectorAll('.ab-member__btn')];
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
    let openBtn = null, anim = null;
    const place = btn => {
      const w = teamWrap.getBoundingClientRect(), ph = btn.querySelector('.ab-member__photo').getBoundingClientRect();
      const narrow = matchMedia('(max-width: 760px)').matches;
      const gap = parseFloat(getComputedStyle(teamWrap.firstElementChild).columnGap) || 0;
      const width = narrow ? w.width : Math.min(w.width, Math.max(ph.width * 2 + gap, 860));
      const left = narrow ? 0 : Math.min(ph.left - w.left, w.width - width);
      card.style.left = `${left}px`;
      card.style.top = `${ph.top - w.top}px`;
      card.style.width = `${width}px`;
      card.style.setProperty('--pw', `${narrow ? Math.round(width * 0.45) : ph.width}px`);
      return { dx: ph.left - w.left - left, ph };
    };
    const close = (back = true) => {
      if (!openBtn) return;
      const btn = openBtn;
      openBtn = null;
      btn.setAttribute('aria-expanded', 'false');
      const done = () => { card.hidden = true; };
      anim?.cancel();
      if (still) done();
      else {
        const ph = btn.querySelector('.ab-member__photo').getBoundingClientRect();
        const c = card.getBoundingClientRect();
        anim = card.animate([{ clipPath: 'inset(0 round 16px)', opacity: 1 }, { clipPath: `inset(${ph.top - c.top}px ${c.right - ph.right}px ${c.bottom - ph.bottom}px ${ph.left - c.left}px round 4px)`, opacity: 0.6 }],
          { duration: 240, easing: 'cubic-bezier(0.4, 0, 1, 1)' });
        anim.onfinish = done;
      }
      if (back) btn.focus({ preventScroll: true });
    };
    const open = btn => {
      if (openBtn === btn) return close();
      if (openBtn) close(false);
      openBtn = btn;
      const li = btn.closest('.ab-member');
      const im = btn.querySelector('img');
      cardImg.src = im.currentSrc || im.src;
      cName.textContent = btn.querySelector('.ab-member__name').textContent;
      cRole.textContent = btn.querySelector('.ab-member__role')?.textContent || '';
      cBio.replaceChildren(...[...li.querySelector('.ab-member__bio').children].map(n => n.cloneNode(true)));
      card.hidden = false;
      const { ph } = place(btn);
      btn.setAttribute('aria-expanded', 'true');
      anim?.cancel();
      if (!still) {
        const c = card.getBoundingClientRect();
        anim = card.animate([{ clipPath: `inset(${ph.top - c.top}px ${c.right - ph.right}px ${c.bottom - ph.bottom}px ${ph.left - c.left}px round 4px)` }, { clipPath: 'inset(0 round 16px)' }],
          { duration: 420, easing: 'cubic-bezier(0.23, 1, 0.32, 1)' });
        for (const el of [cName, card.querySelector('.ab-card__role'), cBio]) el.animate([{ opacity: 0, transform: 'translateY(6px)' }, { opacity: 1, transform: 'none' }], { duration: 320, delay: 120, easing: 'cubic-bezier(0.23, 1, 0.32, 1)', fill: 'backwards' });
      }
      card.querySelector('.ab-card__close').focus({ preventScroll: true });
      // If the card runs past the bottom of the screen, bring its top just under the header.
      const r = card.getBoundingClientRect(), head = (document.querySelector('.ed-header')?.offsetHeight || 72) + 20;
      if (r.bottom > innerHeight && r.top > head) scrollBy({ top: Math.min(r.top - head, r.bottom - innerHeight + 24), behavior: still ? 'auto' : 'smooth' });
    };
    btns.forEach(b => b.addEventListener('click', () => open(b)));
    card.querySelector('.ab-card__close').addEventListener('click', () => close());
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && openBtn) close(); });
    document.addEventListener('pointerdown', e => { if (openBtn && !card.contains(e.target) && !e.target.closest('.ab-member__btn')) close(false); });
    addEventListener('resize', () => { if (openBtn) place(openBtn); });
  }

  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const EASE = 'cubic-bezier(0.23, 1, 0.32, 1)';

  // --- Drawings ------------------------------------------------------------------------------
  const arts = [...document.querySelectorAll('[data-art]')];
  if (arts.length) {
    html.classList.add('js-art');
    for (const el of arts) {
      el.querySelectorAll('.mx-art path').forEach((p, i) => { p.setAttribute('pathLength', '1'); p.style.setProperty('--i', i); });
    }
    const io = new IntersectionObserver(entries => {
      for (const e of entries) if (e.isIntersecting) { e.target.classList.add('is-drawn'); io.unobserve(e.target); }
    }, { threshold: 0.35 });
    arts.forEach(el => io.observe(el));
    // Under the pointer the drawing runs again.
    for (const el of arts) el.addEventListener('pointerenter', e => {
      if (e.pointerType !== 'mouse' || !el.classList.contains('is-drawn')) return;
      el.classList.remove('is-drawn'); void el.offsetWidth; el.classList.add('is-drawn');
    });
  }

  // --- Questions -----------------------------------------------------------------------------
  for (const d of document.querySelectorAll('.mx-faq')) {
    const sum = d.querySelector('summary'), answer = d.querySelector('p');
    if (!sum || !answer) continue;
    const full = answer.textContent;
    let anim = null, stream = 0;
    const stop = () => { anim?.cancel(); anim = null; cancelAnimationFrame(stream); answer.textContent = full; };
    sum.addEventListener('click', e => {
      e.preventDefault();
      const from = d.offsetHeight;
      stop();
      if (!d.open) {
        d.open = true;
        const to = d.offsetHeight;
        anim = d.animate([{ height: `${from}px` }, { height: `${to}px` }], { duration: 260, easing: EASE });
        anim.onfinish = () => { anim = null; };
        // The answer streams in: a few characters a frame, the whole answer in about a third of a second.
        const step = Math.max(3, Math.ceil(full.length / 20));
        const caret = document.createElement('span');
        caret.className = 'mx-caret'; caret.setAttribute('aria-hidden', 'true');
        let n = 0;
        answer.textContent = '';
        const tick = () => {
          n = Math.min(full.length, n + step);
          answer.textContent = full.slice(0, n);
          if (n < full.length) { answer.append(caret); stream = requestAnimationFrame(tick); }
        };
        tick();
      } else {
        const to = sum.offsetHeight + parseFloat(getComputedStyle(d).paddingTop) + parseFloat(getComputedStyle(d).paddingBottom);
        anim = d.animate([{ height: `${from}px` }, { height: `${to}px` }], { duration: 200, easing: EASE });
        anim.onfinish = () => { d.open = false; anim = null; };
      }
    });
  }
})();
