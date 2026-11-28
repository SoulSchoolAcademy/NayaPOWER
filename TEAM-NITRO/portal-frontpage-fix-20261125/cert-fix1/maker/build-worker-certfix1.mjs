// Build the CERT-FIX1 staging worker from the lane files. Same pattern as
// build-worker-r6f.mjs: / serves portal.html (CERT-FIX1 D5d), /identity.html
// serves identity.html (CERT-FIX1 D1-D4), /agreement serves the fixed
// agreement file from KV (key agreement-v25-r6f.html — re-PUT with the
// CERT-FIX1 D5c bytes; the worker reads the KV key, not the bytes).
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = new URL('./', import.meta.url).pathname;
const portal = readFileSync(LANE + 'portal.html', 'utf8');
const identity = readFileSync(LANE + 'identity.html', 'utf8');
const sw = readFileSync(LANE + 'sw.js', 'utf8');
const main = `// portal-frontpage-fix-20261125-r6-staging — STAGED ONLY. CERT-FIX1:
//   Certificate: "Jump back in" gone, INSTALL APP gone, live date/time
//   centred in day colours + digit tiles, the alias line whole at 390 +
//   1440. Portal story end slide: deed whole AND title whole on arrival at
//   desk (board widens on the last slide; the R6f scroll hack is gone).
//   Agreement end slide (KV key agreement-v25-r6f.html): last slide only,
//   the stage grows to its content and the panel stops clipping, so the
//   body text + franchise image are visible on arrival.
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
console.log('identity.html (CERT-FIX1)', identity.length, 'B sha256', sha(Buffer.from(identity)));
console.log('sw.js', sw.length, 'B sha256', sha(Buffer.from(sw)));
