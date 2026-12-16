// Small motions on the homepage that work with or without the travelling dot (js/mix.js):
//   - [data-art]   orange line drawings that draw themselves in as they arrive, and again under the pointer
//   - .mx-faq      questions that slide open, with the answer streaming in very fast, like generated text
// With reduced motion, drawings show at once and questions open plainly.
(() => {
  const html = document.documentElement;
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
