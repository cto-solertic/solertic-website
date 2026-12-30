// Files a quote request in the "Website Quotes" list on Solertic's SharePoint, through Microsoft Graph.
// Off until the SHAREPOINT secret is set on the Worker (source/connect_sharepoint.mjs makes the list, the app and the
// secret, once). The secret is JSON: {tenant, client, secret, site, list}. The app can write to that one list and nothing else.

let saved = { token: '', until: 0, client: '' };   // kept while this copy of the Worker lives

async function token(c) {
  if (saved.token && saved.client === c.client && Date.now() < saved.until) return saved.token;
  const r = await fetch(`https://login.microsoftonline.com/${encodeURIComponent(c.tenant)}/oauth2/v2.0/token`, {
    method: 'POST', signal: AbortSignal.timeout(6000),
    body: new URLSearchParams({ client_id: c.client, client_secret: c.secret, scope: 'https://graph.microsoft.com/.default', grant_type: 'client_credentials' }),
  });
  const out = await r.json().catch(() => ({}));
  if (!r.ok || !out.access_token) throw new Error(`sign-in ${r.status} ${out.error || ''}`);
  saved = { token: out.access_token, client: c.client, until: Date.now() + (Number(out.expires_in || 3600) - 300) * 1000 };
  return saved.token;
}

// true when filed, false when it is switched off. Throws when it should have worked and did not.
export async function file(env, f) {
  if (!env.SHAREPOINT) return false;
  const c = JSON.parse(env.SHAREPOINT);
  const fields = {
    Title: f.name, Email: f.email, Organization: f.org, Country: f.country, ClientType: f.side, Kind: f.kind,
    Items: f.items, Estimate: f.estimate, Currency: f.currency, Deadline: f.when, Budget: f.budget,
    Message: f.brief, Source: f.source, Campaign: f.campaign, Status: 'New',
  };
  for (const k of Object.keys(fields)) if (!fields[k]) delete fields[k];
  if (f.amount) fields.Amount = f.amount;
  if (f.monthly) fields.Monthly = f.monthly;
  const r = await fetch(`https://graph.microsoft.com/v1.0/sites/${c.site}/lists/${c.list}/items`, {
    method: 'POST', signal: AbortSignal.timeout(6000),
    headers: { authorization: `Bearer ${await token(c)}`, 'content-type': 'application/json' }, body: JSON.stringify({ fields }),
  });
  if (!r.ok) { if (r.status === 401) saved.until = 0; throw new Error(`list ${r.status} ${(await r.text()).slice(0, 200)}`); }
  return true;
}
