// Build the CERT-FIX8 staging worker from the lane files. Same pattern as
// build-worker-certfix7.mjs: / serves portal.html (FIX3, UNCHANGED),
// /identity.html serves identity.html (CERT-FIX8 — "This is me" button +
// whole flow removed; sizing preserved), /agreement serves the agreement
// file from KV (key agreement-v26-r10.html — NEW, fix8 phone frame; the
// r9 key is untouched, not re-PUT).
// GATE 3: staged at a NEW worker (portal-frontpage-fix-20261125-r10-staging);
// the r9 worker is deleted after the new one verifies.
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = new URL('./', import.meta.url).pathname;
const portal = readFileSync(LANE + 'portal.html', 'utf8');
const identity = readFileSync(LANE + 'identity.html', 'utf8');
const sw = readFileSync(LANE + 'sw.js', 'utf8');
const main = `// portal-frontpage-fix-20261125-r10-staging — STAGED ONLY. CERT-FIX8 + AGREEMENT PHONE-FRAME (GATE 3: fresh link; r9 worker deleted):
//   Certificate: the "This is me" / "it's my name" button is GONE altogether —
//   button, handler, flow, comments — no "Jump back in" and no "This is me"
//   anywhere on the certificate; the taken message stays green and the
//   citizen picks a different alias. Sizing preserved: full-size on
//   desktop/laptop, collapsed on mobile (no CSS change to identity).
//   Agreement: PHONE FRAME around the edge on mobile (<=640px) — 6px
//   board-black bezel, chrome rim, 28px radius, camera lens + home pill;
//   the royal frame sits whole inside it; desktop untouched, video/deck
//   flow untouched. Portal UNCHANGED (FIX3). Live untouched.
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
      const v = await env.WELCOME_ASSETS.get('agreement-v26-r10.html', 'arrayBuffer');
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
writeFileSync(LANE + 'worker-consolidated.js', main);
writeFileSync(LANE + 'worker-meta.json', JSON.stringify({main_module: 'worker.js', bindings: [{type: 'kv_namespace', name: 'WELCOME_ASSETS', namespace_id: '1cf80db6183245d19dd5296645a12bd0'}]}, null, 2) + '\n');
const b = readFileSync(LANE + 'worker-consolidated.js');
console.log('worker-consolidated.js', b.length, 'B sha256', sha(b));
console.log('portal.html', portal.length, 'B sha256', sha(Buffer.from(portal)));
console.log('identity.html (CERT-FIX8)', identity.length, 'B sha256', sha(Buffer.from(identity)));
console.log('sw.js', sw.length, 'B sha256', sha(Buffer.from(sw)));
