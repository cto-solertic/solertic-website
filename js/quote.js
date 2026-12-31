// The instant quote (quote.html, built by source/build_quote.py). One small question at a time, on one sheet:
//   for  who it is for | <side>:what  what they need help with (one or more) | <side>:<area>  what that area needs, once for each area
//   when | price  the price, once, with what is in it, and where to send the quote | done
// A link can start it further on: quote?for=business&service=Launch%20Kit has the Launch Kit picked and asks when.
// The brief goes to /api/quote (worker/index.js), which files it in SharePoint and emails the team. If that cannot
// work, it opens as an email draft instead, so nothing is lost.
(() => {
  const html = document.documentElement, root = document.querySelector('.qt'), form = root?.querySelector('form');
  if (!form) return;
  const $ = s => root.querySelector(s), $$ = s => [...root.querySelectorAll(s)];
  const { items, alias } = JSON.parse($('#qt-data').textContent);
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const EASE = 'cubic-bezier(0.23, 1, 0.32, 1)', opened = Date.now();
  const h1 = $('h1'), say = $('.qt-say'), num = $('.qt-num'), from = $('.qt-from'), month = $('.qt-month'), next = $('.qt-next'), back = $('.qt-back'), sendBtn = $('.qt-send'),
    error = $('.qt-error'), live = $('.qt-live'), foot = $('.qt-foot'), swap = $('.qt-cur');
  const AREAS = ['brand', 'web', 'data', 'ai', 'care'];
  let step = 'for', cur = 'cad', home = 'cad', count = 0, side = '', quick = false, unsure = false, going = 0;
  const light = new Set(), extra = new Set();   // lighter versions chosen, and the monthly plan added on the last step

  const value = n => form.querySelector(`[name="${n}"]:checked`)?.value || '';
  const areas = () => side && !unsure ? AREAS.filter(a => form.querySelector(`[name="area-${side}"][value="${a}"]`).checked) : [];
  const flow = () => ['for', `${side || 'business'}:what`, ...areas().map(a => `${side}:${a}`), 'when', 'price', 'done'];
  const make = id => { const i = items[id]; return { id, ...i, ...(light.has(id) && i.light ? { ...i.light, month: false } : {}) }; };
  const offer = ids => ids.map(i => items[i].care && `${side}:${items[i].care}`).find(c => c && !ids.includes(c));   // one monthly plan that goes with what was picked
  const picked = () => { const ids = areas().map(a => value(`item-${side}-${a}`)).filter(Boolean), more = offer(ids); if (more && extra.has(more)) ids.push(more); return ids.map(make); };
  const money = n => `${cur.toUpperCase()} ${Math.round(n).toLocaleString('en-CA')}`;
  const low = t => t.replace(/^From/, 'from');
  const priceOf = i => `${i.from ? 'From ' : ''}${money(i[cur])}${i.month ? ' a month' : i.unit ? ` ${i.unit}` : ''}`;
  const totals = () => { const p = picked(), once = p.filter(i => !i.month), monthly = p.filter(i => i.month), add = l => l.reduce((t, i) => t + i[cur], 0); return { p, once: add(once), monthly: add(monthly), from: once.some(i => i.from), fees: p.some(i => i.fees) }; };

  // --- The price ------------------------------------------------------------------------------------
  let shown = 0;
  function price(now) {
    const t = totals(), main = t.once || t.monthly, only = !t.once && t.monthly;
    from.textContent = t.from || only ? 'From' : '';
    month.textContent = [only ? 'a month' : t.monthly ? `and from ${money(t.monthly)} a month` : '', t.fees ? 'plus platform fees' : ''].filter(Boolean).join(', ').replace(/^./, c => c.toUpperCase());
    swap.hidden = side !== 'business'; swap.textContent = `Show in ${cur === 'cad' ? 'US' : 'Canadian'} dollars`;
    live.textContent = t.p.length ? `Your price: ${t.from || only ? 'from ' : ''}${money(main)}${only ? ' a month' : ''}` : '';
    cancelAnimationFrame(count);
    if (calm || now) { shown = main; num.textContent = money(main); return; }
    const a = shown, t0 = performance.now(), ms = 700;
    const tick = at => { const k = Math.max(0, Math.min(1, (at - t0) / ms)); shown = a + (main - a) * (1 - (1 - k) ** 4); num.textContent = money(shown); if (k < 1) count = requestAnimationFrame(tick); };
    num.textContent = money(a); count = requestAnimationFrame(tick);
  }
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };
  const icon = id => form.querySelector(`[name^="item-"][value="${id}"] + .qt-ico`).cloneNode(true);   // the one beside the answer that was picked
  function lines() {
    const ul = $('.qt-lines'), p = picked(), ids = p.filter(i => !extra.has(i.id)).map(i => i.id); ul.textContent = '';
    for (const i of p) {
      if (extra.has(i.id)) continue;
      const li = el('li'), full = items[i.id];
      li.append(icon(i.id), el('p', 'qt-lines__name', i.name)); if (p.length > 1) li.append(el('p', 'qt-lines__cost', priceOf(i)));
      li.append(el('p', 'qt-lines__has', `${i.has}${i.time ? ` Ready in ${i.time}.` : ''}`));
      if (full.light) {
        const on = light.has(i.id), b = el('button', 'qt-link', on ? `Back to the full version, ${low(priceOf(full))}` : `Lighter version, ${low(priceOf(full.light))}`); b.type = 'button'; b.dataset.id = i.id;
        b.addEventListener('click', e => { on ? light.delete(i.id) : light.add(i.id); lines(); price(e.detail === 0); $(`.qt-lines [data-id="${i.id}"]`).focus({ preventScroll: true }); });
        li.append(b);
      }
      ul.append(li);
    }
    const id = offer(ids);
    if (!id) return;
    const i = items[id], row = el('label', 'qt-row'), box = el('input'), words = el('span'), mark = el('i'), li = el('li'), after = ids.some(x => `${side}:${items[x].care}` === id && items[x].after && !light.has(x));
    box.type = 'checkbox'; box.checked = extra.has(id); mark.innerHTML = $('.qt-tick').outerHTML;
    words.append(el('b', '', `Add ${i.name}`), el('small', '', `${priceOf(i)}${after ? ', after the 3 months included' : ''}`)); row.append(box, icon(id), words, mark);
    box.addEventListener('change', () => { box.checked ? extra.add(id) : extra.delete(id); price(quick); });
    li.className = 'qt-lines__add'; li.append(row); ul.append(li);
  }

  // --- The steps -----------------------------------------------------------------------------------------
  const label = () => { sendBtn.disabled = false; sendBtn.textContent = picked().length ? 'Send me the quote' : 'Send'; };
  const feet = () => { foot.hidden = step === 'for' || step === 'done'; next.hidden = !step.endsWith(':what'); next.disabled = !areas().length; };
  function show(to, { push = true, focus = true } = {}) {
    clearTimeout(going);
    const f = flow(), old = step, way = f.indexOf(to) < f.indexOf(old) ? -1 : 1, tall = form.offsetHeight, wide = form.offsetWidth, none = !picked().length;
    step = to;
    const pane = $(`.qt-step[data-step="${to}"]`);
    for (const s of $$('.qt-step')) s.hidden = s !== pane;
    // The bar starts a little way in and moves a good step each time.
    const p = to === 'done' ? 1 : (f.indexOf(to) + 0.5) / (f.length - 1.5), bar = $('.qt-bar'); bar.style.setProperty('--p', Math.min(1, p).toFixed(3)); bar.setAttribute('aria-valuenow', Math.round(Math.min(1, p) * 100));
    form.classList.toggle('is-wide', to === 'price' && !none); form.classList.toggle('is-help', to === 'price' && none);
    h1.textContent = pane.dataset.title; say.textContent = pane.dataset.say;
    if (to === 'when' && !none) say.textContent = 'Last question, then your price.';
    if (to === 'price') {
      if (none) { h1.textContent = 'Let Us Suggest Something'; more(); } else { lines(); shown = 0; price(quick); }
      $('.qt-ask h2').hidden = $('.qt-note span').hidden = none; $('.qt-ask__say').textContent = none ? 'Tell us where to reach you. We reply with a suggestion and a price in less than 24 hours.' : 'We reply with a fixed quote in less than 24 hours.'; label();
    }
    if (to === 'done') { const n = $('#q-name').value.trim().split(/\s+/)[0]; if (n && n.length < 15) h1.textContent = `Thank You, ${n}`; }
    error.textContent = ''; feet();
    if (!calm && !quick && old !== to) {
      const rows = [...pane.querySelectorAll('.qt-rows > .qt-row')];
      // The answers follow the question in, one just after the other.
      for (const [e, d] of [[$('.qt-head'), 0], ...(rows.length ? rows.map((r, i) => [r, 40 + i * 30]) : [[pane, 50]])]) e.animate([{ opacity: 0, transform: `translateX(${way * 20}px)` }, { opacity: 1, transform: 'none' }], { duration: 280, delay: d, easing: EASE, fill: 'backwards' });
      if (form.offsetWidth === wide && innerWidth > 760) form.animate([{ height: `${tall}px` }, { height: `${form.offsetHeight}px` }], { duration: 280, easing: EASE });
    }
    if (push) history.pushState({ step: to, back: true }, '');
    if (focus) h1.focus({ preventScroll: true });
    scrollTo({ top: 0, behavior: 'instant' });
  }
  const go = () => { const f = flow(); show(f[f.indexOf(step) + 1]); };
  const setSide = v => {
    if (v !== side) { extra.clear(); light.clear(); unsure = false; }
    side = v; cur = v === 'development' ? 'usd' : home;
    try { localStorage.setItem('solertic-side', v); } catch {}
  };
  function answer(r) {
    r.checked = true;
    if (r.name === 'for') setSide(r.value); else if (r.name !== 'when') light.delete(r.value);
    clearTimeout(going);
    if (calm || quick) go(); else going = setTimeout(go, 200);   // long enough to see what was picked
  }
  function more() { $('#q-more').hidden = false; $('.qt-more').hidden = true; }

  addEventListener('keydown', () => { quick = true; }, true); addEventListener('pointerdown', () => { quick = false; }, true);
  for (const r of $$('.qt-row [type="radio"]')) {
    // On a press or a tap it goes on by itself; from the keyboard with Enter or Space, so the arrow keys can still move between the answers.
    r.closest('label').addEventListener('click', e => { if (e.target !== r) { e.preventDefault(); answer(r); } });
    r.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); answer(r); } });
  }
  form.addEventListener('change', e => { if (e.target.name.startsWith('area-')) { unsure = false; feet(); } });
  for (const b of $$('.qt-unsure')) b.addEventListener('click', () => { unsure = true; for (const i of $$(`[name="area-${side}"]`)) i.checked = false; go(); });
  swap.addEventListener('click', () => { cur = home = cur === 'cad' ? 'usd' : 'cad'; lines(); price(true); });
  $('.qt-more').addEventListener('click', () => { more(); $('#q-note').focus(); });
  next.addEventListener('click', () => areas().length && go());
  sendBtn.addEventListener('click', () => send());
  form.addEventListener('submit', e => { e.preventDefault(); if (step === 'price') send(); });
  form.addEventListener('keydown', e => {
    if (e.key !== 'Enter') return;
    if (step === 'price' && e.target.matches('.pg-field input')) { e.preventDefault(); send(); }
    else if (e.target.name?.startsWith('area-')) { e.preventDefault(); if (areas().length) go(); }
  });
  back.addEventListener('click', () => { const f = flow(); history.state?.back ? history.back() : show(f[Math.max(0, f.indexOf(step) - 1)], { push: false }); });
  addEventListener('popstate', e => { if (step === 'done') { location.replace('quote'); return; } const to = e.state?.step; show(flow().includes(to) ? to : 'for', { push: false }); });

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
    const bad = $$('.qt-ask [required]').filter(i => { const no = !i.value.trim() || !i.checkValidity(); i.setAttribute('aria-invalid', String(no)); return no; });
    if (bad.length) { error.textContent = bad[0].name === 'email' ? 'Please add an email we can reply to.' : 'Please add your name.'; bad[0].focus(); return; }
    const f = new FormData(form), get = k => String(f.get(k) || '').trim(), p = picked();
    const brief = ['Instant quote', '', ...(p.length ? p.map(i => `- ${i.name}: ${priceOf(i)}`) : ['- Help me choose']), '', `Estimate shown: ${estimate()}`, ...(get('note') ? ['', get('note')] : [])].join('\n');
    const data = { name: get('name'), email: get('email'), org: '', for: side, when: value('when'), brief, website: get('website'), opened,
      kind: 'Instant quote', items: p.map(i => i.name).join('; '), estimate: estimate(), amount: totals().once, monthly: totals().monthly, currency: cur.toUpperCase(), 'cf-turnstile-response': get('cf-turnstile-response') };
    try { const s = JSON.parse(sessionStorage.getItem('solertic-source') || '{}'); data.source = [s.landing, s.referrer && `from ${s.referrer}`].filter(Boolean).join(' '); data.campaign = s.campaign || ''; } catch {}
    form.classList.add('is-sending'); sendBtn.disabled = true; sendBtn.textContent = 'Sending…'; error.textContent = '';
    try {
      const res = await fetch('/api/quote', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(data) }), out = await res.json().catch(() => ({}));
      if (res.ok && out.ok) {
        $('.qt-after span').textContent = out.preview ? 'This is the preview, so nothing was sent' : 'Your request is with us';
        show('done');
      } else if (res.status === 422 || res.status === 429) { error.textContent = out.error || 'Please check the form and try again.'; }
      else throw new Error(out.error || res.status);
    } catch {
      location.href = `mailto:${form.dataset.mailto}?subject=${encodeURIComponent(`Quote request from ${data.name}`)}&body=${encodeURIComponent(`Name: ${data.name}\nEmail: ${data.email}\nWhen: ${data.when || '-'}\n\n${brief}`)}`;
      error.textContent = 'We could not send it from here, so your email app should open with it written out. Press send there.';
    } finally {
      form.classList.remove('is-sending'); label();
      try { if (checkId !== null) window.turnstile.reset(checkId); } catch {}
    }
  }

  // --- Where to start -----------------------------------------------------------------------------
  const q = new URLSearchParams(location.search), asked = q.get('for');
  const slug = t => t.replace(/^Package:\s*/, '').toLowerCase().replace(/\+/g, 'plus').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  history.replaceState({ step: 'for' }, '');
  form.reset(); feet();
  if (asked === 'business' || asked === 'development') {
    $(`[name="for"][value="${asked}"]`).checked = true; setSide(asked);
    const name = `${asked}:${slug(q.get('service') || '')}`, [id, lighter] = alias[name] || [name, 0];
    if (items[id]) {
      form.querySelector(`[name="area-${asked}"][value="${items[id].area}"]`).checked = true; form.querySelector(`[value="${CSS.escape(id)}"]`).checked = true;
      if (lighter) light.add(id);
    }
    quick = true; const to = items[id] ? 'when' : `${asked}:what`;
    show(to, { focus: false, push: false }); history.replaceState({ step: to }, ''); quick = false;
  }
})();
