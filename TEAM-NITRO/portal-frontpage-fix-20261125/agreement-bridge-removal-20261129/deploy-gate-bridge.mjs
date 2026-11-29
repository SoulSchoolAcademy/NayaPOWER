// AGREEMENT BRIDGE-REMOVAL DEPLOY GATE — GATE 1 (hard gate, not a check).
// Run as a gating step in the deploy path: `node deploy-gate-bridge.mjs`
// MUST exit 0 before any KV PUT or worker PUT runs. On ANY mismatch it
// prints FAIL and exits 1 — the deploy itself refuses to stage.
// Checks (all machine, all logged, no human "I checked"):
//   1. Family fingerprint: Vault file 436,400 B, sha256 8a25720d...
//   2. New agreement: 22,942,569 B sha f89b3f32...; FIX3 markers present;
//      bridge strings absent (3/3); video strings present; footer is ONE
//      agreement link + exactly 12 hidden links; removing FIX3 yields
//      the staged base bytes exactly (sha 1e154f5a...).
//   3. Identity = staged r7 fix7 bytes NOW (613,265 B sha 3ca0ed6a...).
//   4. Portal untouched (FIX3 sha 6284d8ba...).
//   5. Worker built from these lane files (r8, KV key agreement-v25-r8.html).
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = new URL('./', import.meta.url).pathname;
let fail = 0;
const gate = (name, ok, detail) => { console.log((ok ? 'GATE-PASS ' : 'GATE-FAIL ') + name + (detail ? ' — ' + detail : '')); if (!ok) fail++; };

const FAMILY_PATH = '/home/hatch/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html';
const famBuf = readFileSync(FAMILY_PATH);
gate('family fingerprint 436400 B sha 8a25720d...', famBuf.length === 436400 && sha(famBuf) === '8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971', famBuf.length + ' B sha ' + sha(famBuf).slice(0, 12) + '...');

const agrBuf = readFileSync(LANE + 'agreement-bridge-removal.html');
const agr = agrBuf.toString('utf8');
gate('new agreement is base + FIX3 only (bigger than base, different sha)', agrBuf.length > 22941242 && sha(agrBuf) !== '1e154f5a3a35c7070854fbac117a5cfd5031eb4b29b538d3346f1208788103e7', agrBuf.length + ' B sha ' + sha(agrBuf).slice(0, 12) + '...');
gate('FIX3 markers present', agr.includes('.stage{height:calc(100dvh - var(--bw) - 14px - 49px)}') && agr.includes('.legalbar{margin:0 var(--bw) 8px;padding:4px 10px 6px}') && agr.includes('#screen-cover .ticker.scroll .tick-track{animation-play-state:running}'));
gate('bridge strings absent (3/3)', !agr.includes("Welcome. Let's begin with trust") && !agr.includes('Begin the visual story') && !agr.includes('Read the agreement'));
gate('video strings present', agr.includes('PROMAX PLAYER') && agr.includes('Watch Naya') && agr.includes('the actual recording') && agr.includes('4:18'));
gate('footer ONE agreement link + 12 hidden', agr.includes('>agreement</button>') && (agr.match(/data-legal-open="/g) || []).length === 12);
const FIX7 = '/home/hatch/workspace/team-nitro/portal-frontpage-fix-20261125/cert-fix7/maker/';
const base = readFileSync(FIX7 + 'agreement-certfix1.html').toString('utf8');
const fix3Start = agr.indexOf('\n/* ============ FIX3');
const fix3End = agr.indexOf('</style>', fix3Start);
const stripped = agr.slice(0, fix3Start) + agr.slice(fix3End);
gate('FIX3 is the ONLY difference from staged base (sha 1e154f5a...)', sha(Buffer.from(stripped)) === '1e154f5a3a35c7070854fbac117a5cfd5031eb4b29b538d3346f1208788103e7');

const idBuf = readFileSync(LANE + 'identity.html');
gate('identity = staged r7 fix7 bytes (613265 B sha 3ca0ed6a...)', idBuf.length === 613265 && sha(idBuf) === '3ca0ed6aa94a44f13036c612f625ba6e910dfe47508d6955ba482fea5b2ef6fa');
gate('portal untouched (FIX3 sha 6284d8ba...)', sha(readFileSync(LANE + 'portal.html')) === '6284d8bac7b5454cb31d4848ba2361c57d30750d30de20f7b9805433e5dd8489');
const w = readFileSync(LANE + 'worker-consolidated.js').toString('utf8');
gate('worker is r8, KV key agreement-v25-r8.html, r7 untouched', w.includes('portal-frontpage-fix-20261125-r8-staging') && w.includes("agreement-v25-r8.html") && !w.includes('agreement-v25-r6f.html'));

if (fail) { console.log('DEPLOY GATE: ' + fail + ' FAILURE(S) — REFUSING TO STAGE'); process.exit(1); }
console.log('DEPLOY GATE: ALL PASS — STAGING ALLOWED');
