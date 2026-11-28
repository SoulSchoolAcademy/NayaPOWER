// Build the FIX1 staging worker from the fix1 lane files.
// Base: the CURRENT staged bytes (portal 4249c7d5..., identity 846c41c9...,
// sw abac2ab5...) — the worker already deployed carries CERT-FIX1 +
// ALIGN1; this rebuild changes ONLY the portal, by the FIX1 build:
//   D1: agreement entries -> relative '/agreement' (staged agreement,
//       same host; live-safe too).
//   D5: deed sentence never hidden (returning view keeps the red-N
//       agreement entry); phone move script no longer gated on the
//       nonexistent #fpDeedReader; visible "The Collective Agreement —
//       the red N" caption under the ball.
// Identity is re-embedded BYTE-IDENTICAL (no change). The /agreement
// route still serves the KV agreement file (key agreement-v25-r6f.html,
// untouched). /agreement-landing still 302s to the onboarding landing.
// Routes, bindings and LANDING_URL identical to the R6f worker.
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const sha = b => createHash('sha256').update(b).digest('hex');
const DIR = new URL('./', import.meta.url).pathname;
const portal = readFileSync(DIR + 'portal-fix1.html', 'utf8');
const identity = readFileSync(DIR + 'identity-base.html', 'utf8');
const sw = readFileSync(DIR + 'sw-base.js', 'utf8');
if (sha(Buffer.from(portal)) !== '3fbc641a2050c29c305d41e6eebc4d830201b9f8ef86fabb4e000272920d61b0')
  throw new Error('portal-fix1 sha mismatch');
if (sha(Buffer.from(identity)) !== '846c41c980804b124c68725bb8dd593634f74ea00b6aee2643345f287e0ba743')
  throw new Error('identity-base sha mismatch (staged identity moved?)');
if (sha(Buffer.from(sw)) !== 'abac2ab507fc162788d9bdcd60f895049222e125d1445a4870be71342625d6a3')
  throw new Error('sw-base sha mismatch');
const main = `// portal-frontpage-fix-20261125-r6-staging — STAGED ONLY. Walkthrough-
// alignment FIX1 (2026-11-28), Portal + Certificate lane, on the current
// staged bytes (portal 4249c7d5..., identity 846c41c9...):
//   D1 — agreement entries point at the STAGED agreement: all five
//   navigations are relative '/agreement' (same host; the worker's
//   /agreement route serves the KV agreement file). No portal or
//   certificate link leaves staging for live nayanet.app/agreement.
//   D5 — the agreement entry is deterministic: the red-N deed sentence
//   is never hidden (returning citizens keep the entry too); the phone
//   move script no longer gates on the nonexistent #fpDeedReader; a
//   visible "The Collective Agreement — the red N" caption sits under
//   the ball. Stage intro still shows "The agreement" (#fpNextBtn2).
//   Carried forward unchanged: CERT-FIX1 (D3 digit tiles, D5d), ALIGN1
//   (staged cert links, official-walkthrough redirect), R6f agreement
//   file in KV, R6e one-entry orb, returning view, 27-slide story.
//   Live untouched.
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
writeFileSync(DIR + 'worker-fix1.js', main);
writeFileSync(DIR + 'worker-meta.json', JSON.stringify({main_module: 'worker.js', bindings: [{type: 'kv_namespace', name: 'WELCOME_ASSETS', namespace_id: '1cf80db6183245d19dd5296645a12bd0'}]}, null, 2) + '\n');
const b = readFileSync(DIR + 'worker-fix1.js');
console.log('worker-fix1.js', b.length, 'B sha256', sha(b));
console.log('portal-fix1.html', portal.length, 'B sha256', sha(Buffer.from(portal)));
console.log('identity-base.html', identity.length, 'B sha256', sha(Buffer.from(identity)));
console.log('sw-base.js', sw.length, 'B sha256', sha(Buffer.from(sw)));
