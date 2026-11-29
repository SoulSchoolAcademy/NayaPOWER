// AGREEMENT BRIDGE-REMOVAL verifier: re-fetch the STAGED r8 worker routes
// and re-check them against the lane files. Nothing on trust. Also
// re-fetches r7 /identity.html and confirms fix7's staged bytes are
// UNCHANGED by this round (collision guard).
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = new URL('./', import.meta.url).pathname;
const BASE = 'https://portal-frontpage-fix-20261125-r8-staging.nayapower.workers.dev';
const R7 = 'https://portal-frontpage-fix-20261125-r7-staging.nayapower.workers.dev';
const get = async (base, p) => {
  const r = await fetch(base + p, {headers: {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}});
  if (!r.ok) throw new Error(base + p + ' HTTP ' + r.status);
  return Buffer.from(await r.arrayBuffer());
};
const assert = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) process.exitCode = 1; };
const stagedAgr = await get(BASE, '/agreement');
const laneAgr = readFileSync(LANE + 'agreement-bridge-removal.html');
assert('staged r8 /agreement == lane agreement (bytes + sha)', stagedAgr.equals(laneAgr));
console.log('/agreement', stagedAgr.length, 'B sha256', sha(stagedAgr));
const stagedIdent = await get(BASE, '/identity.html');
const laneIdent = readFileSync(LANE + 'identity.html');
assert('staged r8 /identity.html == lane identity.html (bytes + sha)', stagedIdent.equals(laneIdent));
console.log('/identity.html', stagedIdent.length, 'B sha256', sha(stagedIdent));
const stagedPortal = await get(BASE, '/');
assert('staged r8 / == lane portal.html (bytes + sha)', stagedPortal.equals(readFileSync(LANE + 'portal.html')));
console.log('/', stagedPortal.length, 'B sha256', sha(stagedPortal));
const stagedSw = await get(BASE, '/sw.js');
assert('staged r8 sw.js == lane sw.js', stagedSw.equals(readFileSync(LANE + 'sw.js')));
const a = stagedAgr.toString('utf8');
assert('FIX3 markers in staged bytes', a.includes('.stage{height:calc(100dvh - var(--bw) - 14px - 49px)}') && a.includes('.legalbar{margin:0 var(--bw) 8px;padding:4px 10px 6px}') && a.includes('#screen-cover .ticker.scroll .tick-track{animation-play-state:running}'));
assert('bridge strings absent from staged bytes', !a.includes("Welcome. Let's begin with trust") && !a.includes('Begin the visual story') && !a.includes('Read the agreement'));
assert('video page present in staged bytes', a.includes('PROMAX PLAYER') && a.includes('Watch Naya') && a.includes('the actual recording') && a.includes('4:18'));
assert('footer ONE agreement link + 12 hidden in staged bytes', a.includes('>agreement</button>') && (a.match(/data-legal-open="/g) || []).length === 12);
assert('staged /agreement is the FIX3 bytes (22942707 B sha 1d542777...)', stagedAgr.length === 22942707 && sha(stagedAgr) === '1d542777c1379f77d6636577a2d3c84ceabba795a853b97a8209d7d72735fe1d');
// Collision guard: r7 identity must be the bytes fix7 staged (3ca0ed6a...)
const r7Ident = await get(R7, '/identity.html');
assert('COLLISION GUARD: r7 /identity.html UNCHANGED (613265 B sha 3ca0ed6a...)', r7Ident.length === 613265 && sha(r7Ident) === '3ca0ed6aa94a44f13036c612f625ba6e910dfe47508d6955ba482fea5b2ef6fa');
console.log('r7 /identity.html', r7Ident.length, 'B sha256', sha(r7Ident));
console.log('VERIFY DONE');
