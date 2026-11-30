// CERT-FIX9 verifier: re-fetch the STAGED r11 worker routes and re-check
// them against the lane files + the FIX9 assertions. Nothing on trust.
// Adapted from verify-fix8.mjs (r10 -> r11, fix8 -> fix9 shas).
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = new URL('./', import.meta.url).pathname;
const BASE = 'https://portal-frontpage-fix-20261125-r11-staging.nayapower.workers.dev';
const get = async (p) => {
  const r = await fetch(BASE + p, {headers: {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}});
  if (!r.ok) throw new Error(p + ' HTTP ' + r.status);
  return Buffer.from(await r.arrayBuffer());
};
const assert = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) process.exitCode = 1; };
const count = (h, sub) => h.split(sub).length - 1;
const stagedIdent = await get('/identity.html');
const laneIdent = readFileSync(LANE + 'identity.html');
assert('staged identity == lane identity.html (bytes + sha)', stagedIdent.equals(laneIdent));
console.log('identity', stagedIdent.length, 'B sha256', sha(stagedIdent));
const stagedPortal = await get('/');
const lanePortal = readFileSync(LANE + 'portal.html');
assert('staged portal == lane portal.html (bytes + sha)', stagedPortal.equals(lanePortal));
console.log('portal', stagedPortal.length, 'B sha256', sha(stagedPortal));
const stagedAgr = await get('/agreement');
assert('staged /agreement == fix8 r10 bytes (23412751 B, sha 000f9c19...)', stagedAgr.length === 23412751 && sha(stagedAgr) === '000f9c1951f9d44dcc6f50047d8eb51189399394c42ab55bdd21811f250d9b5a');
console.log('/agreement', stagedAgr.length, 'B sha256', sha(stagedAgr));
const stagedSw = await get('/sw.js');
assert('staged sw.js == lane sw.js', stagedSw.equals(readFileSync(LANE + 'sw.js')));
const i = stagedIdent.toString('utf8');
assert('FIX9 staged identity is the fix9 bytes (352919 B, sha e53ce926...)', stagedIdent.length === 352919 && sha(stagedIdent) === 'e53ce9268fc493a25698a948fac9229dc0d3b0ff0a5e5d0fbcff277c3c1e8d9c');
for (const s of ['This is me', 'fpThisIsMe', '_tim', 'Jump back in', 'returnJump', 'formatCertStamp', 'certDate', 'Certificate of Smart Identity', 'logo-hero', 'seal-star']) {
  assert(`FIX9: "${s}" 0 hits in STAGED identity`, count(i, s) === 0);
}
assert('FIX9: no pink-9 in STAGED identity', count(i, '#ff1493') === 0);
assert('FIX9: header 1x in STAGED identity', count(i, 'CERTIFICATE OF THE COLLECTIVE AGREEMENT') === 1);
assert('FIX9: ENTER "Enter NayaNET" 1x in STAGED identity', count(i, 'Enter NayaNET') === 1);
assert('FIX9: D5 N orb in STAGED identity', i.includes('id="certSealOrb"') && i.includes('<span class="n-letter">N</span>'));
assert('FIX9: privacy panel + Shawn words in STAGED identity', i.includes('public by choice, shared by consent'));
assert('FIX9: taken green message intact in STAGED identity', count(i, 'That alias is already claimed on another device. Pick a different alias to continue.') === 1);
assert('KEEP: sysClock intact in STAGED identity', i.includes('id="sysClock"'));
assert('KEEP: portal untouched (FIX3 sha)', sha(stagedPortal) === '6284d8bac7b5454cb31d4848ba2361c57d30750d30de20f7b9805433e5dd8489');
console.log('VERIFY DONE');
