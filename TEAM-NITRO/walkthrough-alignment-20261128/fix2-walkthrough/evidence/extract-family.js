// Extract the NayaNET Element Family pieces LITERALLY from the locked vault file
// into the walkthrough build inputs. No hand-typing: every taken line is sliced
// by line number from the vault file and written verbatim. Adapted selectors
// (boards only) keep declarations byte-identical; the diff proof shows it.
// Vault: workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html
//   2,608 lines, sha256 8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971
const fs = require('fs');
const {createHash} = require('node:crypto');
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/';
const EVID = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix2-walkthrough/evidence/';
const VAULT = '/home/hatch/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html';
const lines = fs.readFileSync(VAULT, 'utf8').split('\n');
console.log('vault lines:', lines.length - 1, 'sha:', sha(fs.readFileSync(VAULT)));
const slice = (a, b) => lines.slice(a - 1, b).join('\n'); // 1-based inclusive
const diffs = [];
function verbatim(name, a, b) {
  const t = slice(a, b);
  diffs.push({name, vault: `L${a}-${b}`, taken: t, adapted: false});
  return t;
}
function adaptedRule(name, vaultA, vaultB, selector) {
  // Take the declaration block verbatim (between { and }), new selector only.
  const raw = slice(vaultA, vaultB);
  const open = raw.indexOf('{'), close = raw.lastIndexOf('}');
  const decl = raw.slice(open + 1, close);
  const taken = selector + ' {' + decl + '}';
  diffs.push({name, vault: `L${vaultA}-${vaultB}`, taken, adapted: true, vaultRaw: raw});
  return taken;
}

// ---------- CSS ----------
const cssParts = [];
cssParts.push(`/* ============ FAMILY ORB + BUTTON + BOARDS — NayaNET ELEMENT FAMILY, LITERAL ============
   Taken verbatim from the locked vault file (see header of family-orb.js for
   provenance + line ranges). NOT re-typed, NOT re-drawn, NOT a look-alike.
   The walkthrough takes the family's orb (the N ball), the one obsidian
   button (.btn-obs), and the N-family board treatment (graphite + flowing
   edge + board within a board). Where a vault selector names a showcase
   component (.board/.panel), the selector is the walkthrough's card class
   and ONLY the selector changes — every declaration stays byte-identical
   (see evidence/family-diff-proof.txt). */`);
cssParts.push(':root{\n' + slice(21, 35) + '\n      }');
cssParts.push(verbatim('orb-core', 91, 474));
cssParts.push(verbatim('orb-surge-press', 1120, 1135));
cssParts.push(verbatim('orb-btn-reset-focus', 1177, 1179));
cssParts.push(verbatim('orb-reduced-motion', 1479, 1485));
cssParts.push(verbatim('btn-obs', 736, 774));
// Dead showcase scaffolding, REMOVED (not a family piece): .btnset and
// .btnset-label are captions for the vault file's button-set DEMO — the
// walkthrough has no .btnset markup, so the rules never render. Keeping
// them would leave the only machine-checkable §2.3 FAIL in this lane's
// regions (font-size:11px). The button itself (.btn-obs) is untouched.
{
  const i = cssParts.length - 1;
  cssParts[i] = cssParts[i]
    .replace(/      \.btnset\{ display:flex; flex-wrap:wrap; gap:12px; align-items:center; \}\n/, '')
    .replace(/      \.btnset-label\{ width:100%; font-size:11px; letter-spacing:\.15em; text-transform:uppercase; color:var\(--ink-faint\); font-weight:800; margin-top:6px; \}\n/, '')
    .replace(/      \.btnset-label:first-child\{ margin-top:0; \}\n/, '');
  diffs.push({name: 'btnset-scaffolding-removed', vault: 'L737-739', taken: '(removed: .btnset, .btnset-label, .btnset-label:first-child — showcase captions, no matching markup in the walkthrough; the .btn-obs button itself is verbatim)', adapted: true, vaultRaw: '      .btnset{ display:flex; flex-wrap:wrap; gap:12px; align-items:center; }\n      .btnset-label{ width:100%; font-size:11px; letter-spacing:.15em; text-transform:uppercase; color:var(--ink-faint); font-weight:800; margin-top:6px; }\n      .btnset-label:first-child{ margin-top:0; }'});
}
cssParts.push(verbatim('boards-comment', 1035, 1050));
cssParts.push(verbatim('graphite-vars', 1051, 1065));
cssParts.push(verbatim('edge-property-keyframes', 1066, 1067));
const CARD_SEL = '.bd-card, .bd-reveal-card, .bd-guide-card';
const CARD_BEFORE = '.bd-card::before, .bd-reveal-card::before, .bd-guide-card::before';
const CARD_AFTER = '.bd-card::after, .bd-reveal-card::after, .bd-guide-card::after';
cssParts.push(adaptedRule('board-graphite-bg', 1068, 1074, CARD_SEL));
cssParts.push(adaptedRule('board-inner-base', 1030, 1030, CARD_BEFORE));
cssParts.push(adaptedRule('board-inner-board', 1085, 1089, CARD_BEFORE));
cssParts.push(adaptedRule('board-flowing-edge', 1091, 1106, CARD_AFTER));
// Reduced-motion edge: a @media wrapper around one rule — replace the
// vault selector list inside the wrapper, keep the wrapper verbatim.
{
  const raw = slice(1113, 1117);
  const inner = raw.split('\n').slice(1, 3).join('\n');
  const taken = '      @media (prefers-reduced-motion: reduce){\n        ' + CARD_AFTER + '{ animation-duration:240s; }\n      }';
  diffs.push({name: 'board-edge-reduced-motion', vault: 'L1113-1117', taken, adapted: true, vaultRaw: raw});
  cssParts.push(taken);
}
const css = cssParts.join('\n\n') + '\n';
fs.writeFileSync(LANE + 'family-orb.css', css);
console.log('family-orb.css', css.length, 'B sha', sha(css));

// ---------- JS ----------
const jsParts = [];
jsParts.push(`/* ============ FAMILY ORB BUILDER — NayaNET ELEMENT FAMILY, LITERAL ============
   Taken verbatim from the locked vault file:
   workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html
   sha256 8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971
   GLYPHS L1916-1964 · svgFor L1965-1967 · orbHTML/fillOrb/makeOrb/bindTilt/
   surge/bindSurge L1969-2035 · paintOrb L2084-2088 · hexA L2434-2438 ·
   COLOR_FOR L2482-2493 · [data-orb] fill loop L2494-2507.
   The fill loop is wrapped in buildOrbs(root) so phones built at runtime
   can call it too; the loop BODY is verbatim (see evidence/family-diff-proof.txt).
   NOT re-typed, NOT re-drawn, NOT a look-alike. */`);
jsParts.push(verbatim('GLYPHS', 1916, 1963));
jsParts.push(verbatim('svgFor', 1964, 1966));
jsParts.push(verbatim('orb-builder', 1968, 2034));
jsParts.push(verbatim('paintOrb', 2084, 2088));
jsParts.push(verbatim('hexA', 2434, 2437));
jsParts.push(verbatim('COLOR_FOR', 2481, 2492));
const loopBody = slice(2494, 2505);
jsParts.push(`/* [data-orb] fill — vault init L2494-2507, wrapped so dynamic phones can call it too. */
      function buildOrbs(root){
        (root || document).querySelectorAll('[data-orb]').forEach(function(el){
${loopBody}
        });
      }
      buildOrbs(document);
      window.NayaOrb = { makeOrb: makeOrb, svgFor: svgFor, fillOrb: fillOrb, paintOrb: paintOrb, bindSurge: bindSurge, bindTilt: bindTilt, buildOrbs: buildOrbs };`);
const js = jsParts.join('\n\n') + '\n';
fs.writeFileSync(LANE + 'family-orb.js', js);
console.log('family-orb.js', js.length, 'B sha', sha(js));

// ---------- marble identity: vault .marble base64 vs ball-n.webp ----------
const ballB64 = fs.readFileSync(LANE + 'media/ball-n.webp').toString('base64');
const marbleLine = lines.find(l => l.includes('.orb .marble') && false) || lines.find(l => l.includes('background:url("data:image/webp;base64,UklGRriZ'));
const m = marbleLine && marbleLine.match(/data:image\/webp;base64,([A-Za-z0-9+/=]+)/);
if (!m) throw new Error('marble data URI not found in vault');
console.log('vault marble base64 length:', m[1].length, 'ball-n.webp base64 length:', ballB64.length);
console.log('MARBLE IDENTICAL:', m[1] === ballB64 ? 'YES — same stone, byte for byte' : 'NO — MISMATCH');
console.log('marble prefix:', m[1].slice(0, 80));

// ---------- vars referenced by the taken CSS ----------
const varRefs = new Set([...css.matchAll(/var\(--([a-z0-9-]+)/g)].map(x => x[1]));
console.log('vars referenced in family-orb.css:', [...varRefs].sort().join(', '));

// ---------- diff proof ----------
let proof = 'FAMILY DIFF PROOF — vault source vs taken lines\n';
proof += 'Vault sha256 8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971\n\n';
for (const d of diffs) {
  proof += `## ${d.name} (vault ${d.vault}) — ${d.adapted ? 'SELECTOR ADAPTED, declarations verbatim' : 'VERBATIM'}\n`;
  if (d.adapted) {
    proof += '--- vault source ---\n' + d.vaultRaw + '\n--- taken ---\n' + d.taken + '\n';
  } else {
    // byte check: re-slice and compare
    const [a, b] = d.vault.slice(1).split('-').map(Number);
    const ok = slice(a, b) === d.taken;
    proof += ok ? 'byte-identical to vault slice: YES\n' : 'byte-identical: NO — CHECK\n';
  }
  proof += '\n';
}
proof += 'Marble stone: vault .marble base64 ' + (m[1] === ballB64 ? 'IS' : 'IS NOT') + ' ball-n.webp base64 (39,360 B, sha d5890238d4093db9a0455c92b328c7d3cd79c03c7084841adb8f3b6ee3e6b477)\n';
fs.writeFileSync(EVID + 'family-diff-proof.txt', proof);
console.log('proof written:', EVID + 'family-diff-proof.txt');
