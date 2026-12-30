// Connects the website's quote forms to SharePoint. Run it once, on your own computer, signed in as a Microsoft 365 admin:
//
//   node source/connect_sharepoint.mjs
//
// It asks you to sign in to Microsoft in the browser, then:
//   1. makes a list called "Website Quotes" on the main SharePoint site (or uses the one already there)
//   2. makes an app, "Solertic website quotes", that may write to that one list and nothing else
//   3. adds a test line to the list
//   4. saves the app's key on the live Worker as the SHAREPOINT secret, with wrangler (it may ask you to sign in to Cloudflare)
//
// The key is never printed or written to a file. It lasts two years: run this again before then for a new one.
// Another site: node source/connect_sharepoint.mjs --site contoso.sharepoint.com:/sites/Sales
import { spawn } from 'node:child_process';

const GRAPH = process.env.GRAPH_URL || 'https://graph.microsoft.com/v1.0', LOGIN = process.env.LOGIN_URL || 'https://login.microsoftonline.com';
const TOOL = '14d82eec-204b-4c2f-b7e8-296a70dab67e';   // Microsoft Graph Command Line Tools, Microsoft's own sign-in app
const GRAPH_APP = '00000003-0000-0000-c000-000000000000', ROLE = 'Lists.SelectedOperations.Selected';
const SCOPE = ['Sites.FullControl.All', 'Application.ReadWrite.All', 'AppRoleAssignment.ReadWrite.All'].map(s => `https://graph.microsoft.com/${s}`).join(' ');
const LIST = 'Website Quotes', APP = 'Solertic website quotes', WORKER = 'solertic-site';
const at = process.argv.indexOf('--site'), site = at > 0 ? process.argv[at + 1] : 'root';
const wait = ms => new Promise(r => setTimeout(r, ms)), say = t => console.log(t);

const text = name => ({ name, text: {} }), long = name => ({ name, text: { allowMultipleLines: true, linesForEditing: 8 } });
const choice = (name, choices) => ({ name, choice: { allowTextEntry: true, choices, displayAs: 'dropDownMenu' } });
const COLUMNS = [
  text('Email'), text('Organization'), text('Country'), choice('ClientType', ['Businesses and Government', 'International Development', 'Not sure yet']),
  choice('Status', ['New', 'Quoted', 'Won', 'Lost']), choice('Kind', ['Instant quote', 'Written brief']), long('Items'), text('Estimate'),
  { name: 'Amount', number: {} }, { name: 'Monthly', number: {} }, text('Currency'), text('Deadline'), text('Budget'), long('Message'), long('Source'), long('Campaign'),
];

const post = async (url, body) => { const r = await fetch(url, { method: 'POST', body: new URLSearchParams(body) }); return r.json(); };
async function signIn() {
  const d = await post(`${LOGIN}/organizations/oauth2/v2.0/devicecode`, { client_id: TOOL, scope: SCOPE });
  if (!d.device_code) throw new Error(`Microsoft did not start the sign-in: ${d.error_description || d.error}`);
  say(`\n${d.message}\n`);
  for (let every = (d.interval ?? 5) * 1000, end = Date.now() + d.expires_in * 1000; Date.now() < end;) {
    await wait(every);
    const t = await post(`${LOGIN}/organizations/oauth2/v2.0/token`, { grant_type: 'urn:ietf:params:oauth:grant-type:device_code', client_id: TOOL, device_code: d.device_code });
    if (t.access_token) return t.access_token;
    if (t.error === 'slow_down') every += 5000;
    else if (t.error !== 'authorization_pending') throw new Error(`Sign-in did not work: ${t.error_description || t.error}`);
  }
  throw new Error('The sign-in code ran out. Run this again.');
}
const api = token => async (method, path, body) => {
  const r = await fetch(GRAPH + path, { method, headers: { authorization: `Bearer ${token}`, 'content-type': 'application/json' }, body: body && JSON.stringify(body) });
  const out = r.status === 204 ? {} : await r.json().catch(() => ({}));
  if (!r.ok) throw Object.assign(new Error(`${method} ${path.split('?')[0]}: ${r.status} ${out.error?.message || ''}`), { status: r.status });
  return out;
};
// New things take a moment to reach all of Microsoft's servers.
async function patiently(run, tries = 8) {
  for (let i = 1; ; i++) try { return await run(); } catch (e) { if (i >= tries) throw e; await wait(Number(process.env.RETRY_MS || 5000)); }
}
const find = async (g, path) => (await g('GET', path)).value?.[0];
const q = s => encodeURIComponent(s);

async function main() {
  const me = api(await signIn());
  const place = await me('GET', `/sites/${site}?$select=id,webUrl`), org = (await me('GET', '/organization?$select=id')).value[0].id;

  let list = (await me('GET', `/sites/${place.id}/lists?$select=id,displayName,webUrl&$top=200`)).value.find(l => l.displayName === LIST);
  if (list) {
    const have = new Set((await me('GET', `/sites/${place.id}/lists/${list.id}/columns?$select=name`)).value.map(c => c.name));
    for (const c of COLUMNS) if (!have.has(c.name)) await me('POST', `/sites/${place.id}/lists/${list.id}/columns`, c);
    say(`1. Using the list already there: ${list.webUrl}`);
  } else {
    list = await me('POST', `/sites/${place.id}/lists`, { displayName: LIST, description: 'Quote requests from solertic.com', columns: COLUMNS, list: { template: 'genericList' } });
    say(`1. Made the list: ${list.webUrl}`);
  }

  const graph = await find(me, `/servicePrincipals?$filter=${q(`appId eq '${GRAPH_APP}'`)}&$select=id,appRoles`);
  const role = graph.appRoles.find(r => r.value === ROLE && r.allowedMemberTypes.includes('Application'));
  if (!role) throw new Error(`Microsoft Graph has no ${ROLE} permission here.`);
  const app = await find(me, `/applications?$filter=${q(`displayName eq '${APP}'`)}&$select=id,appId`)
    || await me('POST', '/applications', { displayName: APP, signInAudience: 'AzureADMyOrg', requiredResourceAccess: [{ resourceAppId: GRAPH_APP, resourceAccess: [{ id: role.id, type: 'Role' }] }] });
  const sp = await find(me, `/servicePrincipals?$filter=${q(`appId eq '${app.appId}'`)}&$select=id`) || await patiently(() => me('POST', '/servicePrincipals', { appId: app.appId }));
  const given = await patiently(() => me('GET', `/servicePrincipals/${sp.id}/appRoleAssignments`));
  if (!given.value.some(a => a.appRoleId === role.id)) await patiently(() => me('POST', `/servicePrincipals/${sp.id}/appRoleAssignments`, { principalId: sp.id, resourceId: graph.id, appRoleId: role.id }));
  await patiently(() => me('POST', `/sites/${place.id}/lists/${list.id}/permissions`, { roles: ['write'], grantedToV2: { application: { id: app.appId, displayName: APP } } }));
  const end = new Date(); end.setFullYear(end.getFullYear() + 2);
  const key = await patiently(() => me('POST', `/applications/${app.id}/addPassword`, { passwordCredential: { displayName: 'solertic.com Worker', endDateTime: end.toISOString() } }));
  say('2. Made the app. It can write to that list and nothing else.');

  await patiently(async () => {
    const t = await post(`${LOGIN}/${org}/oauth2/v2.0/token`, { client_id: app.appId, client_secret: key.secretText, scope: 'https://graph.microsoft.com/.default', grant_type: 'client_credentials' });
    if (!t.access_token) throw new Error(t.error_description || t.error);
    await api(t.access_token)('POST', `/sites/${place.id}/lists/${list.id}/items`, { fields: { Title: 'Test from the setup. You can delete this line.', Kind: 'Instant quote', Status: 'New' } });
  }, 24);
  say('3. Added a test line to the list.');

  const value = JSON.stringify({ tenant: org, client: app.appId, secret: key.secretText, site: place.id, list: list.id });
  const cmd = process.env.WRANGLER ? process.env.WRANGLER.split(' ') : ['npx', '--yes', 'wrangler'];
  await new Promise((ok, no) => {
    const p = spawn(cmd[0], [...cmd.slice(1), 'secret', 'put', 'SHAREPOINT', '--name', WORKER], { stdio: ['pipe', 'inherit', 'inherit'], shell: process.platform === 'win32' });
    p.on('error', no); p.on('exit', c => c ? no(new Error('The key was not saved on the Worker. Run "npx wrangler login", then run this again.')) : ok());
    p.stdin.end(value);
  });
  say('4. Saved the key on the live website. Quote requests now go to the list as well as to email.');
}
main().catch(e => { console.error(`\nStopped: ${e.message}`); process.exit(1); });
