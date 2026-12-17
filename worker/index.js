// solertic.com: serves the static site and sends quote requests to hello@solertic.com.
//
// Everything except POST /api/quote is a static file (env.ASSETS). The quote form posts JSON here;
// the brief is emailed through Cloudflare Email Service from website@mail.solertic.com, with the
// visitor's address as Reply-To so answering the email answers them.

const TO = 'hello@solertic.com';
const FROM = { email: 'website@mail.solertic.com', name: 'Solertic website' };
const FOR = { business: 'Business and public sector', development: 'International development' };
const LIMITS = { name: 120, email: 200, org: 200, country: 120, for: 40, brief: 5000, when: 200, budget: 200 };
const EMAIL_RE = /^[^\s@<>"]+@[^\s@<>"]+\.[^\s@<>"]+$/;

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });

async function quote(request, env) {
  if (request.method !== 'POST') return json({ ok: false, error: 'Use POST.' }, 405);
  // Only this site's own pages may post here.
  const origin = request.headers.get('origin');
  if (origin && new URL(origin).hostname !== new URL(request.url).hostname) return json({ ok: false, error: 'Wrong origin.' }, 403);

  let data;
  try { data = await request.json(); } catch { return json({ ok: false, error: 'The form could not be read.' }, 400); }
  if (!data || typeof data !== 'object') return json({ ok: false, error: 'The form could not be read.' }, 400);

  // A field people never see: anything in it is a bot. Answer as if it worked.
  if (String(data.website || '').trim()) return json({ ok: true });
  // A form sent within two seconds of the page opening is not a person typing.
  const opened = Number(data.opened || 0);
  if (opened && Date.now() - opened < 2000) return json({ ok: true });

  const f = {};
  for (const [k, max] of Object.entries(LIMITS)) f[k] = String(data[k] ?? '').replace(/\r/g, '').trim().slice(0, max);
  if (!f.name || !f.brief || !EMAIL_RE.test(f.email)) return json({ ok: false, error: 'Please add your name, a valid email and what you need.' }, 422);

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
    return json({ ok: false, error: 'The brief could not be sent.' }, 502);
  }
  return json({ ok: true });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    // One address for the site: www goes to the bare domain.
    if (url.hostname === 'www.solertic.com') {
      url.hostname = 'solertic.com';
      return Response.redirect(url.toString(), 301);
    }
    if (url.pathname === '/api/quote') return quote(request, env);
    return env.ASSETS.fetch(request);
  },
};
