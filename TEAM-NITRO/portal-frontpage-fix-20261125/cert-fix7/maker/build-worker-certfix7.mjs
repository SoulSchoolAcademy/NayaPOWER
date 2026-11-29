// Build the CERT-FIX7 staging worker from the lane files. Same pattern as
// build-worker-certfix1.mjs: / serves portal.html (FIX3, UNCHANGED),
// /identity.html serves identity.html (CERT-FIX7 — D1 closing line +
// D2 taken-state layout fix + D3 soft purple glow behind the N),
// /agreement serves the agreement file from KV (key agreement-v25-r6f.html
// — UNCHANGED, not re-PUT; the worker reads the KV key, not the bytes).
// GATE 3: staged at a NEW worker (portal-frontpage-fix-20261125-r7-staging);
// the fix6 worker is deleted after the new one verifies.
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = new URL('./', import.meta.url).pathname;
const portal = readFileSync(LANE + 'portal.html', 'utf8');
const identity = readFileSync(LANE + 'identity.html', 'utf8');
const sw = readFileSync(LANE + 'sw.js', 'utf8');
const main = `// portal-frontpage-fix-20261125-r7-staging — STAGED ONLY. CERT-FIX7 (GATE 3: fresh link; r6 worker deleted):
//   Certificate: date/time GONE altogether; heading 28px Marcellus white;
//   seal is the OFFICIAL N upright, still, with a 60s orbit ring spinning
//   around it; bottom is JUST the I, centred, bottom-anchored (emblem OUT);
//   the certificate is a phone-framed page — on desk a centred 430px slab,
//   on phone the plaque fills the screen; the I panel pops up INTO the
//   phone frame as a framed obsidian card; ENTER reads 'Enter NayaNET',
//   green #07925f, one input style. Portal + agreement UNCHANGED (FIX3).
//   ALIGN1 (2026-11-28, walkthrough alignment): portal name-entry + "This
//   is me" go to the same-host certificate (/identity.html, no live URL);
//   ?walk=1 redirects to the official walkthrough staging host; the cert
//   hands off there too; agreement end-slide nav sticks to the viewport
//   bottom, show() lands at the top, goToPortal() goes to this same host
//   and its hold is tappable with a 5s re-assign safety.
//   R6f carried forward: ONE entry (orb -> exact URL), no bottom button,
//   agreement opens on the welcome player, 27 slides in order, end slide
//   verbatim deed + Agree + 8 links, no re-prompt, NEW certificate.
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
writeFileSync(LANE + 'worker-consolidated.js', main);
writeFileSync(LANE + 'worker-meta.json', JSON.stringify({main_module: 'worker.js', bindings: [{type: 'kv_namespace', name: 'WELCOME_ASSETS', namespace_id: '1cf80db6183245d19dd5296645a12bd0'}]}, null, 2) + '\n');
const b = readFileSync(LANE + 'worker-consolidated.js');
console.log('worker-consolidated.js', b.length, 'B sha256', sha(b));
console.log('portal.html', portal.length, 'B sha256', sha(Buffer.from(portal)));
console.log('identity.html (CERT-FIX7)', identity.length, 'B sha256', sha(Buffer.from(identity)));
console.log('sw.js', sw.length, 'B sha256', sha(Buffer.from(sw)));
