// solertic.com: sends quote requests to hello@solertic.com.
//
// Only /api/* reaches this Worker (wrangler.jsonc, run_worker_first); every page and image is served
// straight from static assets, and www.solertic.com is redirected by a zone Redirect Rule.
//
// POST /api/quote takes the form as JSON and emails the brief through Cloudflare Email Service from
// website@mail.solertic.com, with the visitor's address as Reply-To. Before sending, in order:
//   same-site check, size limit, hidden field and timing (crude bots), field checks,
//   QUOTE_IP rate limit (3 a minute per visitor), Turnstile (when TURNSTILE_SECRET is set),
//   DAILY_CAP (briefs a day, counted in QUOTE_CAP). Over the cap the page offers an email draft instead.

const TO = 'hello@solertic.com';
const FROM = { email: 'website@mail.solertic.com', name: 'Solertic website' };
const FOR = { business: 'Business and public sector', development: 'International development' };
const LIMITS = { name: 120, email: 200, org: 200, country: 120, for: 40, brief: 5000, when: 200, budget: 200 };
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
    '',
    f.brief,
    '',
    '-- Sent from the quote form on solertic.com. Reply to answer them directly.',
  ].join('\n');

  try {
    await env.EMAIL.send({ from: FROM, to: TO, replyTo: f.email, subject, text });
  } catch (e) {
    console.error('quote email failed', e && e.code, e && e.message);
    return json({ ok: false, error: 'The brief could not be sent.', fallback: true }, 502);
  }
  if (env.QUOTE_CAP) await env.QUOTE_CAP.put(day, String(sent + 1), { expirationTtl: 60 * 60 * 48 });
  return json({ ok: true });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/api/quote') return quote(request, env);
    return env.ASSETS.fetch(request);
  },
};
