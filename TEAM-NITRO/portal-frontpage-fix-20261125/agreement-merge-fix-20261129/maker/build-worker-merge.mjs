// Build the AGREEMENT MERGE-FIX (FIX4) staging worker from the lane files.
// NEW worker portal-frontpage-fix-20261125-r9-staging (GATE 3: fresh link;
// the fix7 r7 worker is NOT touched, NOT deleted — fix7 still running).
//   / serves portal.html (FIX3, UNCHANGED)
//   /identity.html serves identity.html (fix7 final, 613,267 B,
//     sha 630b667b... — == staged r7 bytes re-fetched this round)
//   /agreement serves the NEW agreement file from KV (key
//     agreement-v25-r9.html — NEW key; the r8 + r6f keys are untouched)
//   /sw.js serves sw.js. Live untouched.
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = new URL('./', import.meta.url).pathname;
const portal = readFileSync(LANE + 'portal.html', 'utf8');
const identity = readFileSync(LANE + 'identity.html', 'utf8');
const sw = readFileSync(LANE + 'sw.js', 'utf8');
const main = `// portal-frontpage-fix-20261125-r9-staging — STAGED ONLY. AGREEMENT MERGE FIX FIX4 (GATE 3: fresh link; r7/r8 untouched):
//   /agreement lands DIRECTLY on the video page (PROMAX PLAYER, NAYA'S
//   WELCOME title, WATCH NAYA'S WELCOME, audio 0:00/4:18, LET'S GO -> the
//   agreement slides). No bridge page anywhere in the flow — the staged
//   base bytes already had no bridge strings; the bridge lives only on
//   LIVE nayanet.app, untouched by this round.
//   FIX4 (this round): video restored to the ORIGINAL presentation —
//   poster object-fit:cover (fills the 16/9 frame, no black bars) and
//   the play button back INSIDE the video as the overlay facade (the
//   6e below-video row + contain letterbox + 120px/260px frame caps are
//   removed); both red Ns swapped for OFFICAL_N.png byte-for-byte.
//   FIX3 (fit + ticker) is KEPT. Identity = fix7 final (613,267 B sha
//   630b667b...), portal = FIX3 bytes, both UNCHANGED. Live untouched.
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
      const v = await env.WELCOME_ASSETS.get('agreement-v25-r9.html', 'arrayBuffer');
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
