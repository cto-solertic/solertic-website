// Inner pages: the quote form, and a few small motions declared in the markup.
//   [data-mailto]     the quote form (contact.html): sends to the Worker, or opens an email draft
//   [data-scrub]      a statement whose words darken as it passes up the screen
//   [data-reveal]     a picture that opens the first time it is seen
// Under reduced motion (or ?static) only the form runs: everything is simply in place.
(() => {
  const html = document.documentElement;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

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
          say('Thank you. Your brief is with us, and we will reply by email.', 'sent');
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

  if (matchMedia('(prefers-reduced-motion: reduce)').matches || /[?&]static\b/.test(location.search)) return;

  // --- Pictures open once, as they come into view --------------------------------------
  // Only pictures still below the screen are closed first, so nothing on screen flickers.
  const io = new IntersectionObserver(entries => {
    for (const e of entries) if (e.isIntersecting) { e.target.classList.remove('is-closed'); io.unobserve(e.target); }
  }, { rootMargin: '0px 0px -8% 0px' });
  for (const el of $$('[data-reveal]')) if (el.getBoundingClientRect().top > innerHeight) { el.classList.add('is-closed'); io.observe(el); }
  html.classList.add('pg-live');

  // --- Statements: each word goes from pale to full as the block passes ------------------
  const scrubs = $$('[data-scrub]').map(el => {
    const words = el.textContent.trim().split(/\s+/).map(t => { const w = document.createElement('span'); w.className = 'w'; w.textContent = t; return w; });
    el.replaceChildren(...words.flatMap((w, i) => i ? [' ', w] : [w]));
    return { el, words };
  });
  if (!scrubs.length) return;
  const draw = () => {
    for (const { el, words } of scrubs) {
      const r = el.getBoundingClientRect();
      if (r.bottom < -200 || r.top > innerHeight + 200) continue;
      // From when its top is 85% down the screen until it has risen by its height and a quarter screen.
      const p = (innerHeight * 0.85 - r.top) / Math.max(1, r.height + innerHeight * 0.25);
      words.forEach((w, i) => w.style.setProperty('--o', Math.min(1, Math.max(0.3, 0.3 + (p * (words.length + 4) - i) * 0.35)).toFixed(2)));
    }
  };
  let queued = false;
  addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(() => { queued = false; draw(); }); } }, { passive: true });
  addEventListener('resize', draw);
  draw();
})();
