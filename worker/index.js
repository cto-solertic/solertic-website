// solertic.com: sends quote requests to hello@solertic.com and files them in SharePoint (sharepoint.js).
//
// Only /api/* reaches this Worker (wrangler.jsonc, run_worker_first); every page and image is served
// straight from static assets, and www.solertic.com is redirected by a zone Redirect Rule.
//
// POST /api/quote takes the form as JSON and emails the brief through Cloudflare Email Service from
// website@mail.solertic.com, with the visitor's address as Reply-To. Before sending, in order:
//   same-site check, size limit, hidden field and timing (crude bots), field checks,
//   QUOTE_IP rate limit (3 a minute per visitor), Turnstile (when TURNSTILE_SECRET is set),
//   DAILY_CAP (briefs a day, counted in QUOTE_CAP). Over the cap the page offers an email draft instead.
// The email and the SharePoint list are written side by side; one of them working is enough for the visitor.

import { file } from './sharepoint.js';

const TO = 'hello@solertic.com';
const FROM = { email: 'website@mail.solertic.com', name: 'Solertic website' };
const FOR = { business: 'Businesses and Government', development: 'International Development' };
const LIMITS = { name: 120, email: 200, org: 200, country: 120, for: 40, brief: 5000, when: 200, budget: 200, source: 300, campaign: 300,
  kind: 40, items: 1000, estimate: 200, currency: 3 };
const EMAIL_RE = /^[^\s@<>"]+@[^\s@<>"]+\.[^\s@<>"]+$/;
const MAX_BODY = 32 * 1024;

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });

// Asks Cloudflare whether the Turnstile token came from a person on this site.
async function human(token, ip, secret) {
  if (!token) return false;
  const body = new FormData();
  body.append('secret', secret); body.append('response', token);
  if (ip) body.append('remoteip', ip);
  try {
    const r = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', { method: 'POST', body });
    const out = await r.json();
    return out.success === true && (!out.hostname || /(^|\.)solertic\.com$/.test(out.hostname));
  } catch (e) {
    console.error('turnstile check failed', e && e.message);
    return false;
  }
}

async function quote(request, env) {
  if (request.method !== 'POST') return json({ ok: false, error: 'Use POST.' }, 405);
  // Only this site's own pages may post here.
  const origin = request.headers.get('origin');
  if (origin && new URL(origin).hostname !== new URL(request.url).hostname) return json({ ok: false, error: 'Wrong origin.' }, 403);
  if (Number(request.headers.get('content-length') || 0) > MAX_BODY) return json({ ok: false, error: 'The brief is too long.' }, 413);

  let data;
  try { data = JSON.parse((await request.text()).slice(0, MAX_BODY)); } catch { return json({ ok: false, error: 'The form could not be read.' }, 400); }
  if (!data || typeof data !== 'object') return json({ ok: false, error: 'The form could not be read.' }, 400);

  // A field people never see: anything in it is a bot. Answer as if it worked.
  if (String(data.website || '').trim()) return json({ ok: true });
  // A form sent within two seconds of the page opening is not a person typing.
  const opened = Number(data.opened || 0);
  if (opened && Date.now() - opened < 2000) return json({ ok: true });

  const f = {};
  for (const [k, max] of Object.entries(LIMITS)) f[k] = String(data[k] ?? '').replace(/\r/g, '').trim().slice(0, max);
  if (!f.name || !f.brief || !EMAIL_RE.test(f.email)) return json({ ok: false, error: 'Please add your name, a valid email and what you need.' }, 422);

  // Branch previews have no email and no list: say so, instead of pretending it was sent.
  if (!env.EMAIL) return json({ ok: true, preview: true });

  // Per visitor: a few briefs a minute at most.
  const ip = request.headers.get('cf-connecting-ip') || '';
  if (env.QUOTE_IP) {
    const { success } = await env.QUOTE_IP.limit({ key: `quote:${ip || 'unknown'}` });
    if (!success) return json({ ok: false, error: 'That is a lot of briefs in a minute. Please wait a moment and try again.' }, 429);
  }

  // A person, not a script (once the secret is set).
  if (env.TURNSTILE_SECRET && !(await human(String(data['cf-turnstile-response'] || ''), ip, env.TURNSTILE_SECRET))) {
    return json({ ok: false, error: 'We could not confirm the form was sent by a person.', fallback: true }, 403);
  }

  // Whole site: at most DAILY_CAP briefs a day reach the inbox. Approximate across locations.
  const day = `sent:${new Date().toISOString().slice(0, 10)}`;
  const cap = Number(env.DAILY_CAP || 50);
  const sent = env.QUOTE_CAP ? Number((await env.QUOTE_CAP.get(day)) || 0) : 0;
  if (sent >= cap) return json({ ok: false, error: 'The form is resting for today.', fallback: true }, 503);

  const oneLine = v => v.replace(/\s+/g, ' ');
  const subject = `Quote request from ${oneLine(f.name)}${f.org ? ` (${oneLine(f.org)})` : ''}`;
  const text = [
    `Name: ${f.name}`,
    `Email: ${f.email}`,
    `Organization: ${f.org || '-'}`,
    `Country or region: ${f.country || '-'}`,
    `For: ${FOR[f.for] || 'Not sure yet'}`,
    `Deadline: ${f.when || '-'}`,
    `Budget range: ${f.budget || '-'}`,
    ...(f.estimate ? [`Estimate they saw: ${f.estimate}`] : []),
    `Came from: ${f.source || '-'}`,
    `Campaign: ${f.campaign || '-'}`,
    '',
    f.brief,
    '',
    '-- Sent from the quote form on solertic.com. Reply to answer them directly.',
  ].join('\n');

  const amount = v => { const n = Math.round(Number(v)); return n > 0 && n < 1e7 ? n : 0; };
  const [mail, list] = await Promise.allSettled([
    env.EMAIL.send({ from: FROM, to: TO, replyTo: f.email, subject, text }),
    file(env, { ...f, side: FOR[f.for] || 'Not sure yet', kind: f.kind || 'Written brief', amount: amount(data.amount), monthly: amount(data.monthly) }),
  ]);
  if (list.status === 'rejected') console.error('sharepoint failed', list.reason && list.reason.message);
  if (mail.status === 'rejected') {
    console.error('quote email failed', mail.reason && mail.reason.code, mail.reason && mail.reason.message);
    if (list.value !== true) return json({ ok: false, error: 'The brief could not be sent.', fallback: true }, 502);
  }
  if (env.QUOTE_CAP) await env.QUOTE_CAP.put(day, String(sent + 1), { expirationTtl: 60 * 60 * 48 });
  return json({ ok: true });
}

// Review C2: the form also works without JavaScript. A plain form post is checked exactly like the
// JSON one (it is passed through quote()), and the answer is a short page instead of JSON.
// Turnstile needs JavaScript, so while TURNSTILE_SECRET is set such a post is refused with the email address.
const E = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const answerPage = (title, text, status) => new Response(`<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>${E(title)} | Solertic</title>
<link rel="stylesheet" href="/css/tokens.css"><link rel="stylesheet" href="/css/base.css"></head>
<body style="padding:clamp(24px,6vw,96px);max-width:60ch"><h1 style="font:500 var(--fs-page-title)/1.04 var(--font-title)">${E(title)}</h1>
<p style="margin-top:24px">${text}</p><p style="margin-top:24px"><a href="/">Back to solertic.com</a></p></body></html>`,
  { status, headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' } });

async function formPost(request, env) {
  let data;
  try { data = Object.fromEntries([...(await request.formData())].filter(([, v]) => typeof v === 'string')); }
  catch { return answerPage('The Form Could Not Be Read', 'Please email your brief to <a href="mailto:hello@solertic.com">hello@solertic.com</a>.', 400); }
  const headers = { 'content-type': 'application/json' };
  for (const h of ['origin', 'cf-connecting-ip']) if (request.headers.get(h)) headers[h] = request.headers.get(h);
  const res = await quote(new Request(request.url, { method: 'POST', headers, body: JSON.stringify(data) }), env);
  const body = await res.json().catch(() => ({}));
  if (res.ok && body.ok) return answerPage('Thank You', body.preview ? 'This is a preview of the site, so nothing was sent.' : 'Your brief is with us, and we will reply by email.', 200);
  return answerPage('Your Brief Was Not Sent', `${E(body.error || 'Something went wrong.')} You can email it to <a href="mailto:hello@solertic.com">hello@solertic.com</a> instead.`, res.status);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/api/quote') {
      const type = request.headers.get('content-type') || '';
      if (request.method === 'POST' && /application\/x-www-form-urlencoded|multipart\/form-data/.test(type)) return formPost(request, env);
      return quote(request, env);
    }
    return env.ASSETS.fetch(request);
  },
};
