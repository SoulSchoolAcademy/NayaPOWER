// CERT-FIX8 DEPLOY GATE — GATE 1 (hard gate, not a check).
// Run as a gating step in the deploy path: `node deploy-gate-fix8.mjs`
// MUST exit 0 before any worker PUT runs. On ANY mismatch it prints FAIL
// and exits 1 — the deploy itself refuses to stage.
// Checks (all machine, all logged, no human "I checked"):
//   1. Family fingerprint: Vault file 436,400 B, sha256 8a25720d...
//   2. OFFICIAL N: png sha 9da7396c... and its bytes present in identity.html.
//   3. breatheGlow keyframes in identity.html byte-identical to the Vault's.
//   4. hub-aura construction harvested (fix7 D3, carried).
//   5. FIX8 identity markers: "This is me" / "This-is-me" / fpThisIsMe /
//      _tim / "Jump back in" / "my name" all ZERO; retry button intact;
//      taken green message intact; D1 line + aura + sizing rules intact.
//   6. FIX8 agreement markers: phone-frame div + CSS present, mobile-only,
//      royal frame intact, bridge strings absent, video strings present.
//   7. Portal byte-identical to FIX3 (untouched); agreement base is live r9.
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
gate('hub-aura harvested (only selector/size/gradient differ)', auraRule.length > 0 && famOnly.length === 0 && myOnly.length === 0, 'Vault-only=' + JSON.stringify(famOnly) + ' fix8-only=' + JSON.stringify(myOnly));
gate('aura gradient royal purple, not white', auraRule.includes('rgba(142,36,170,.42)') && !auraRule.includes('rgba(255,255,255,.34)'));

gate('FIX8 identity: "This is me" 0 hits', count(id, 'This is me') === 0);
gate('FIX8 identity: "This-is-me" 0 hits', count(id, 'This-is-me') === 0);
gate('FIX8 identity: fpThisIsMe 0 hits', count(id, 'fpThisIsMe') === 0);
gate('FIX8 identity: _tim 0 hits', count(id, '_tim') === 0);
gate('FIX8 identity: "Jump back in" 0 hits', count(id, 'Jump back in') === 0);
gate('FIX8 identity: "my name" 0 hits', count(id, 'my name') === 0);
gate('FIX8 identity: retry button intact (fpClaimRetry + Try again)', count(id, 'fpClaimRetry') === 1 && count(id, 'Try again') === 1);
gate('FIX8 identity: taken green message intact', count(id, 'That alias is already claimed on another device. Pick a different alias to continue.') === 1 && id.includes("note.classList.add('fp-taken-green');"));
gate('FIX8 identity: D1 line + aura + sizing intact', id.includes('Naya is a truly private, secure intelligence network') && count(id, '<span class="cert-seal-aura" aria-hidden="true"></span>') === 1 && id.includes('.identity-pro-card { width: min(430px, 100%); border-radius: 28px; }'));

const agBuf = readFileSync(LANE + 'agreement-fix8.html');
const ag = agBuf.toString('utf8');
console.log('lane agreement-fix8.html ' + agBuf.length + ' B sha256 ' + sha(agBuf));
gate('FIX8 agreement: phone-frame div present exactly once', count(ag, '<div class="phone-frame" aria-hidden="true"></div>') === 1);
gate('FIX8 agreement: phone-frame CSS block present exactly once', count(ag, 'CERT-FIX8 — PHONE FRAME (2026-11-29)') === 1);
gate('FIX8 agreement: bezel board black 6px, 28px radius, chrome rim, pointer-events:none', ag.includes('border:6px solid #050607;border-radius:28px;box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.45)') && ag.includes('pointer-events:none;display:none;border:6px solid #050607'));
gate('FIX8 agreement: mobile-only (media 640px), royal frame shifts in 6px', ag.includes('@media(max-width:640px){\n    .phone-frame{display:block}\n    .royal-frame{inset:6px}'));
gate('FIX8 agreement: royal frame + stage + footer intact', count(ag, '<div class="royal-frame"') === 1 && ag.includes('.stage{margin:var(--bw) var(--bw) 14px;') && ag.includes('PROMAX PLAYER') && ag.includes("LET'S GO"));
gate('FIX8 agreement: bridge strings absent', count(ag, "Welcome. Let's begin with trust") === 0 && count(ag, 'Begin the visual story') === 0);
gate('FIX8 agreement: base is live r9 (23410606 B sha 4b42ae69...)', sha(readFileSync(LANE + 'agreement-base.html')) === '4b42ae69fe5e895a5d932607661ce4d786e4ef490f467c48af7e1d385451b2d9');
gate('portal untouched (FIX3 sha 6284d8ba...)', sha(readFileSync(LANE + 'portal.html')) === '6284d8bac7b5454cb31d4848ba2361c57d30750d30de20f7b9805433e5dd8489');

if (fail) { console.log('DEPLOY GATE: ' + fail + ' FAILURE(S) — REFUSING TO STAGE'); process.exit(1); }
console.log('DEPLOY GATE: ALL PASS — STAGING ALLOWED');
