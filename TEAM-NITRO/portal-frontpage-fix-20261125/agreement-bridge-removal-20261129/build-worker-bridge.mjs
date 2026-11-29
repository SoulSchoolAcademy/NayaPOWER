// Build the AGREEMENT-BRIDGE-REMOVAL staging worker from the lane files.
// NEW worker portal-frontpage-fix-20261125-r8-staging (GATE 3: fresh link;
// the fix7 r7 worker is NOT touched, NOT deleted — fix7 still running).
//   / serves portal.html (FIX3, UNCHANGED)
//   /identity.html serves identity.html (the STAGED r7 fix7 bytes, 613,265 B,
//     sha 3ca0ed6a... — re-fetched during this round; fix7's lane file moved
//     mid-round so the staged bytes are the pinned ones)
//   /agreement serves the NEW agreement file from KV (key
//     agreement-v25-r8.html — NEW key; the r6f key is untouched, fix7 safe)
//   /sw.js serves sw.js. Live untouched.
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = new URL('./', import.meta.url).pathname;
const portal = readFileSync(LANE + 'portal.html', 'utf8');
const identity = readFileSync(LANE + 'identity.html', 'utf8');
const sw = readFileSync(LANE + 'sw.js', 'utf8');
const main = `// portal-frontpage-fix-20261125-r8-staging — STAGED ONLY. AGREEMENT BRIDGE REMOVAL (GATE 3: fresh link; r7 untouched):
//   /agreement lands DIRECTLY on the video page (PROMAX PLAYER, NAYA'S
//   WELCOME title, WATCH NAYA'S WELCOME, audio 0:00/4:18, LET'S GO -> the
//   agreement slides). No bridge page anywhere in the flow — the staged
//   base bytes already had no bridge strings; the bridge lives only on
//   LIVE nayanet.app, untouched by this round.
//   FIX3 (this round, CSS only): cover + footer fit inside exactly
//   100dvh (stage reserves the footer's 48px; footer trims to 40px +
//   8px margin) so the single "agreement" footer link is above the fold
//   at 390x844 and desktop; the title ticker scrolls at rest on the
//   cover so the phone title is never cut mid-word; 18px phone slack
//   trim. Identity = staged r7 fix7 bytes (613,265 B sha 3ca0ed6a...),
//   portal = FIX3 bytes, both UNCHANGED. Live untouched.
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
      const v = await env.WELCOME_ASSETS.get('agreement-v25-r8.html', 'arrayBuffer');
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
console.log('identity.html (staged r7 fix7 bytes)', identity.length, 'B sha256', sha(Buffer.from(identity)));
console.log('sw.js', sw.length, 'B sha256', sha(Buffer.from(sw)));
