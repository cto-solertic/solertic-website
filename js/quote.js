// The instant quote (quote.html, built by source/build_quote.py). One question per screen, and most answers are one tap:
//   for  who it is for | <side>:what  what they are working on (one or more) | <side>:<area>  what that area needs, once for each area
//   when | price  the price, what is in it, and where to send it | done
// What is picked flies over to the board: the visitor's project, in drawings, with the price adding up under it.
// A link can start it further on: quote?for=business&service=Launch%20Kit has the Launch Kit picked and asks when.
// The brief goes to /api/quote (worker/index.js), which files it in SharePoint and emails the team. If that cannot
// work, it opens as an email draft instead, so nothing is lost.
(() => {
  const html = document.documentElement, root = document.querySelector('.qt'), form = root?.querySelector('form');
  if (!form) return;
  const $ = s => root.querySelector(s), $$ = s => [...root.querySelectorAll(s)];
  const { items, alias, asks, arts } = JSON.parse($('#qt-data').textContent);
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, small = matchMedia('(max-width: 900px)');
  const EASE = 'cubic-bezier(0.23, 1, 0.32, 1)', MOVE = 'cubic-bezier(0.65, 0, 0.2, 1)', opened = Date.now();
  const h1 = $('h1'), say = $('.qt-say'), sum = $('.qt-sum'), num = $('.qt-num'), from = $('.qt-from'), month = $('.qt-month'), next = $('.qt-next'), back = $('.qt-back'),
    error = $('.qt-error'), live = $('.qt-live'), board = $('.qt-board'), minis = $('.qt-minis'), strip = $('.qt-strip__num'), foot = $('.qt-foot');
  const AREAS = ['brand', 'web', 'data', 'ai', 'care'];
  let step = 'for', cur = 'cad', shown = 0, count = 0, side = '', quick = false, moving = 0;
  const light = new Set(), extra = new Set();   // lighter versions chosen, monthly plans added on the last step

  const value = n => form.querySelector(`[name="${n}"]:checked`)?.value || '';
  const areas = () => side ? AREAS.filter(a => form.querySelector(`[name="area-${side}"][value="${a}"]`).checked) : [];
  const help = () => !!side && form.querySelector(`[name="area-${side}"][value="help"]`).checked;
  const flow = () => ['for', `${side || 'business'}:what`, ...areas().map(a => `${side}:${a}`), 'when', 'price', 'done'];
  const make = id => { const i = items[id]; return { id, ...i, ...(light.has(id) && i.light ? { ...i.light, month: false } : {}) }; };
  const picked = () => { const ids = areas().map(a => value(`item-${side}-${a}`)).filter(Boolean); for (const x of extra) if (!ids.includes(x) && offers(ids).includes(x)) ids.push(x); return ids.map(make); };
  const offers = ids => [...new Set(ids.map(i => items[i].care).filter(Boolean).map(c => `${side}:${c}`))].filter(c => !ids.includes(c));
  const money = n => `${cur.toUpperCase()} ${Math.round(n).toLocaleString('en-CA')}`;
  const priceOf = i => `${i.from ? 'From ' : ''}${money(i[cur])}${i.month ? ' a month' : i.unit ? ` ${i.unit}` : ''}`;
  const low = t => t.replace(/^From/, 'from');
  const totals = () => { const p = picked(), once = p.filter(i => !i.month), monthly = p.filter(i => i.month), add = l => l.reduce((t, i) => t + i[cur], 0); return { p, once: add(once), monthly: add(monthly), from: once.some(i => i.from), fees: p.some(i => i.fees) }; };

  // --- The price: counts up to its new value -----------------------------------------------
  function price(now) {
    const t = totals(), main = t.once || t.monthly, only = !t.once && t.monthly;
    const put = n => { num.textContent = money(n); strip.textContent = t.p.length ? `${t.from || only ? 'From ' : ''}${money(n)}${only ? ' a month' : ''}` : ''; };
    sum.hidden = !t.p.length || step === 'for';
    $('.qt-cur').hidden = side !== 'business';
    from.textContent = t.from || only ? 'From' : '';
    month.textContent = [only ? 'a month' : t.monthly ? `and from ${money(t.monthly)} a month` : '', t.fees ? 'plus platform fees' : ''].filter(Boolean).join(', ');
    cancelAnimationFrame(count);
    if (calm || now) { shown = main; put(main); return; }
    const a = shown, t0 = performance.now(), ms = step === 'price' ? 900 : 500;
    const tick = at => { const k = Math.max(0, Math.min(1, (at - t0) / ms)); shown = a + (main - a) * (1 - (1 - k) ** 4); put(shown); if (k < 1) count = requestAnimationFrame(tick); };
    put(a); count = requestAnimationFrame(tick);
  }

  // --- The board: the project in drawings ------------------------------------------------------
  const pieces = () => side ? [['who', side], ...areas().map(a => { const id = value(`item-${side}-${a}`); return [a, id ? items[id].art : a === 'brand' && side === 'development' ? 'report' : a]; }), ...(help() ? [['help', 'help']] : [])] : [];
  function lay(box, now) {
    const want = pieces(), old = new Map([...box.children].map(c => [c.dataset.k, c])), was = new Map([...old].map(([k, c]) => [k, c.getBoundingClientRect()]));
    old.forEach((c, k) => { if (!want.some(w => w[0] === k)) c.remove(); });
    box.dataset.n = want.length;
    want.forEach(([k, art], at) => {
      let c = old.get(k);
      if (!c) { c = document.createElement('span'); c.dataset.k = k; }
      if (c.dataset.a !== art) { c.dataset.a = art; c.innerHTML = arts[art]; }
      if (box.children[at] !== c) box.insertBefore(c, box.children[at] || null);
    });
    if (calm || now) return;
    for (const c of box.children) {   // the ones already there make room
      const a = was.get(c.dataset.k), b = c.getBoundingClientRect();
      if (a?.width && b.width && (a.left !== b.left || a.top !== b.top || a.width !== b.width)) c.animate([{ transform: `translate(${a.left - b.left}px, ${a.top - b.top}px) scale(${a.width / b.width})` }, { transform: 'none' }], { duration: 480, easing: EASE });
    }
  }
  function idle() {   // before the first answer the board shows, one after the other, what we make
    const list = ['web', 'brand', 'data', 'ai']; let at = 0;
    const one = () => { if (side || step !== 'for') return; board.dataset.n = 1; board.innerHTML = `<span data-k="idle" class="is-drawn">${arts[list[at++ % list.length]]}</span>`; if (!calm) setTimeout(() => { const s = board.querySelector('[data-k="idle"]'); if (s && !side) s.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 220, fill: 'forwards' }).onfinish = one; else setTimeout(one, 400); }, 2600); };
    one();
  }
  const drawn = svg => { const b = svg.getBoundingClientRect(), k = Math.min(b.width / 104, b.height / 84), w = 104 * k, h = 84 * k; return { width: w, height: h, left: b.left, top: b.bottom - h }; };
  // What was pressed: its drawing travels to its place on the board (on phones, to the strip at the bottom).
  function build(tile, key) {
    const src = tile?.querySelector('.qt-art'), a = src && drawn(src);
    lay(board, quick); lay(minis, quick);
    if (calm || quick || !a?.width) return;
    const c = (small.matches ? minis : board).querySelector(`[data-k="${key}"]`), to = c?.querySelector('svg'), b = to && drawn(to);
    if (!b?.width) return;
    const fly = src.cloneNode(true); fly.classList.add('qt-fly'); Object.assign(fly.style, { width: `${b.width}px`, height: `${b.height}px` }); document.body.append(fly);
    const k = a.width / b.width, x1 = b.left, y1 = b.top;
    to.style.opacity = 0; moving++;
    fly.animate([{ transform: `translate(${a.left}px, ${a.top}px) scale(${k})`, color: '#fff' }, { color: '#0b1f45', offset: 0.35 }, { transform: `translate(${x1}px, ${y1}px)`, color: '#0b1f45' }], { duration: 560, easing: MOVE }).onfinish = () => {
      fly.remove(); to.style.opacity = ''; moving--;
      c.animate([{ transform: 'scale(1.06)' }, { transform: 'none' }], { duration: 260, easing: EASE });
    };
  }

  // --- The steps -----------------------------------------------------------------------------
  const kind = s => s.includes(':') ? (s.endsWith(':what') ? 'what' : 'area') : s;
  const TEXT = {
    for: () => ['Your Price in About a Minute', 'A few quick taps. No email needed to see it.'],
    what: () => { const n = areas().length; return ['What Are You Working On?', help() ? 'No problem. We will help you choose.' : n > 1 ? 'Nice, a bigger project. Add more, or go on.' : n ? 'Good start. Add more, or go on.' : 'Pick one or more.']; },
    area: () => [asks[step], 'Pick the closest one. You can change it later.'],
    when: () => ['When Do You Need It?', picked().length ? 'Last question, then your price.' : 'Last question.'],
    price: () => picked().length ? ['Here Is Your Price', 'Send it to us, and we reply with a fixed written quote in less than 24 hours.'] : ['Let Us Help You Choose', 'Tell us where to reach you. We reply with a suggestion and a price in less than 24 hours.'],
    done: () => [`Thank You${first() ? `, ${first()}` : ''}`, ''],
  };
  const first = () => { const n = $('#q-name').value.trim().split(/\s+/)[0] || ''; return n.length < 15 ? n : ''; };
  const words = () => { const [a, b] = TEXT[kind(step)](); if (h1.textContent !== a) h1.textContent = a; if (say.textContent !== b) say.textContent = b; };
  const ready = () => kind(step) !== 'what' || areas().length > 0 || help();
  function feet() {
    const k = kind(step);
    foot.hidden = k === 'for' || k === 'done';
    next.hidden = k !== 'what' && k !== 'price';
    next.textContent = k === 'price' ? (picked().length ? 'Send me the fixed quote' : 'Help me choose') : 'Next';
    next.disabled = !ready();
  }
  function show(to, { push = true, focus = true } = {}) {
    const f = flow(), old = step, way = f.indexOf(to) < f.indexOf(old) ? -1 : 1, at = f.indexOf(to), last = f.length - 1;
    step = to;
    for (const s of $$('.qt-step')) { s.hidden = s.dataset.step !== to; s.classList.toggle('is-in', !quick && s.dataset.step === to && !calm); }
    // The bar runs on at once from the first answer, so the visitor is never at zero.
    const done = to === 'done' ? 1 : (at + 0.35) / (last - 0.4), bar = $('.qt-bar'); bar.style.setProperty('--p', Math.min(1, done).toFixed(3)); bar.setAttribute('aria-valuenow', Math.round(Math.min(1, done) * 100));
    html.classList.toggle('is-priced', to === 'price' || to === 'done'); html.classList.toggle('is-done', to === 'done');
    if (to === 'price') { const none = !picked().length; $('.qt-price').classList.toggle('is-help', none); $('.qt-note').firstChild.data = `${none ? '' : 'Starting prices, before tax. '}Please leave out passwords and confidential details. `; if (none) { $('.qt-extra').hidden = false; $('.qt-more').hidden = true; } lines(); if (!quick) shown = 0; }
    error.textContent = '';
    words(); feet(); price(quick || to !== 'price');
    if (!moving) { lay(board, true); lay(minis, true); }
    const pane = $(`.qt-step[data-step="${to}"]`); pane.scrollTop = 0;
    if (!calm && !quick && old !== to) {
      const bits = pane.querySelectorAll('.qt-tile, .qt-lines li, .qt-fields, .qt-note, .qt-done > *');
      bits.forEach((b, k) => b.animate([{ opacity: 0, transform: `translateX(${way * 36}px)` }, { opacity: 1, transform: 'none' }], { duration: 420, delay: k * 45, easing: EASE, fill: 'backwards' }));
      $('.qt-head').animate([{ opacity: 0, transform: 'translateY(10px)' }, { opacity: 1, transform: 'none' }], { duration: 380, easing: EASE });
    }
    if (push) history.pushState({ step: to, back: true }, '');
    if (focus) h1.focus({ preventScroll: true });
    scrollTo({ top: 0, behavior: 'instant' });
    if (to === 'for') idle();
  }
  const go = () => { const f = flow(); show(f[f.indexOf(step) + 1]); };

  // --- The quote, line by line -----------------------------------------------------------------
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };
  function lines(changed) {
    const ul = $('.qt-lines'), p = picked(), ids = p.filter(i => !extra.has(i.id)).map(i => i.id); ul.hidden = !p.length; ul.textContent = '';
    for (const i of p) {
      if (extra.has(i.id)) continue;
      const li = el('li'), name = el('p', 'qt-line__name', i.name), cost = el('p', 'qt-line__cost', priceOf(i));
      li.append(name, cost, el('p', 'qt-line__has', i.has));
      if (i.time) li.append(el('p', 'qt-line__time', `Ready in ${i.time}`));
      const full = items[i.id];
      if (full.light) {
        const on = light.has(i.id), b = el('button', 'qt-swap', on ? `Back to ${full.name}, ${low(priceOf(full))}` : `Lighter: ${full.light.name}, ${low(priceOf(full.light))}`); b.type = 'button'; b.dataset.id = i.id;
        b.addEventListener('click', e => { on ? light.delete(i.id) : light.add(i.id); lines(i.id); price(e.detail === 0); $(`.qt-swap[data-id="${i.id}"]`).focus({ preventScroll: true }); tell(); });
        li.append(b);
      }
      ul.append(li);
      if (changed === i.id && !calm) li.animate([{ opacity: 0.2 }, { opacity: 1 }], { duration: 260, easing: 'ease' });
    }
    for (const id of offers(ids)) {   // a monthly plan that goes with what was picked
      const i = make(id), li = el('li', 'qt-add'), label = el('label'), box = el('input'), after = ids.some(x => `${side}:${items[x].care}` === id && items[x].after && !light.has(x));
      box.type = 'checkbox'; box.checked = extra.has(id);
      label.append(box, el('i'), el('span', '', extra.has(id) ? `${i.name}, added` : `Add ${i.name}`), el('b', '', priceOf(i)), el('small', '', after ? 'Starts after the 3 months already included.' : i.has));
      box.addEventListener('change', () => { box.checked ? extra.add(id) : extra.delete(id); label.querySelector('span').textContent = box.checked ? `${i.name}, added` : `Add ${i.name}`; price(); tell(); });
      li.append(label); ul.append(li);
    }
  }
  const tell = () => { const t = totals(); live.textContent = t.p.length ? `Your price so far: ${t.from ? 'from ' : ''}${money(t.once || t.monthly)}${t.once ? '' : ' a month'}` : ''; };

  const setSide = v => {
    if (v !== side) { extra.clear(); light.clear(); board.textContent = ''; }
    side = v; cur = v === 'development' ? 'usd' : $('.qt-cur [aria-pressed="true"]').dataset.cur;
    try { localStorage.setItem('solertic-side', v); } catch {}
  };
  // An answer: the tile fills with blue from where it was pressed, its drawing flies to the board, and the next question comes.
  function answer(r, tile) {
    r.checked = true;
    if (r.name === 'for') { setSide(r.value); build(tile, 'who'); }
    else if (r.name !== 'when') { light.delete(r.value); build(tile, step.split(':')[1]); price(quick); tell(); }
    const at = step;
    if (calm || quick) go(); else setTimeout(() => step === at && go(), 300);
  }
  const point = (tile, e) => { const b = tile.getBoundingClientRect(); tile.style.setProperty('--x', `${e.clientX ? e.clientX - b.left : b.width / 2}px`); tile.style.setProperty('--y', `${e.clientY ? e.clientY - b.top : b.height / 2}px`); };
  addEventListener('keydown', () => { quick = true; root.classList.add('is-keys'); }, true); addEventListener('pointerdown', () => { quick = false; root.classList.remove('is-keys'); }, true);
  for (const tile of $$('.qt-tile')) {
    const r = tile.querySelector('input');
    tile.addEventListener('pointerdown', e => point(tile, e));
    if (r.type !== 'radio') continue;
    // On a press or a tap it goes on at once; from the keyboard with Enter or Space, so the arrow keys can still move between the answers.
    tile.addEventListener('click', e => { if (e.target !== r) { e.preventDefault(); answer(r, tile); } });
    r.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); answer(r, tile); } });
  }
  form.addEventListener('change', e => {
    const t = e.target; if (!t.name.startsWith('area-')) return;
    if (t.checked) for (const o of $$(`[name="${t.name}"]`)) if (o !== t && (t.value === 'help' || o.value === 'help')) o.checked = false;
    if (t.checked) build(t.closest('.qt-tile'), t.value); else { lay(board, quick); lay(minis, quick); }
    words(); feet(); price(quick);
  });
  for (const b of $$('.qt-cur button')) b.addEventListener('click', () => {
    cur = b.dataset.cur; $$('.qt-cur button').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    price(true); if (step === 'price') lines();
  });
  $('.qt-more').addEventListener('click', e => { $('.qt-extra').hidden = false; e.currentTarget.hidden = true; $('#q-org').focus(); });
  next.addEventListener('click', () => step === 'price' ? send() : ready() && go());
  form.addEventListener('submit', e => { e.preventDefault(); if (step === 'price') send(); });
  form.addEventListener('keydown', e => {
    if (e.key !== 'Enter') return;
    if (step === 'price' && e.target.matches('.qt-fields input')) { e.preventDefault(); send(); }
    else if (e.target.name?.startsWith('area-')) { e.preventDefault(); if (ready()) go(); }
  });
  back.addEventListener('click', () => { const f = flow(), at = f.indexOf(step); history.state?.back ? history.back() : show(f[Math.max(0, at - 1)], { push: false }); });
  addEventListener('popstate', e => { if (step === 'done') { location.replace('quote'); return; } quick = true; const to = e.state?.step; show(flow().includes(to) ? to : 'for', { push: false }); });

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
        $('.qt-done__text').textContent = out.preview ? 'This is the preview, so nothing was sent. On the live site, your request would now be with us.' : 'Your request is with us. Here is what happens next.';
        show('done');
      } else if (res.status === 422 || res.status === 429) { error.textContent = out.error || 'Please check the form and try again.'; }
      else throw new Error(out.error || res.status);
    } catch {
      location.href = `mailto:${form.dataset.mailto}?subject=${encodeURIComponent(`Quote request from ${data.name}`)}&body=${encodeURIComponent(`Name: ${data.name}\nEmail: ${data.email}\nOrganization: ${data.org || '-'}\nWhen: ${data.when || '-'}\n\n${brief}`)}`;
      error.textContent = 'We could not send it from here, so your email app should open with it written out. Press send there.';
    } finally {
      form.classList.remove('is-sending'); if (step !== 'done') feet();
      try { if (checkId !== null) window.turnstile.reset(checkId); } catch {}
    }
  }

  // --- Where to start -----------------------------------------------------------------------------
  const q = new URLSearchParams(location.search), asked = q.get('for');
  const slug = t => t.replace(/^Package:\s*/, '').toLowerCase().replace(/\+/g, 'plus').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  history.replaceState({ step: 'for' }, '');
  form.reset(); feet(); idle();
  if (asked === 'business' || asked === 'development') {
    $(`[name="for"][value="${asked}"]`).checked = true; setSide(asked);
    const name = `${asked}:${slug(q.get('service') || '')}`, [id, lighter] = alias[name] || [name, 0];
    if (items[id]) {
      const a = items[id].area;
      form.querySelector(`[name="area-${asked}"][value="${a}"]`).checked = true; form.querySelector(`[value="${CSS.escape(id)}"]`).checked = true;
      if (lighter) light.add(id);
    }
    const to = items[id] ? 'when' : `${asked}:what`;
    show(to, { focus: false, push: false }); history.replaceState({ step: to }, '');
    price(true);
  }
})();
