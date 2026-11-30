// CERT-FIX9 DEPLOY GATE — GATE 1 (hard gate, not a check).
// Run as a gating step in the deploy path: `node deploy-gate-fix9.mjs`
// MUST exit 0 before any worker PUT runs. On ANY mismatch it prints FAIL
// and exits 1 — the deploy itself refuses to stage.
// Checks (all machine, all logged, no human "I checked"):
//   1. Official-set fingerprints: preview 367,183 B sha a3ddfeac…; lock
//      556,933 B sha ee06238a…; locked-20261128 436,400 B sha 8a25720d…
//      (all untouched — this gate only READS them).
//   2. Harvest: ORB_CSS + D5_CSS + the 3 nb-official n-letter rules +
//      rippleOut + breathe + orb-btn reset + fs-push + enter-btn, as
//      extracted from the preview, are byte-identical in identity.html.
//   3. Static orbs present: seal D5 N orb, info orb, enter orb (generated
//      by the harvested orbHTML, never retyped) + marble webp present.
//   4. FIX9 markers: "This is me" / fpThisIsMe / _tim / "Jump back in" /
//      returnJump / formatCertStamp / certDate / "Certificate of Smart
//      Identity" / logo-hero / seal-star all ZERO; no #ff1493 anywhere.
//   5. FIX9 content: new header 1×; "Enter NayaNET" 1×; privacy panel
//      present with Shawn's 2026-11-29 words; taken green message intact;
//      sysClock (top-right, the one date) intact; Nº line intact.
//   6. Portal byte-identical to FIX3 (6284d8ba…); agreement key unchanged
//      (r10 key, NOT re-PUT — this gate does not touch KV).
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = new URL('./', import.meta.url).pathname;
const count = (h, sub) => h.split(sub).length - 1;
let fail = 0;
const gate = (name, ok, detail) => { console.log((ok ? 'GATE-PASS ' : 'GATE-FAIL ') + name + (detail ? ' — ' + detail : '')); if (!ok) fail++; };

const PREVIEW = readFileSync('/home/hatch/workspace/team-nitro/official-n-icon-set/full-set-gauge-swap.html');
const LOCK = readFileSync('/home/hatch/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261129-Full-Set-GaugeSwap.html');
const LOCK28 = readFileSync('/home/hatch/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html');
gate('preview fingerprint 367183 B sha a3ddfeac…', PREVIEW.length === 367183 && sha(PREVIEW) === 'a3ddfeacb61624fa16ea73e97404a6070720401535d26227e8a187fc8e288c8b', PREVIEW.length + ' B');
gate('lock fingerprint 556933 B sha ee06238a…', LOCK.length === 556933 && sha(LOCK) === 'ee06238a14f0da3aca9e929972ebe62fcc57062e44dbcdd433846df88b09ac9f', LOCK.length + ' B');
gate('locked-20261128 fingerprint 436400 B sha 8a25720d…', LOCK28.length === 436400 && sha(LOCK28) === '8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971', LOCK28.length + ' B');

const P = PREVIEW.toString('utf8');
const idBuf = readFileSync(LANE + 'identity.html');
const id = idBuf.toString('utf8');
console.log('lane identity.html ' + idBuf.length + ' B sha256 ' + sha(idBuf));
gate('identity is the fix9 bytes (352919 B, sha e53ce926…)', idBuf.length === 352919 && sha(idBuf) === 'e53ce9268fc493a25698a948fac9229dc0d3b0ff0a5e5d0fbcff277c3c1e8d9c', idBuf.length + ' B');

// Harvest re-check: extract the same ranges from the preview and require them verbatim in identity.
function balanced(s, openIdx) { let d = 0; for (let i = openIdx; i < s.length; i++) { if (s[i] === '{') d++; else if (s[i] === '}') { d--; if (d === 0) return i + 1; } } throw new Error('unbalanced'); }
function ruleBlock(s, startMarker) { const i = s.indexOf(startMarker); const brace = s.indexOf('{', i); return s.slice(i, balanced(s, brace)); }
const orbStart = P.lastIndexOf('/*', P.indexOf('Every icon shares this builder'));
const orbEnd = P.indexOf('/* winged crown frame behind the hero */');
const ORB_CSS = P.slice(orbStart, orbEnd).replace(/\s+$/, '');
gate('ORB_CSS byte-identical in identity', id.includes(ORB_CSS), ORB_CSS.length + ' B');
const d5Start = P.indexOf('/* ==== OFFICIAL D5 deltas');
const D5_CSS = P.slice(d5Start, P.indexOf('</style>', d5Start)).replace(/\s+$/, '');
gate('D5_CSS byte-identical in identity', id.includes(D5_CSS), D5_CSS.length + ' B');
{
  const re = /\.orb\.nb-official \.n-letter\{/g; let m; let n = 0;
  while ((m = re.exec(P)) !== null) { const brace = P.indexOf('{', m.index); const rule = P.slice(m.index, balanced(P, brace)); if (id.includes(rule)) n++; }
  gate('3 nb-official n-letter rules byte-identical in identity', n === 3, n + '/3');
}
for (const [nm, block] of [['rippleOut', ruleBlock(P, '@keyframes rippleOut')], ['breathe', ruleBlock(P, '@keyframes breathe{')], ['orb-btn reset', ruleBlock(P, 'button.orb, .orb-btn{')], ['fs-push', ruleBlock(P, '.fs-push{')], ['enter-btn', ruleBlock(P, '.enter-btn{')]]) {
  gate(nm + ' byte-identical in identity', id.includes(block), block.length + ' B');
}
gate('seal D5 N orb present (static, harvested orbHTML)', id.includes('id="certSealOrb"') && id.includes('<span class="n-letter">N</span>') && id.includes('<span class="cast">'));
gate('info orb present (info glyph path)', id.includes('M12 11.2V16'));
gate('enter orb present (enter glyph path)', id.includes('M4 12h12.5M12.5 6l6 6-6 6'));
gate('orb marble webp present', id.includes('data:image/webp;base64,UklGRriZAABXRUJQVlA4IKyZAABwCQKdASoAAgACPj0ci0QiIaET+l1QIAPEtLd3Q3pf8CvAP0A/gGpjdw3nvvTi6/OkXjNdd5s9lb1Cf2TeU'));
gate('no pink-9 anywhere (#ff1493 0 hits)', count(id, '#ff1493') === 0);
for (const s of ['This is me', 'fpThisIsMe', '_tim', 'Jump back in', 'returnJump', 'formatCertStamp', 'certDate', 'Certificate of Smart Identity', 'logo-hero', 'seal-star']) {
  gate(`FIX9 identity: "${s}" 0 hits`, count(id, s) === 0, count(id, s) + ' hits');
}
gate('FIX9 header 1×', count(id, 'CERTIFICATE OF THE COLLECTIVE AGREEMENT') === 1);
gate('FIX9 ENTER label 1×', count(id, 'Enter NayaNET') === 1);
gate('FIX9 ENTER green edge (inline --accent + override)', id.includes('id="enterBtn"') && id.includes('--accent:#2fe89e') && id.includes('#enterBtn.armed, #enterBtn.dim'));
gate('FIX9 privacy panel present, Shawn 2026-11-29 words', id.includes('Claim your smart name &mdash; one person, one route, forever.') && id.includes('public by choice, shared by consent') && id.includes('We don&rsquo;t sell your data'));
gate('FIX9 taken green message intact', count(id, 'That alias is already claimed on another device. Pick a different alias to continue.') === 1);
gate('KEEP: sysClock top-right intact (the one date)', id.includes('sysClock') && id.includes('id="sysClock"'));
gate('KEEP: Nº line intact', id.includes('Certificate Nº'));
gate('KEEP: no winged crown emblem (no .hero-frame class / rule)', count(id, 'class="hero-frame"') === 0 && count(id, '.hero-frame{') === 0 && count(id, 'hero-frame{') === 0);
gate('KEEP: install modal re-pointed at brand-mark', id.includes("document.querySelector('.brand-mark')") && count(id, "querySelector('.logo-hero')") === 0);

const portalBuf = readFileSync(LANE + 'portal.html');
gate('portal byte-identical to FIX3 (6284d8ba…)', sha(portalBuf) === '6284d8bac7b5454cb31d4848ba2361c57d30750d30de20f7b9805433e5dd8489', portalBuf.length + ' B');
const swBuf = readFileSync(LANE + 'sw.js');
gate('sw.js byte-identical to fix8 (abac2ab5…)', sha(swBuf) === 'abac2ab507fc162788d9bdcd60f895049222e125d1445a4870be71342625d6a3', swBuf.length + ' B');

console.log(fail === 0 ? 'DEPLOY GATE FIX9: ALL PASS' : `DEPLOY GATE FIX9: ${fail} FAIL(S) — DO NOT STAGE`);
process.exit(fail === 0 ? 0 : 1);
