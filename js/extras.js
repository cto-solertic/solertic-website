// Small motions on the homepage and the inner pages, with or without the travelling dot:
//   - [data-dot-hug] blocks whose words turn white while the blue dot sits behind them
//   - [data-art]   blue line drawings that draw themselves in as they arrive, and again under the pointer
//   - .mx-faq      questions that slide open, with the answer streaming in very fast, like generated text
// With reduced motion, drawings show at once and questions open plainly.
(() => {
  const html = document.documentElement;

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

  // --- Team (About): the portrait chosen opens out within the row ------------------------------
  // It takes the room that is left, with its bio beside it, and the others narrow to strips (up to 1000px the five are a
  // list and it takes the list's place). Nothing floats over the page, and the section stays one screen tall. The
  // close button, Escape, the portrait again, a click outside or leaving the section close it.
  const teamWrap = document.querySelector('.ab-team-wrap');
  if (teamWrap) {
    html.classList.add('js-team');
    const sec = teamWrap.closest('section'), lead = sec.querySelector('.ab-lead'), team = teamWrap.querySelector('.ab-team');
    const items = [...team.children], rows = matchMedia('(max-width: 1000px)');
    let now = -1, names = 60;
    const X = '<svg class="hi" viewBox="0 0 24 24" width="24" height="24" fill="none" aria-hidden="true"><path d="M18.9991 19L5 5.00098" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><path d="M19 5L5.00098 19" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    for (const li of items) {
      const panel = document.createElement('div'), bio = li.querySelector('.ab-member__bio'), shut = document.createElement('button');
      panel.className = 'ab-panel';
      for (const part of ['name', 'role']) { const p = document.createElement('p'); p.className = `ab-panel__${part}`; p.textContent = li.querySelector(`.ab-member__${part}`).textContent; panel.append(p); }
      panel.append(bio);
      shut.type = 'button'; shut.className = 'ab-panel__close'; shut.innerHTML = X;
      shut.setAttribute('aria-label', `Close ${li.querySelector('.ab-member__name').textContent}`);
      shut.addEventListener('click', () => close());
      li.append(shut, panel);
      li.querySelector('.ab-member__btn').addEventListener('click', () => { const i = items.indexOf(li); if (i === now) close(); else open(i); });
    }
    const tracks = () => {
      const list = rows.matches, five = f => items.map((_, i) => f(i === now)).join(' ');
      team.style.gridTemplateColumns = list ? '' : five(on => now < 0 ? '1fr' : on ? '4fr' : '0.25fr');
      team.style.gridTemplateRows = list ? five(on => now < 0 ? 'var(--ph)' : on ? 'var(--oh)' : '0px') : '';
      team.style.gap = list ? (now < 0 ? 'var(--rg)' : '0px') : '';
    };
    const fit = () => {
      const w = teamWrap.getBoundingClientRect(), l = lead.getBoundingClientRect(), gap = parseFloat(getComputedStyle(teamWrap.parentElement).getPropertyValue('--gutter')) || 20;
      const oh = Math.floor(w.bottom - l.top - 4), set = (k, v) => team.style.setProperty(k, `${Math.round(v)}px`);
      team.classList.add('is-set');
      set('--oh', oh);
      if (rows.matches) {
        const rg = w.height > 420 ? 12 : 8;
        set('--rg', rg); set('--ph', Math.min(150, (w.height - rg * 4) / 5)); set('--pw', Math.min(150, oh * 0.24, w.width * 0.32));
      } else {
        const col = team.children[0], g = parseFloat(getComputedStyle(team).columnGap) || gap, cw = (w.width - g * 4) / 5, wide = (w.width - g * 4) * 0.8;
        const pw = Math.min(310, oh * 0.62, wide * 0.32), pad = Math.min(36, Math.max(20, innerWidth * 0.024));
        // Room for the names and roles, measured while the row is closed.
        if (now < 0) names = Math.max(...items.map(li => li.querySelector('.ab-member__btn').scrollHeight - li.querySelector('.ab-member__photo').offsetHeight));
        set('--nh', names); set('--ph', Math.min(cw * 1.25, w.height - names)); set('--pw', pw); set('--tw', wide - pw - pad * 2);
      }
      tracks();
      requestAnimationFrame(() => requestAnimationFrame(() => team.classList.remove('is-set')));
    };
    const show = () => {
      team.classList.toggle('is-open', now >= 0); sec.classList.toggle('has-open', now >= 0);
      items.forEach((li, i) => { li.classList.toggle('is-open', i === now); li.querySelector('.ab-member__btn').setAttribute('aria-expanded', String(i === now)); });
      tracks();
    };
    const open = i => { team.classList.remove('is-set'); now = i; items[i].querySelector('.ab-panel').scrollTop = 0; show(); };
    const close = (back = true) => {
      if (now < 0) return;
      const btn = items[now].querySelector('.ab-member__btn');
      team.classList.remove('is-set'); now = -1; show();
      if (back) btn.focus({ preventScroll: true });
    };
    document.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
    document.addEventListener('pointerdown', e => { if (now >= 0 && !e.target.closest('.ab-member')) close(false); });
    new IntersectionObserver(([e]) => { if (e.intersectionRatio < 0.35) close(false); }, { threshold: [0, 0.35, 0.7] }).observe(sec);
    fit(); addEventListener('resize', fit); document.fonts?.ready.then(fit); addEventListener('load', fit);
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
    let anim = null, stream = 0, shutting = false;
    const stop = () => { anim?.cancel(); anim = null; cancelAnimationFrame(stream); answer.textContent = full; };
    sum.addEventListener('click', e => {
      e.preventDefault();
      const from = d.offsetHeight;
      stop();
      if (!d.open || shutting) {   // pressed again while it closes: it opens from where it is
        d.open = true; shutting = false;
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
        shutting = true;
        anim.onfinish = () => { d.open = false; anim = null; shutting = false; };
      }
    });
  }
})();
