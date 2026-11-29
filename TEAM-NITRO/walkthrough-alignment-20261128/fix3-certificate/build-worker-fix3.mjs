// Build the FIX3 staging worker from the fix3 lane files.
// Base: fix2 staged bytes (portal e3533632..., identity ccecbd70...,
// sw abac2ab5...). This rebuild changes:
//   IDENTITY (FIX3) — the certificate overlap + foot fit: the head
//   band's content spilled over the centre band (min-height:0), so
//   the live-date plaque covered the hero name in BOTH states and
//   the privacy line ran past the card. Fix: seal steps to its
//   panels-state size whenever the panels show, head rhythm
//   tightens, echo steps down under 900px heights, the v2.11.1 foot
//   rhythm extends to the TAKEN state, phone panels foot compresses,
//   600-700px heights fit the grid instead of scrolling; long typed
//   names shrink to one line (fitCertEcho, composing only).
//   PORTAL (FIX3, defect 2) — "This is me" shows in the returning
//   view, as on live; its tap goes to /identity.html (staged).
// sw.js re-embedded BYTE-IDENTICAL. /agreement still serves the KV
// file (key agreement-v25-r6f.html, untouched). /agreement-landing
// still 302s. Routes, bindings and LANDING_URL identical to FIX2.
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const sha = b => createHash('sha256').update(b).digest('hex');
const DIR = new URL('./', import.meta.url).pathname;
const portal = readFileSync(DIR + 'portal-fix3.html', 'utf8');
const identity = readFileSync(DIR + 'identity-fix3.html', 'utf8');
const sw = readFileSync(DIR + 'sw-base.js', 'utf8');
if (sha(Buffer.from(portal)) !== '6284d8bac7b5454cb31d4848ba2361c57d30750d30de20f7b9805433e5dd8489')
  throw new Error('portal-fix3 sha mismatch');
if (sha(Buffer.from(identity)) !== '1b0d84e25456e73a6c4de48447a074d6202c38966303f3ee9e791a1e85b2c3d0')
  throw new Error('identity-fix3 sha mismatch');
if (sha(Buffer.from(sw)) !== 'abac2ab507fc162788d9bdcd60f895049222e125d1445a4870be71342625d6a3')
  throw new Error('sw-base sha mismatch');
const main = `// portal-frontpage-fix-20261125-r6-staging — STAGED ONLY. Walkthrough-
// alignment FIX3 (2026-11-29), Certificate lane, on the fix2 staged bytes
// (portal e3533632..., identity ccecbd70...):
//   FIX3 CERTIFICATE — hero name NEVER overlaps the live-date plaque,
//   privacy line whole, in BOTH states (taken/composing and certified),
//   at 390x844 first, then 1440x900, and at shorter viewports
//   (390x700, 1440x800). Measured root cause: the head band's content
//   exceeded its 1fr track and .face-zone{min-height:0} let it spill
//   over the centre band. Fix by the page's own patterns: seal steps
//   to its panels-state size when the panels show; head rhythm
//   tightens; echo steps down under 900px heights; the v2.11.1 foot
//   rhythm extends to the TAKEN state; phone panels foot compresses;
//   600-700px heights fit the grid instead of scrolling; long typed
//   names shrink to one line (composing only). Heading + name font
//   untouched (captain decisions).
//   FIX3 PORTAL (fix2 checker defect 2) — "This is me" shows in the
//   returning view, as on live; tap goes to /identity.html (staged).
//   Carried forward unchanged: FIX2 (D1 staged Hub R23 Jump, caption
//   OFF, D8 greeting, corners, 7a cert travel, family orb/buttons,
//   "Read the agreement" link), FIX1 (D1, D5a/D5b, CERT-FIX1 D3,
//   ALIGN1), R6f agreement file in KV, R6e one-entry orb, returning
//   view, 27-slide story. Live untouched.
const PORTAL = ${JSON.stringify(portal)};
const IDENTITY = ${JSON.stringify(identity)};
const SW = ${JSON.stringify(sw)};
const LANDING_URL = 'https://naya-onboarding-landing-20261124-staging.nayapower.workers.dev/';
const H = {'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store'};
const ASSET_CT = {'.jpg': 'image/jpeg', '.png': 'image/png'};
export default {
  async fetch(req, env) {
    const u = new URL(req.url);
    if (u.pathname === '/' || u.pathname === '/index.html')
      return new Response(PORTAL, {headers: H});
    if (u.pathname === '/identity.html')
      return new Response(IDENTITY, {headers: H});
    if (u.pathname === '/sw.js')
      return new Response(SW, {headers: {'content-type': 'application/javascript; charset=utf-8', 'cache-control': 'no-store'}});
    if (u.pathname === '/agreement-landing')
      return Response.redirect(LANDING_URL, 302);
    if (u.pathname === '/agreement') {
      const v = await env.WELCOME_ASSETS.get('agreement-v25-r6f.html', 'arrayBuffer');
      if (v === null) return new Response('Agreement not staged', {status: 404});
      return new Response(v, {headers: H});
    }
    const m = u.pathname.match(/^\\/(agmt-[a-z0-9-]+\\.(?:jpg|png)|naya-emblem-cut\\.png)$/);
    if (m) {
      const key = 'wbf-' + m[1];
      const ext = m[1].slice(m[1].lastIndexOf('.'));
      const v = await env.WELCOME_ASSETS.get(key, 'arrayBuffer');
      if (v === null) return new Response('Not found', {status: 404});
      return new Response(v, {headers: {'content-type': ASSET_CT[ext], 'cache-control': 'public, max-age=86400'}});
    }
    return new Response('Not found', {status: 404});
  }
};
`;
writeFileSync(DIR + 'worker-fix3.js', main);
writeFileSync(DIR + 'worker-meta.json', JSON.stringify({main_module: 'worker.js', bindings: [{type: 'kv_namespace', name: 'WELCOME_ASSETS', namespace_id: '1cf80db6183245d19dd5296645a12bd0'}]}, null, 2) + '\n');
const b = readFileSync(DIR + 'worker-fix3.js');
console.log('worker-fix3.js', b.length, 'B sha256', sha(b));
console.log('portal-fix3.html', Buffer.byteLength(portal), 'B sha256', sha(Buffer.from(portal)));
console.log('identity-fix3.html', Buffer.byteLength(identity), 'B sha256', sha(Buffer.from(identity)));
console.log('sw-base.js', Buffer.byteLength(sw), 'B sha256', sha(Buffer.from(sw)));
