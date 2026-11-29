// AGREEMENT MERGE-FIX verifier: re-fetch the STAGED r9 worker routes and
// re-check them against the lane files. Nothing on trust. Also re-fetches
// r7 /identity.html and r8 /agreement and confirms BOTH are UNCHANGED by
// this round (collision guards — r7/r8 workers are NOT touched, NOT deleted).
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = new URL('./', import.meta.url).pathname;
const BASE = 'https://portal-frontpage-fix-20261125-r9-staging.nayapower.workers.dev';
const R7 = 'https://portal-frontpage-fix-20261125-r7-staging.nayapower.workers.dev';
const R8 = 'https://portal-frontpage-fix-20261125-r8-staging.nayapower.workers.dev';
const get = async (base, p) => {
  const r = await fetch(base + p, {headers: {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}});
  if (!r.ok) throw new Error(base + p + ' HTTP ' + r.status);
  return Buffer.from(await r.arrayBuffer());
};
const assert = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) process.exitCode = 1; };
const stagedAgr = await get(BASE, '/agreement');
const laneAgr = readFileSync(LANE + 'agreement-merge-fix.html');
assert('staged r9 /agreement == lane agreement (bytes + sha)', stagedAgr.equals(laneAgr));
console.log('/agreement', stagedAgr.length, 'B sha256', sha(stagedAgr));
const stagedIdent = await get(BASE, '/identity.html');
const laneIdent = readFileSync(LANE + 'identity.html');
assert('staged r9 /identity.html == lane identity.html (bytes + sha)', stagedIdent.equals(laneIdent));
console.log('/identity.html', stagedIdent.length, 'B sha256', sha(stagedIdent));
const stagedPortal = await get(BASE, '/');
assert('staged r9 / == lane portal.html (bytes + sha)', stagedPortal.equals(readFileSync(LANE + 'portal.html')));
console.log('/', stagedPortal.length, 'B sha256', sha(stagedPortal));
const stagedSw = await get(BASE, '/sw.js');
assert('staged r9 sw.js == lane sw.js', stagedSw.equals(readFileSync(LANE + 'sw.js')));
const a = stagedAgr.toString('utf8');
assert('FIX4 markers in staged bytes', a.includes('FIX4 — AGREEMENT MERGE FIX') && a.includes('#screen-cover .orb-wrap.jewel::before{display:none}'));
assert('FIX3 markers in staged bytes (kept)', a.includes('.stage{height:calc(100dvh - var(--bw) - 14px - 49px)}') && a.includes('#screen-cover .ticker.scroll .tick-track{animation-play-state:running}'));
assert('squish rules absent from staged bytes', !a.includes('#screen-cover .pm-facade{position:static') && !a.includes('#screen-cover .pm-poster{object-fit:contain') && !a.includes('#screen-cover .pm-art-frame{max-height:120px}') && !a.includes('#screen-cover .pm-art-frame{max-height:260px}'));
assert('bridge strings absent from staged bytes', !a.includes("Welcome. Let's begin with trust") && !a.includes('Begin the visual story') && !a.includes('Read the agreement'));
assert('video page present in staged bytes', a.includes('PROMAX PLAYER') && a.includes('Watch Naya') && a.includes('the actual recording') && a.includes('4:18'));
assert('footer ONE agreement link + 12 hidden in staged bytes', a.includes('>agreement</button>') && (a.match(/data-legal-open="/g) || []).length === 12);
assert('staged /agreement is the FIX4 bytes (23411594 B sha 79fb1b89...)', stagedAgr.length === 23411594 && sha(stagedAgr) === '79fb1b893ca148d1a108b8647233def31c7ecc2987606c8688b64a49140a49b6');
// Collision guards: r7 + r8 must be exactly as before this round
const r7Ident = await get(R7, '/identity.html');
assert('COLLISION GUARD: r7 /identity.html UNCHANGED (613267 B sha 630b667b...)', r7Ident.length === 613267 && sha(r7Ident) === '630b667bbc28880322af9bc7cc8ec8e3df2dc3badeff6a6a8c472796a0f46907');
console.log('r7 /identity.html', r7Ident.length, 'B sha256', sha(r7Ident));
const r7Agr = await get(R7, '/agreement');
assert('COLLISION GUARD: r7 /agreement UNCHANGED (22941242 B sha 1e154f5a...)', r7Agr.length === 22941242 && sha(r7Agr) === '1e154f5a3a35c7070854fbac117a5cfd5031eb4b29b538d3346f1208788103e7');
const r8Agr = await get(R8, '/agreement');
assert('COLLISION GUARD: r8 /agreement UNCHANGED (22942707 B sha 1d542777...)', r8Agr.length === 22942707 && sha(r8Agr) === '1d542777c1379f77d6636577a2d3c84ceabba795a853b97a8209d7d72735fe1d');
console.log('VERIFY DONE');
