// FIX1 verifier: re-fetch the STAGED worker bytes and re-check them
// against the fix1 lane files + the FIX1 assertions. Node only.
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {Script} from 'node:vm';
const sha = b => createHash('sha256').update(b).digest('hex');
const DIR = new URL('./', import.meta.url).pathname;
const BASE = 'https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev';
const get = async (p) => {
  const r = await fetch(BASE + p, {headers: {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}});
  if (!r.ok) throw new Error(p + ' HTTP ' + r.status);
  return Buffer.from(await r.arrayBuffer());
};
const assert = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) process.exitCode = 1; };
const stagedPortal = await get('/');
const lanePortal = readFileSync(DIR + 'portal-fix1.html');
assert('staged portal == lane portal-fix1.html (bytes + sha)', stagedPortal.equals(lanePortal));
console.log('portal', stagedPortal.length, 'B sha256', sha(stagedPortal));
const stagedIdent = await get('/identity.html');
const laneIdent = readFileSync(DIR + 'identity-base.html');
assert('staged identity == lane identity-base.html (bytes + sha, UNCHANGED)', stagedIdent.equals(laneIdent));
console.log('identity', stagedIdent.length, 'B sha256', sha(stagedIdent));
const stagedSw = await get('/sw.js');
const laneSw = readFileSync(DIR + 'sw-base.js');
assert('staged sw.js == lane sw-base.js', stagedSw.equals(laneSw));
const stagedAgr = await get('/agreement');
console.log('/agreement', stagedAgr.length, 'B sha256', sha(stagedAgr));
assert('/agreement UNCHANGED by this round (48420f96...)', sha(stagedAgr).startsWith('48420f96'));
const p = stagedPortal.toString('utf8');
assert('D1: zero live-agreement URLs in staged portal', !p.includes('https://nayanet.app/agreement'));
assert('D1: 4 relative navigations + orb on /agreement', (p.split("window.location.href='/agreement'").length - 1) === 4 && p.includes("window.location.href = '/agreement'"));
assert('D5a: deed sentence never hidden', !p.includes('_deed.hidden=true'));
assert('D5b: phone move guard fixed, reader inserts guarded', p.includes('if (!stage || !portal || !content || !sentence) return;') && (p.match(/if \(reader\) (stage|content)\.insertBefore\(reader/g) || []).length === 2);
assert('D5c: visible label under the ball (exact text, once)', (p.match(/class="fp-circle-n-label"/g) || []).length === 1 && p.includes('>The Collective Agreement — the red N</span>'));
assert('D5c: label CSS white 17px', p.includes('.fp-circle-n-label{display:block;margin-top:6px;color:#fff;font-size:17px'));
assert('D5: stage intro still shows The agreement', p.includes("nextBtn2.textContent='The agreement"));
assert('kept: CERT-FIX1 D5d + ALIGN1 redirect + staged cert links', p.includes('#fpStory.fp-last .fp-story-art{flex:0.7 1 0}') && p.includes('https://official-walkthrough-staging.nayapower.workers.dev/?walk=1') && (p.split("window.location.href='/identity.html'").length - 1) === 2);
assert('kept: certificate finish inputs intact (identity unchanged)', sha(stagedIdent).startsWith('846c41c9'));
assert('kept: completion flag on BOTH Agree paths', (p.match(/localStorage\.setItem\('nayanet_agreement_done'/g) || []).length === 2);
for (const [name, code] of [['portal', p]]) {
  let n = 0;
  for (const m of code.matchAll(/<script>([\s\S]*?)<\/script>/g)) { new Script(m[1], {filename: name + '-script-' + (++n) + '.js'}); }
  console.log('PASS all', n, 'inline portal scripts compile');
}
console.log('VERIFY-FIX1 DONE');
