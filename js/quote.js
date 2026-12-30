// The instant quote (quote.html, built by source/build_quote.py): four steps, one question each.
//   1 who it is for   2 what they need (the price adds up as they pick)   3 when   4 the price, then where to send it
// A link can start it further on: quote?for=business&service=Launch%20Kit opens step 2 with the Launch Kit picked.
// The brief goes to /api/quote (worker/index.js), which files it in SharePoint and emails the team. If that cannot
// work, it opens as an email draft instead, so nothing is lost.
(() => {
  const html = document.documentElement, root = document.querySelector('.qt'), form = root?.querySelector('form');
  if (!form) return;
  const $ = s => root.querySelector(s), $$ = s => [...root.querySelectorAll(s)];
  const { items, alias } = JSON.parse($('#qt-data').textContent);
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const EASE = 'cubic-bezier(0.23, 1, 0.32, 1)', opened = Date.now();
  const h1 = $('h1'), say = $('.qt-say'), sum = $('.qt-sum'), num = $('.qt-num'), from = $('.qt-from'), month = $('.qt-month'), next = $('.qt-next'), back = $('.qt-back'), error = $('.qt-error'), live = $('.qt-live');
  let step = 1, cur = 'cad', shown = 0, count = 0, side = '';

  const value = n => form.querySelector(`[name="${n}"]:checked`)?.value || '';
  const picked = () => $$('[name="item"]:checked').map(i => ({ id: i.value, ...items[i.value] }));
  const money = n => `${cur.toUpperCase()} ${Math.round(n).toLocaleString('en-CA')}`;
  const priceOf = i => `${i.from ? 'From ' : ''}${money(i[cur])}${i.month ? ' a month' : i.unit ? ` ${i.unit}` : ''}`;
  const totals = () => { const p = picked(), once = p.filter(i => !i.month), monthly = p.filter(i => i.month), add = l => l.reduce((t, i) => t + i[cur], 0); return { p, once: add(once), monthly: add(monthly), from: once.some(i => i.from), fees: p.some(i => i.fees) }; };

  // --- The price: counts up to its new value -----------------------------------------------
  function price(quick) {
    const t = totals(), main = t.once || t.monthly, only = !t.once && t.monthly;
    sum.hidden = !t.p.length || step === 1;
    $('.qt-cur').hidden = side !== 'business';
    from.textContent = t.from || only ? 'From' : '';
    month.textContent = [only ? 'a month' : t.monthly ? `and from ${money(t.monthly)} a month` : '', t.fees ? 'plus platform fees' : ''].filter(Boolean).join(', ');
    cancelAnimationFrame(count);
    if (calm || quick) { shown = main; num.textContent = money(main); return; }
    const a = shown, t0 = performance.now(), ms = step === 4 ? 900 : 450;
    const tick = now => { const k = Math.min(1, (now - t0) / ms); shown = a + (main - a) * (1 - (1 - k) ** 4); num.textContent = money(shown); if (k < 1) count = requestAnimationFrame(tick); };
    tick(t0);
  }
  // A small square carries what was picked over to the price.
  function carry(el) {
    if (calm) return;
    const a = el.getBoundingClientRect(), b = num.getBoundingClientRect();
    if (!b.width) return;
    const bit = document.createElement('i'); bit.className = 'qt-bit'; document.body.append(bit);
    const x0 = a.left + 18, y0 = a.top + a.height / 2 - 9, x1 = b.left + 8, y1 = b.top + b.height / 2 - 9;
    bit.animate([{ transform: `translate(${x0}px, ${y0}px)` }, { transform: `translate(${(x0 + x1) / 2}px, ${Math.min(y0, y1) - 40}px) rotate(90deg)`, offset: 0.5 }, { transform: `translate(${x1}px, ${y1}px) rotate(180deg) scale(0.5)`, opacity: 0.2 }], { duration: 480, easing: 'cubic-bezier(0.4, 0, 0.2, 1)' }).onfinish = () => {
      bit.remove();
      num.animate([{ transform: 'scale(1)' }, { transform: 'scale(1.045)' }, { transform: 'none' }], { duration: 260, easing: EASE });
    };
  }

  // --- The steps -----------------------------------------------------------------------------
  const TEXT = {
    1: () => ['Your Price in About a Minute', 'Four quick steps. You see the price before you give us your name.'],
    2: () => { const n = picked().length; return ['What Do You Need?', $('[name="help"]').checked ? 'No problem. We will help you choose.' : n > 1 ? `${n} picked. Add more, or go on.` : n ? 'Good start. Add more, or go on.' : 'Pick one or more. The price adds up as you go.']; },
    3: () => ['When Do You Need It?', 'Almost there. One more question, then your price.'],
    4: () => picked().length ? ['Here Is Your Price', 'Send it to us, and we reply with a fixed written quote in less than 24 hours.'] : ['Let Us Help You Choose', 'Tell us where to reach you. We reply with a suggestion and a price in less than 24 hours.'],
    5: () => ['Thank You', ''],
  };
  const words = () => { const [a, b] = TEXT[step](); if (h1.textContent !== a) h1.textContent = a; if (say.textContent !== b) say.textContent = b; };
  const ready = () => step === 2 ? picked().length > 0 || $('[name="help"]').checked : true;
  function foot() {
    back.hidden = step === 1 || step === 5;
    next.hidden = step !== 2 && step !== 4;
    next.textContent = step === 4 ? (picked().length ? 'Send me the fixed quote' : 'Send') : 'Next';
    next.type = 'button'; next.disabled = !ready();
  }
  function show(to, { push = true, focus = true } = {}) {
    const way = to < step ? -1 : 1, old = step;
    step = to;
    for (const s of $$('.qt-step')) s.hidden = +s.dataset.step !== to;
    const bar = $('.qt-bar'); bar.setAttribute('aria-valuenow', Math.min(4, to)); bar.style.setProperty('--p', [0, 0.12, 0.4, 0.7, 0.92, 1][to]);
    html.classList.toggle('is-priced', to >= 4);
    for (const g of $$('.qt-picks')) g.hidden = g.dataset.for !== side;
    if (to === 4) lines();
    if (to === 4 && !calm) shown = 0;
    error.textContent = '';
    words(); foot(); price(to !== 4);
    if (to === 5) sum.hidden = true;
    const pane = $(`.qt-step[data-step="${to}"]`); pane.scrollTop = 0;
    if (!calm && old !== to) {
      pane.animate([{ opacity: 0, transform: `translateX(${way * 28}px)` }, { opacity: 1, transform: 'none' }], { duration: 340, easing: EASE });
      $('.qt-head').animate([{ opacity: 0, transform: 'translateY(10px)' }, { opacity: 1, transform: 'none' }], { duration: 340, easing: EASE });
    }
    if (push) history.pushState({ step: to }, '');
    if (focus) h1.focus({ preventScroll: true });
    scrollTo({ top: 0, behavior: 'instant' });
  }
  function lines() {
    const ul = $('.qt-lines'), p = picked(); ul.hidden = !p.length; ul.textContent = '';
    p.forEach((i, k) => {
      const li = document.createElement('li'), b = document.createElement('b'), t = document.createElement('small');
      b.textContent = priceOf(i); t.textContent = i.time ? `Ready in ${i.time}` : 'Billed monthly';
      li.append(i.name, b, t); ul.append(li);
      if (!calm) li.animate([{ opacity: 0, transform: 'translateY(10px)' }, { opacity: 1, transform: 'none' }], { duration: 340, delay: 120 + k * 50, easing: EASE, fill: 'backwards' });
    });
  }
  const setSide = v => {
    if (v !== side) for (const i of $$('[name="item"]')) if (!i.value.startsWith(v + ':')) i.checked = false;
    side = v; if (v === 'development') cur = 'usd'; else if (v) cur = $('.qt-cur [aria-pressed="true"]').dataset.cur;
    try { localStorage.setItem('solertic-side', v); } catch {}
  };

  // A choice with one answer goes on by itself: on a press or a tap at once, from the keyboard with Enter or Space,
  // so the arrow keys can still move between the answers.
  for (const [name, go] of [['for', () => { setSide(value('for')); show(2); }], ['when', () => show(4)]]) {
    for (const r of $$(`[name="${name}"]`)) {
      const label = r.closest('label');
      label.addEventListener('click', e => { if (e.target === r && e.detail === 0 && !e.isTrusted) return; if (e.target !== r) { e.preventDefault(); r.checked = true; setTimeout(go, calm ? 0 : 130); } });
      r.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); r.checked = true; go(); } });
    }
  }
  form.addEventListener('change', e => {
    if (e.target.name === 'item' || e.target.name === 'help') {
      const on = e.target.checked;
      if (e.target.name === 'help' && on) $$('[name="item"]').forEach(i => { i.checked = false; });
      if (e.target.name === 'item' && on) $('[name="help"]').checked = false;
      words(); foot(); price();
      if (on && e.target.name === 'item') carry(e.target.closest('label'));
      const t = totals(); live.textContent = t.p.length ? `Your estimate: ${t.from ? 'from ' : ''}${money(t.once || t.monthly)}${t.once ? '' : ' a month'}` : '';
    }
  });
  for (const b of $$('.qt-cur button')) b.addEventListener('click', () => {
    cur = b.dataset.cur; $$('.qt-cur button').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    price(true); if (step === 4) { $('.qt-lines').querySelectorAll('b').forEach((el, k) => { el.textContent = priceOf(picked()[k]); }); }
  });
  next.addEventListener('click', () => step === 4 ? send() : ready() && show(step + 1));
  form.addEventListener('submit', e => { e.preventDefault(); if (step === 4) send(); });
  form.addEventListener('keydown', e => { if (e.key === 'Enter' && step === 4 && e.target.matches('.qt-fields input')) { e.preventDefault(); send(); } });
  back.addEventListener('click', () => history.state?.step > 1 ? history.back() : show(Math.max(1, step - 1)));
  addEventListener('popstate', e => { if (step !== 5) show(e.state?.step || 1, { push: false }); });

  // --- Sending ---------------------------------------------------------------------------------
  const check = $('[data-turnstile]'); let checkId = null;
  const local = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname), preview = /\.workers\.dev$/.test(location.hostname);
  if (check && !preview) {
    window.onSolerticTurnstile = () => { checkId = window.turnstile.render(check, { sitekey: local ? '1x00000000000000000000BB' : check.dataset.turnstile, action: 'quote', 'error-callback': () => true }); };
    const s = document.createElement('script'); s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=onSolerticTurnstile'; s.async = true; document.head.append(s);
  }
  const estimate = () => { const t = totals(); return t.p.length ? [t.once ? `${t.from ? 'From ' : ''}${money(t.once)}` : '', t.monthly ? `from ${money(t.monthly)} a month` : '', t.fees ? 'plus platform fees' : ''].filter(Boolean).join(', ') + ', before tax' : 'No price yet: they asked for help choosing'; };
  async function send() {
    if (form.classList.contains('is-sending')) return;
    const bad = $$('.qt-fields [required]').filter(i => { const no = !i.value.trim() || !i.checkValidity(); i.setAttribute('aria-invalid', String(no)); return no; });
    if (bad.length) { error.textContent = bad[0].name === 'email' ? 'Please add an email we can reply to.' : 'Please add your name.'; bad[0].focus(); return; }
    const f = new FormData(form), get = k => String(f.get(k) || '').trim(), p = picked();
    const brief = ['Instant quote', '', ...(p.length ? p.map(i => `- ${i.name}: ${priceOf(i)}`) : ['- Help me choose']), '', `Estimate shown: ${estimate()}`, ...(get('note') ? ['', get('note')] : [])].join('\n');
    const data = { name: get('name'), email: get('email'), org: get('org'), for: side, when: value('when'), brief, website: get('website'), opened,
      kind: 'Instant quote', items: p.map(i => i.name).join('; '), estimate: estimate(), amount: totals().once, monthly: totals().monthly, currency: cur.toUpperCase(), 'cf-turnstile-response': get('cf-turnstile-response') };
    try { const s = JSON.parse(sessionStorage.getItem('solertic-source') || '{}'); data.source = [s.landing, s.referrer && `from ${s.referrer}`].filter(Boolean).join(' '); data.campaign = s.campaign || ''; } catch {}
    form.classList.add('is-sending'); next.disabled = true; next.textContent = 'Sending…'; error.textContent = '';
    try {
      const res = await fetch('/api/quote', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(data) }), out = await res.json().catch(() => ({}));
      if (res.ok && out.ok) {
        $('.qt-done__text').textContent = out.preview ? 'This is the preview, so nothing was sent. On the live site, your quote would now be with us.' : p.length ? 'Your quote is with us. We reply by email with a fixed price in less than 24 hours.' : 'Your request is with us. We reply by email in less than 24 hours.';
        show(5);
      } else if (res.status === 422 || res.status === 429) { error.textContent = out.error || 'Please check the form and try again.'; }
      else throw new Error(out.error || res.status);
    } catch {
      location.href = `mailto:${form.dataset.mailto}?subject=${encodeURIComponent(`Quote request from ${data.name}`)}&body=${encodeURIComponent(`Name: ${data.name}\nEmail: ${data.email}\nOrganization: ${data.org || '-'}\nWhen: ${data.when || '-'}\n\n${brief}`)}`;
      error.textContent = 'We could not send it from here, so your email app should open with it written out. Press send there.';
    } finally {
      form.classList.remove('is-sending'); if (step !== 5) foot();
      try { if (checkId !== null) window.turnstile.reset(checkId); } catch {}
    }
  }

  // --- Where to start -----------------------------------------------------------------------------
  const q = new URLSearchParams(location.search), asked = q.get('for');
  const slug = t => t.replace(/^Package:\s*/, '').toLowerCase().replace(/\+/g, 'plus').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  history.replaceState({ step: 1 }, '');
  if (asked === 'business' || asked === 'development') {
    $(`[name="for"][value="${asked}"]`).checked = true; setSide(asked);
    const id = `${asked}:${slug(q.get('service') || '')}`, input = form.querySelector(`[name="item"][value="${CSS.escape(alias[id] || id)}"]`);
    if (input) input.checked = true;
    show(2, { focus: false });
    input?.closest('label').scrollIntoView({ block: 'center', behavior: 'instant' });
  } else foot();
})();
