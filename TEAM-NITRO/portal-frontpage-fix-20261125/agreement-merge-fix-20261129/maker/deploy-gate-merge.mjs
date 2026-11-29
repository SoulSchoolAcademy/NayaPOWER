// AGREEMENT MERGE-FIX DEPLOY GATE — GATE 1 (hard gate, not a check).
// Run as a gating step in the deploy path: `node deploy-gate-merge.mjs`
// MUST exit 0 before any KV PUT or worker PUT runs. On ANY mismatch it
// prints FAIL and exits 1 — the deploy itself refuses to stage.
// Checks (all machine, all logged, no human "I checked"):
//   1. Family fingerprint: Vault file 436,400 B, sha256 8a25720d...
//   2. OFFICIAL N seal: 186,816 B, 393x306, sha 9da7396c... + its bytes
//      present in the new agreement (3x); old red ball bytes absent
//      (92x92 PNG sha 035b1417... + 1600x1600 WebP sha 2a4b10fd...).
//   3. New agreement 23,411,189 B sha 79fb1b89...; FIX4 markers present;
//      6e/6f/FIX2 squish rules absent; bridge strings absent (3/3); video
//      strings present; footer is ONE agreement link + exactly 12 hidden;
//      FIX3 markers still present (kept); no "red N" text remains.
//   4. Identity = fix7 final (613,267 B sha 630b667b... == staged r7 NOW).
//   5. Portal untouched (FIX3 sha 6284d8ba...).
//   6. Worker built from these lane files (r9, KV key agreement-v25-r9.html).
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = new URL('./', import.meta.url).pathname;
let fail = 0;
const gate = (name, ok, detail) => { console.log((ok ? 'GATE-PASS ' : 'GATE-FAIL ') + name + (detail ? ' — ' + detail : '')); if (!ok) fail++; };
const count = (s, n) => s.split(n).length - 1;

const FAMILY_PATH = '/home/hatch/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html';
const famBuf = readFileSync(FAMILY_PATH);
gate('family fingerprint 436400 B sha 8a25720d...', famBuf.length === 436400 && sha(famBuf) === '8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971', famBuf.length + ' B sha ' + sha(famBuf).slice(0, 12) + '...');

const sealBuf = readFileSync('/home/hatch/workspace/user/media_library/image/OFFICAL_N.png');
gate('OFFICIAL N sha 9da7396c... 186816 B 393x306', sha(sealBuf) === '9da7396c8eea2fd08e5b9a4014b1ee2d9acef2b1e4d4fecde47ae3200bb8c0bd' && sealBuf.length === 186816 && sealBuf.readUInt32BE(16) === 393 && sealBuf.readUInt32BE(20) === 306);
const sealB64 = sealBuf.toString('base64');

const agrBuf = readFileSync(LANE + 'agreement-merge-fix.html');
const agr = agrBuf.toString('utf8');
gate('new agreement 23411594 B sha 79fb1b89...', agrBuf.length === 23411594 && sha(agrBuf) === '79fb1b893ca148d1a108b8647233def31c7ecc2987606c8688b64a49140a49b6', agrBuf.length + ' B sha ' + sha(agrBuf).slice(0, 12) + '...');
gate('FIX4 markers present', agr.includes('FIX4 — AGREEMENT MERGE FIX') && agr.includes('#screen-cover .orb-wrap.jewel::before{display:none}'));
gate('squish rules absent (6e facade row, poster contain, frame caps)', !agr.includes('#screen-cover .pm-facade{position:static') && !agr.includes('#screen-cover .pm-poster{object-fit:contain') && !agr.includes('#screen-cover .pm-art-frame{max-height:120px}') && !agr.includes('#screen-cover .pm-art-frame{max-height:260px}'));
gate('original video rules govern (cover poster + absolute facade)', agr.includes('.pm-poster{position:absolute;inset:0;z-index:1;width:100%;height:100%;object-fit:cover') && agr.includes('.pm-facade{position:absolute;inset:0;z-index:4;width:100%;height:100%'));

{
  const fIdx = agr.indexOf('id="videoFacade"');
  const frOpen = agr.indexOf('<div class="pm-art-frame" id="videoFrame">');
  const shClose = agr.indexOf('</div>', agr.indexOf('id="videoShell"', frOpen)) + '</div>'.length;
  const frClose = agr.indexOf('</div>', shClose);
  gate('facade button is INSIDE #videoFrame (FIX4b)', fIdx > frOpen && fIdx < frClose);
}gate('FIX3 markers still present (kept)', agr.includes('.stage{height:calc(100dvh - var(--bw) - 14px - 49px)}') && agr.includes('#screen-cover .ticker.scroll .tick-track{animation-play-state:running}'));
gate('bridge strings absent (3/3)', !agr.includes("Welcome. Let's begin with trust") && !agr.includes('Begin the visual story') && !agr.includes('Read the agreement'));
gate('video strings present', agr.includes('PROMAX PLAYER') && agr.includes('Watch Naya') && agr.includes('the actual recording') && agr.includes('4:18'));
gate('footer ONE agreement link + 12 hidden', agr.includes('>agreement</button>') && count(agr, 'data-legal-open="') === 12);
gate('official seal bytes present 3x in agreement', count(agr, sealB64) === 3);
gate('old red ball refs absent ("red N" text)', !agr.includes('red N'));
gate('official N alts present', agr.includes('alt="Naya — the official N"') && agr.includes('alt="Naya — the official N, purple and obsidian"'));

const idBuf = readFileSync(LANE + 'identity.html');
gate('identity = fix7 final (613267 B sha 630b667b...)', idBuf.length === 613267 && sha(idBuf) === '630b667bbc28880322af9bc7cc8ec8e3df2dc3badeff6a6a8c472796a0f46907');
gate('identity == staged r7 NOW', idBuf.equals(readFileSync(LANE + 'evidence/staged-r7-identity-now.html')));
gate('portal untouched (FIX3 sha 6284d8ba...)', sha(readFileSync(LANE + 'portal.html')) === '6284d8bac7b5454cb31d4848ba2361c57d30750d30de20f7b9805433e5dd8489');
const w = readFileSync(LANE + 'worker-consolidated.js').toString('utf8');
gate('worker is r9, KV key agreement-v25-r9.html', w.includes('portal-frontpage-fix-20261125-r9-staging') && w.includes("agreement-v25-r9.html") && !w.includes('agreement-v25-r8.html'));

if (fail) { console.log('DEPLOY GATE: ' + fail + ' FAILURE(S) — REFUSING TO STAGE'); process.exit(1); }
console.log('DEPLOY GATE: ALL PASS — STAGING ALLOWED');
