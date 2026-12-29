// Direction 2, Live Quote: two choices pick a real package; the sheet, the work shown and the links follow it.
(() => {
  const D = JSON.parse(document.getElementById('data').textContent), html = document.documentElement;
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const who = $('#who'), need = $('#need'), mo = html.classList.contains('mo');
  let cur = 'cad', now = null, shown = 0;
  const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
  const code = p => cur === 'cad' && p.cad ? 'CAD' : 'USD', amount = p => code(p) === 'CAD' ? p.cad : p.usd;

  // The price counts to its new value.
  let raf = 0;
  function price(p) {
    cancelAnimationFrame(raf);
    const to = amount(p), from = shown, t0 = performance.now(), el = $('#price');
    const put = v => { el.textContent = `${code(p)} ${Math.round(v).toLocaleString('en-CA')}`; };
    shown = to;
    if (!mo || !from) return put(to);
    const step = t => { const k = Math.min(1, (t - t0) / 600), e = 1 - Math.pow(1 - k, 4); put(from + (to - from) * e); if (k < 1) raf = requestAnimationFrame(step); };
    raf = requestAnimationFrame(step);
  }
  function write(p) {
    now = p;
    let n = 0; const d = () => `class="in" style="--n:${n++}"`;
    $('#sheet').innerHTML = `<h2 class="sheet__name"><span ${d()}>${esc(p.name)}</span></h2><p class="sheet__lead"><span ${d()}>${esc(p.lead)}</span></p>`
      + `<ul role="list">${p.in.map(x => `<li ${d()}>${esc(x)}</li>`).join('')}</ul><p class="sheet__not"><span ${d()}>Not included: ${esc(p.out.map((x, i) => i && !/^(PDF|USD|New)/.test(x) ? x[0].toLowerCase() + x.slice(1) : x).join(', '))}.</span></p>`;
    $('#time').textContent = p.time + (p.plus ? ', ' + p.plus : '');
    $('#cal').innerHTML = Array.from({ length: p.days }, (_, i) => `<i style="--n:${i}"></i>`).join('');
    const link = `../contact?for=${p.side}&service=${encodeURIComponent('Package: ' + p.name)}#brief`;
    $('#go').href = $('.mini a').href = link;
    price(p);
    for (const b of $$('[data-cur]')) { b.setAttribute('aria-pressed', String(b.dataset.cur.toUpperCase() === code(p))); if (b.dataset.cur === 'cad') b.disabled = !p.cad; }
    $('.mini b').textContent = `${code(p)} ${amount(p).toLocaleString('en-CA')}`; $('.mini span').textContent = p.name;
    $$('#two button').forEach(b => b.setAttribute('aria-pressed', String(D.packs[b.dataset.p] === p)));
  }
  function choose(p) {
    const list = D.packs.filter(x => x.side === who.value && x.need === need.value);
    $('#two').innerHTML = list.map(x => `<button type="button" data-p="${D.packs.indexOf(x)}"><b>${esc(x.name)}</b><span>${esc(x.lead)}</span></button>`).join('');
    $('#proof').innerHTML = D.proof[who.value][need.value].map((f, i) => { const [s, k] = f.split('/'), u = `../img/reel/${s}`;
      return `<a href="../work/${s}" style="--n:${i}"><img src="${u}/${k}.webp" srcset="${u}/m/${k}.webp 480w, ${u}/${k}.webp 960w, ${u}/l/${k}.webp 1600w" sizes="${i ? '30vw' : '(max-width: 1000px) 100vw, 60vw'}" alt="" decoding="async"><span>${esc(D.names[s])}</span></a>`; }).join('');
    write(p || list[0]);
  }
  const say = sel => { const b = $(`[data-for="${sel.id}"]`), pick = b.parentNode; b.textContent = sel.selectedOptions[0].textContent; pick.classList.remove('is-new'); void pick.offsetWidth; pick.classList.add('is-new'); };
  for (const s of [who, need]) s.addEventListener('change', () => { say(s); if (s === who) cur = who.value === 'business' ? 'cad' : 'usd'; choose(); });
  $('#two').addEventListener('click', e => { const b = e.target.closest('button'); if (b) write(D.packs[b.dataset.p]); });
  $$('[data-cur]').forEach(b => b.addEventListener('click', () => { cur = b.dataset.cur; write(now); }));
  $$('.idx button').forEach(b => b.addEventListener('click', () => {
    const p = D.packs[b.dataset.p];
    who.value = p.side; need.value = p.need; cur = p.cad ? 'cad' : 'usd'; say(who); say(need); choose(p);
    const to = matchMedia('(max-width: 1000px)').matches ? $('.sheet').getBoundingClientRect().top + scrollY - 88 : 0;
    scrollTo({ top: to, behavior: mo ? 'smooth' : 'auto' });
  }));
  const onScroll = () => {
    html.classList.toggle('is-down', scrollY > innerHeight * 0.3);
    const r = $('.sheet').getBoundingClientRect(), e = $('.end').getBoundingClientRect();
    $('.mini').classList.toggle('is-on', r.bottom < 0 && e.top > innerHeight);
  };
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
  who.value = 'business'; need.value = 'web'; choose();
})();
