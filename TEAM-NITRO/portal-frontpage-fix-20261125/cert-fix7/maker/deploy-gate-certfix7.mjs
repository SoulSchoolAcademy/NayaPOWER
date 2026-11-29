// CERT-FIX7 DEPLOY GATE — GATE 1 (hard gate, not a check).
// Run as a gating step in the deploy path: `node deploy-gate-certfix7.mjs`
// MUST exit 0 before any worker PUT runs. On ANY mismatch it prints FAIL
// and exits 1 — the deploy itself refuses to stage.
// Checks (all machine, all logged, no human "I checked"):
//   1. Family fingerprint: Vault file 436,400 B, sha256 8a25720d...
//   2. OFFICIAL N: png sha 9da7396c... and its bytes present in identity.html.
//   3. breatheGlow keyframes in identity.html byte-identical to the Vault's.
//   4. hub-aura construction harvested: declaration-level diff vs the Vault's
//      .hub-aura block; ONLY selector / size / gradient may differ.
//   5. D1/D2/D3 markers present in the lane identity.html (new closing line,
//      taken-state rules, aura span); old closing line absent.
//   6. Portal + agreement lane files byte-identical to FIX3 (untouched).
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = new URL('./', import.meta.url).pathname;
const count = (h, sub) => h.split(sub).length - 1;
let fail = 0;
const gate = (name, ok, detail) => { console.log((ok ? 'GATE-PASS ' : 'GATE-FAIL ') + name + (detail ? ' — ' + detail : '')); if (!ok) fail++; };

const FAMILY_PATH = '/home/hatch/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html';
const famBuf = readFileSync(FAMILY_PATH);
const FAMILY = famBuf.toString('utf8');
gate('family fingerprint 436400 B sha 8a25720d...', famBuf.length === 436400 && sha(famBuf) === '8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971', famBuf.length + ' B sha ' + sha(famBuf).slice(0, 12) + '...');

const idBuf = readFileSync(LANE + 'identity.html');
const id = idBuf.toString('utf8');
console.log('lane identity.html ' + idBuf.length + ' B sha256 ' + sha(idBuf));

const OFFICIAL_N = readFileSync('/home/hatch/workspace/user/media_library/image/OFFICAL_N.png');
gate('OFFICIAL N sha 9da7396c... + bytes in identity.html', sha(OFFICIAL_N) === '9da7396c8eea2fd08e5b9a4014b1ee2d9acef2b1e4d4fecde47ae3200bb8c0bd' && id.includes(OFFICIAL_N.toString('base64').slice(0, 48)));

const BREATHE = '@keyframes breatheGlow{ 0%,100%{ opacity:.32; } 50%{ opacity:.52; } }';
gate('breatheGlow keyframes byte-identical to Vault (exactly once each)', count(FAMILY, BREATHE) === 1 && count(id, BREATHE) === 1);

const hubAura = FAMILY.slice(FAMILY.indexOf('.hub-aura{'), FAMILY.indexOf('}', FAMILY.indexOf('filter:blur(14px)', FAMILY.indexOf('.hub-aura{'))) + 1);
const auraRule = id.slice(id.indexOf('.cert-seal-aura {'), id.indexOf('}', id.indexOf('.cert-seal-aura {')) + 1);
const decls = s => s.slice(s.indexOf('{') + 1, s.lastIndexOf('}')).split(';').map(x => x.trim()).filter(Boolean);
const allowed = d => d.startsWith('width:') || d.startsWith('height:') || d.startsWith('background:');
const famDecls = decls(hubAura), myDecls = decls(auraRule);
const famOnly = famDecls.filter(d => !myDecls.includes(d) && !allowed(d));
const myOnly = myDecls.filter(d => !famDecls.includes(d) && !allowed(d));
gate('hub-aura harvested (only selector/size/gradient differ)', auraRule.length > 0 && famOnly.length === 0 && myOnly.length === 0, 'Vault-only=' + JSON.stringify(famOnly) + ' fix7-only=' + JSON.stringify(myOnly));
gate('aura gradient royal purple, not white', auraRule.includes('rgba(142,36,170,.42)') && !auraRule.includes('rgba(255,255,255,.34)'));

gate('D1 new closing line present, old line absent', id.includes('Naya is a truly private, secure intelligence network \u2014 a collective intelligence network.') && !id.includes('This is a truly private, secure collective intelligence network.'));
gate('D2 taken-state rules present', id.includes('.cert-plaque:has(.alias-status[data-state="taken"]) .identity-face { display:flex; flex-direction:column; overflow-y:auto; }') && count(id, 'min-height:69px; }') === 2);
gate('D3 aura span present exactly once', count(id, '<span class="cert-seal-aura" aria-hidden="true"></span>') === 1);
gate('portal untouched (FIX3 sha 6284d8ba...)', sha(readFileSync(LANE + 'portal.html')) === '6284d8bac7b5454cb31d4848ba2361c57d30750d30de20f7b9805433e5dd8489');
gate('agreement untouched (FIX3 sha 1e154f5a...)', sha(readFileSync(LANE + 'agreement-certfix1.html')) === '1e154f5a3a35c7070854fbac117a5cfd5031eb4b29b538d3346f1208788103e7');

if (fail) { console.log('DEPLOY GATE: ' + fail + ' FAILURE(S) — REFUSING TO STAGE'); process.exit(1); }
console.log('DEPLOY GATE: ALL PASS — STAGING ALLOWED');
