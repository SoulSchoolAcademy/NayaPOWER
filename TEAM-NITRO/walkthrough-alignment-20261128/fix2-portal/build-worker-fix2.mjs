// Build the FIX2 staging worker from the fix2 lane files.
// Base: the CURRENT staged bytes (portal 3fbc641a..., identity 846c41c9...,
// sw abac2ab5...) — == FIX1; staged has not moved since FIX1. This rebuild
// changes the portal (D1, caption, D8, corners) and the identity (7a).
//   D1 — Jump back in + walk-end Hub button -> STAGED Hub R23 (proof host),
//   carrying ?name=&alias=&cert= + naya_walkthrough_identity in storage.
//   Caption — the visible "The Collective Agreement — the red N" caption
//   is OFF the Portal (Shawn's call, supersedes FIX1 D5c); red N stays.
//   D8 — returning greeting always names the person (name, else alias),
//   Marcellus gold-name face kept. Corners — bottom-corner N home links
//   anchor to the page bottom (bottom:8px), whole on-page at every width.
//   7a — certificate walkthroughEntryUrl passes &cert= (arg, else stored
//   nayanet_smart_cert); cert stored to localStorage the moment known.
// sw.js re-embedded BYTE-IDENTICAL. /agreement still serves the KV file
// (key agreement-v25-r6f.html, untouched). /agreement-landing still 302s.
// Routes, bindings and LANDING_URL identical to the FIX1 worker.
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const sha = b => createHash('sha256').update(b).digest('hex');
const DIR = new URL('./', import.meta.url).pathname;
const portal = readFileSync(DIR + 'portal-fix2.html', 'utf8');
const identity = readFileSync(DIR + 'identity-fix2.html', 'utf8');
const sw = readFileSync(DIR + 'sw-base.js', 'utf8');
if (sha(Buffer.from(portal)) !== 'e35336327ccfbd44c2c1c4ec1537c99165898cbffeab8f8379ccdd3643ad7d35')
  throw new Error('portal-fix2 sha mismatch');
if (sha(Buffer.from(identity)) !== 'ccecbd705d6c4de280c2d1f516117099663890e367c296a092fde97658808610')
  throw new Error('identity-fix2 sha mismatch');
if (sha(Buffer.from(sw)) !== 'abac2ab507fc162788d9bdcd60f895049222e125d1445a4870be71342625d6a3')
  throw new Error('sw-base sha mismatch');
const main = `// portal-frontpage-fix-20261125-r6-staging — STAGED ONLY. Walkthrough-
// alignment FIX2 (2026-11-28), Portal + Certificate lane, on the current
// staged bytes (portal 3fbc641a..., identity 846c41c9...):
//   D1 — Jump back in + walk-end Hub button go to the STAGED Hub R23
//   candidate (proof host), carrying ?name=&alias=&cert= and writing
//   naya_walkthrough_identity to localStorage. No Jump leaves staging
//   for the live Hub any more.
//   CAPTION — the visible "The Collective Agreement — the red N" caption
//   is OFF the Portal (Shawn's call; supersedes FIX1 D5c). The red N
//   stays; its aria-label keeps the name for screen readers.
//   D8 — the returning greeting always names the person (stored name,
//   else stored alias), Marcellus gold-name face.
//   CORNERS — the bottom-corner N home links anchor to the page bottom
//   (bottom:8px), whole on the page at every width (were 4px/10px cut).
//   7a — the certificate's walkthroughEntryUrl passes &cert=<cert_no>
//   (arg, else stored nayanet_smart_cert); the cert number is stored
//   to localStorage the moment it is known (restore, claim, re-read).
//   FIX2b (same round, second pass) — Element Family, literally from
//   the locked vault (harvest-family.mjs + proof): red N is the family
//   orb (Crimson 56px), both .enter buttons are family btn-obs with
//   enter orbs, certificate ENTER is family enter-btn with an enter
//   orb; vault fonts + :root vars + factory JS harvested verbatim.
//   "Read the agreement ✦" bottom link restored in the botbar ->
//   staged /agreement (was removed in B2). /agreement in KV is now
//   the FIX2 video page (footer collapsed to one "agreement" link;
//   desktop + mobile fit) — see build-agreement-fix2.mjs.
//   Carried forward unchanged: FIX1 D1 (relative /agreement), D5a/D5b,
//   CERT-FIX1 (D3 digit tiles, D5d), ALIGN1 (staged cert links,
//   official-walkthrough redirect), R6f agreement file in KV, R6e
//   one-entry orb, returning view, 27-slide story. Live untouched.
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
writeFileSync(DIR + 'worker-fix2.js', main);
writeFileSync(DIR + 'worker-meta.json', JSON.stringify({main_module: 'worker.js', bindings: [{type: 'kv_namespace', name: 'WELCOME_ASSETS', namespace_id: '1cf80db6183245d19dd5296645a12bd0'}]}, null, 2) + '\n');
const b = readFileSync(DIR + 'worker-fix2.js');
console.log('worker-fix2.js', b.length, 'B sha256', sha(b));
console.log('portal-fix2.html', portal.length, 'B sha256', sha(Buffer.from(portal)));
console.log('identity-fix2.html', identity.length, 'B sha256', sha(Buffer.from(identity)));
console.log('sw-base.js', sw.length, 'B sha256', sha(Buffer.from(sw)));
