// CERT-FIX7 maker build — THREE items on the FIX6 build. Staged only.
// Base: FIX6 staged bytes (branch portal-frontpage-fix-20261125-r6,
// HEAD 2d532978297d89e892adf3e882f70f599e530bf7): identity 609,245 B
// sha 30dfeafec9967cb6301bb6250a2a68954396a7359677774d396dd20b2d838851.
// Portal + agreement UNTOUCHED (re-embedded byte-identical in the worker;
// KV agreement not re-PUT). Staged at a NEW worker (gate 3): the fix6
// worker is deleted after the new one verifies.
//
// D1 — I-panel closing line: "This is a truly private, secure collective
//   intelligence network." -> "Naya is a truly private, secure intelligence
//   network — a collective intelligence network." (Shawn verbatim, twice.)
// D2 — POST-ENTER TAKEN-ALIAS STATE BREAKS THE LAYOUT (measured on the
//   fix6 checker screenshots + diagnostic probe on staged fix6 bytes):
//   sealWrap 10px above plaque top (phone) / 40px (desk); status overlapped
//   the input by 15px (phone) / 2px (desk); Enter squashed 69->44 (phone) /
//   69->52 (desk); I touching Enter's bottom edge (-1px phone / 0 desk).
//   Root cause: the face grid 1fr/auto/1fr + align-items:center + min-height:0
//   zones + flex-shrink:1 foot children — when the taken stack exceeds the
//   face, rows collapse, head spills above the plaque top, foot spills up
//   over the input, flex items shrink. Fix uses the file's own FIX1 pattern
//   (face becomes a scrolling column, zones keep content height) scoped to
//   the taken state, plus auto-margin centering (collapses to 0 on overflow,
//   so it can never clip) and the fit trims (Enter back to full 69px, real
//   16px gap to the I) so it fits 844/900 with no scroll needed;
//   overflow-y:auto stays as the never-slice safety net.
//   D2b — the absolute echo name struck through the title in the flex
//   stack (316x37px overlap both widths): the name goes static in flow
//   between certifies and the input (the file's own is-certified pattern),
//   with fit trims (face padding 12/16, seal 64->56 phone only).
//   D2c — scrollIntoView({block:'center'}) in the taken + error branches
//   scrolled the face AND the plaque (overflow:hidden still scrolls),
//   moving the whole face up and slicing the seal (-17 phone / -26 desk):
//   both calls become {block:'nearest'} — no scroll when the note is
//   visible (it is, in the fitting stack), minimum scroll if it ever
//   sits below the fold. Same defect mechanism as D2; same round.
//   (D2b found by the checker re-probe; D2c found by the same re-probe's
//   face-geometry diagnosis. A stray */ in the D2b comment once closed
//   the FIX7 comment early and silently killed the whole block in the
//   browser — the build now asserts exactly one /* and one */ in it.)
// D3 — SOFT PURPLE GLOW BEHIND THE N (Shawn's words): a separate layer
//   behind the whole ball, soft not harsh, NOT a front glow. Harvested
//   from the locked family file — .hub-aura (glow behind the ball: own
//   layer, radial wash, blur(14px), breatheGlow 9s) + #heroOrb::before
//   (separate aura behind the whole ball, z -4) — same construction,
//   tinted royal purple #8e24aa per his word. The N itself is untouched
//   (img static, orbit 60s only). The breatheGlow keyframes are already
//   in this file, harvested verbatim — NOT redefined (gate 1 proves it).
//
// Family source only:
// ~/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html
// (436,400 B, sha 8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971)
// Shared defect list checked before starting:
// ~/workspace/team-nitro/SHARED-DEFECT-LIST.md — Universal U1–U10 + Certificate
// C1–C7 all apply; C4 already carries the corrected D1 line. Mail/Hub/Dashboard/
// Walkthrough/PI/Intel items do not touch this page.
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = new URL('./', import.meta.url).pathname;
const count = (h, sub) => h.split(sub).length - 1;
const assert = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) process.exitCode = 1; };
const noData = h => h.replace(/data:image\/[^"']+/g, 'DATAURI');
const countND = (h, sub) => noData(h).split(sub).length - 1;
const FAMILY_PATH = '/home/hatch/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html';

const OLD_LINE = 'This is a truly private, secure collective intelligence network.';
const NEW_LINE = 'Naya is a truly private, secure intelligence network \u2014 a collective intelligence network.';

let id = readFileSync(LANE + 'identity-base.html', 'utf8');
if (sha(Buffer.from(id)) !== '30dfeafec9967cb6301bb6250a2a68954396a7359677774d396dd20b2d838851')
  throw new Error('identity base sha mismatch (expected FIX6 staged 30dfeafe...)');
const FAMILY = readFileSync(FAMILY_PATH, 'utf8');
if (Buffer.byteLength(FAMILY, 'utf8') !== 436400 || sha(Buffer.from(FAMILY)) !== '8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971')
  throw new Error('family file sha/size mismatch (expected 436400 B 8a25720d...)');
assert('GATE1 family fingerprint (436400 B, sha 8a25720d...)', true);
assert('base is FIX6 staged (609245 bytes, sha 30dfeafe...)', Buffer.byteLength(id, 'utf8') === 609245);

// --- Gate 1 provenance: OFFICIAL N byte-for-byte. ---
const OFFICIAL_N = readFileSync('/home/hatch/workspace/user/media_library/image/OFFICAL_N.png');
if (sha(OFFICIAL_N) !== '9da7396c8eea2fd08e5b9a4014b1ee2d9acef2b1e4d4fecde47ae3200bb8c0bd')
  throw new Error('OFFICAL_N.png sha mismatch');
assert('GATE1 OFFICIAL N sha 9da7396c... (byte-for-byte harvest)', id.includes(OFFICIAL_N.toString('base64').slice(0, 48)));

// --- Gate 1 provenance: breatheGlow keyframes already in this file must be
//     byte-identical to the Vault's (family line 460). NOT redefined here. ---
const BREATHE = '@keyframes breatheGlow{ 0%,100%{ opacity:.32; } 50%{ opacity:.52; } }';
assert('GATE1 breatheGlow keyframes in Vault exactly once', count(FAMILY, BREATHE) === 1);
assert('GATE1 breatheGlow keyframes in identity byte-identical, exactly once', count(id, BREATHE) === 1);
// --- Gate 1 provenance: .hub-aura construction lines. The Vault's block is
//     compared line-by-line with the D3 aura rule below; the ONLY allowed
//     differences are the selector, the size (56% -> 170%, the ball must be
//     covered whole) and the gradient (white wash -> royal purple per Shawn's
//     word). Every other line must match exactly, or the build fails. ---
const hubAura = FAMILY.slice(FAMILY.indexOf('.hub-aura{'), FAMILY.indexOf('}', FAMILY.indexOf('filter:blur(14px)', FAMILY.indexOf('.hub-aura{'))) + 1);
const BASE_STR = id;
const baseLines = id.split('\n');

// --- D1: the one sentence. ---
assert('D1: old closing line present exactly once before the fix', count(id, OLD_LINE) === 1);
assert('D1: new closing line absent before the fix', count(id, NEW_LINE) === 0);
id = id.split(OLD_LINE).join(NEW_LINE);
assert('D1: new closing line present exactly once after the fix', count(id, NEW_LINE) === 1);
assert('D1: old closing line gone entirely', count(id, OLD_LINE) === 0);
assert('D1: no other "truly private" wording anywhere', count(id, 'truly private') === 1);

// --- D3: the aura span — first child of the seal wrap, behind the ball. ---
const WRAP_OLD = '<div class="cert-seal-wrap"><div class="cert-seal"';
assert('D3: seal wrap present exactly once', count(id, WRAP_OLD) === 1);
assert('D3: no aura span before the fix', count(id, 'cert-seal-aura') === 0);
id = id.split(WRAP_OLD).join('<div class="cert-seal-wrap"><span class="cert-seal-aura" aria-hidden="true"></span><div class="cert-seal"');
assert('D3: aura span present exactly once', count(id, 'cert-seal-aura') === 1);

// --- D2c: scrollIntoView 'center' -> 'nearest' (both calls: taken branch +
//     error/retry branch). Measured 2026-11-29: with the taken stack fitting,
//     'center' still scrolled — the face to its 11px max AND the plaque
//     (overflow:hidden, still scrollable) 22px phone / 58px desk — moving the
//     whole face up and slicing the seal (seal -17 phone / -26 desk).
//     'nearest' scrolls only if the note is not fully visible, and only the
//     minimum — the note is fully visible in the fitting stack, so no scroll.
//     The original 2026-11-24 v2 intent (bring a below-fold note into view)
//     is preserved for any future overflow. ---
assert('D2c: scrollIntoView center present exactly twice before the fix', count(id, "scrollIntoView({block:'center'})") === 2);
id = id.split("scrollIntoView({block:'center'})").join("scrollIntoView({block:'nearest'})");
assert('D2c: scrollIntoView nearest present exactly twice after the fix', count(id, "scrollIntoView({block:'nearest'})") === 2);
assert('D2c: no scrollIntoView center left', count(id, "scrollIntoView({block:'center'})") === 0);

// --- D2 + D3: the CERT-FIX7 CSS block (appended last, so it wins). ---
const FIX7_CSS = `
    /* ================= CERT-FIX7 (2026-11-29) — Shawn's three items.
       D2 TAKEN STATE (measured on fix6: seal -10px phone / -40px desk above
       the plaque top; status overlapped the input 15px phone / 2px desk;
       Enter squashed 69->44 phone / 69->52 desk; I touching Enter's bottom
       edge -1px phone / 0 desk). Root cause: the face grid 1fr/auto/1fr +
       align-items:center + min-height:0 zones + flex-shrink:1 foot children
       — when the taken stack exceeds the face, the rows collapse, the head
       spills above the plaque, the foot spills up over the input, the flex
       column shrinks Enter and the I. Fix = the file's own FIX1 pattern
       (face becomes a scrolling column, zones keep content height) scoped
       to the taken state: nothing can slice, nothing can squash, and the
       stack fits 844/900 with no scroll needed; overflow-y:auto stays as
       the never-slice safety net. The auto margins centre the group when
       it fits and collapse to 0 on overflow, so centering can never clip.
       D2b NAME IN FLOW (checker re-probe of fix7 v1: the absolute echo name
       struck through the title — 316x37px overlap, both widths — because
       the flex stack leaves only a 16px gap between certifies and the input
       while the name floats 64px above the input. In the taken state the
       name goes static, taking its own flow row between certifies and the
       input, clear of both — the file's own is-certified pattern. Fit trims
       pay for the row so the stack still fits with zero overflow: face
       padding tightens to 12px top / 16px bottom in the taken state, and the
       seal shrinks 64->56 on phone only (desk fits without it).
       D3 PURPLE GLOW BEHIND THE N (harvested: family .hub-aura +
       #heroOrb::before — own layer, radial wash, blur(14px), breatheGlow
       9s — tinted royal purple #8e24aa per Shawn's word). Separate layer
       BEHIND the whole ball (z 0 under the seal's z 1, orbit z 2); the N
       itself untouched, nothing on the front of the marble. */
    .cert-plaque:has(.alias-status[data-state="taken"]) .identity-face { display:flex; flex-direction:column; overflow-y:auto; }
    .cert-plaque:has(.alias-status[data-state="taken"]) .identity-face .face-zone { flex-shrink:0; }
    .cert-plaque:has(.alias-status[data-state="taken"]) .face-head { align-self:stretch; margin-top:auto; }
    .cert-plaque:has(.alias-status[data-state="taken"]) .face-foot { margin-bottom:auto; }
    .cert-plaque:has(.alias-status[data-state="taken"]) .face-foot > * { flex-shrink:0; }
    .cert-plaque:has(.alias-status[data-state="taken"]) .alias-status { margin-top:2px; }
    .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):has(.alias-status[data-state="taken"]) .activate-btn { min-height:69px; }
    .cert-plaque:has(.alias-status[data-state="taken"]) .activate-btn { min-height:69px; }
    .cert-plaque:has(.alias-status[data-state="taken"]) .cert-foot-row { margin-top:16px; }
    .cert-plaque:has(.alias-status[data-state="taken"]) .cert-name { position:static; transform:none; width:auto; margin:6px 0 10px; }
    .cert-plaque:has(.alias-status[data-state="taken"]) .identity-face { padding-top:12px; padding-bottom:16px; }
    @media (max-width:640px) { .cert-plaque:has(.alias-status[data-state="taken"]) .cert-seal { width:56px; height:56px; } }
    .cert-seal-aura { position:absolute; left:50%; top:50%; width:170%; height:170%; z-index:0; transform:translate(-50%,-50%); border-radius:50%; pointer-events:none; background:radial-gradient(circle, rgba(142,36,170,.42) 0%, rgba(142,36,170,.20) 42%, rgba(142,36,170,.07) 60%, transparent 70%); filter:blur(14px); animation:breatheGlow 9s ease-in-out infinite; }
    .cert-seal-wrap .cert-seal { z-index:1; }
    .cert-seal-wrap .cert-seal-orbit { z-index:2; }
    @media (prefers-reduced-motion: reduce) { .cert-seal-aura { animation:none; } }
`;
{
  const close = id.lastIndexOf('</style>');
  if (close < 0) throw new Error('FIX7-css: no </style> found');
  id = id.slice(0, close) + FIX7_CSS + id.slice(close);
}

// --- Gate 1: hub-aura construction diff (declaration level; allowlist:
//     selector, size (56% -> 170%), gradient (white wash -> royal purple). ---
{
  const auraRule = id.slice(id.indexOf('.cert-seal-aura {'), id.indexOf('}', id.indexOf('.cert-seal-aura {')) + 1);
  const decls = s => s.slice(s.indexOf('{') + 1, s.lastIndexOf('}')).split(';').map(x => x.trim()).filter(Boolean);
  const famDecls = decls(hubAura), myDecls = decls(auraRule);
  const allowed = d => d.startsWith('width:') || d.startsWith('height:') || d.startsWith('background:');
  const famOnly = famDecls.filter(d => !myDecls.includes(d) && !allowed(d));
  const myOnly = myDecls.filter(d => !famDecls.includes(d) && !allowed(d));
  assert('GATE1 hub-aura construction harvested (only selector/size/gradient differ)', famOnly.length === 0 && myOnly.length === 0);
  if (famOnly.length || myOnly.length) console.log('  HARVEST DIFFS: Vault-only=' + JSON.stringify(famOnly) + ' fix7-only=' + JSON.stringify(myOnly));
  assert('GATE1 aura gradient is royal purple #8e24aa (142,36,170), not white', auraRule.includes('rgba(142,36,170,.42)') && !auraRule.includes('rgba(255,255,255,.34)'));
  assert('GATE1 aura covers the whole ball (170%, blur 14px, breatheGlow 9s)', auraRule.includes('width:170%') && auraRule.includes('filter:blur(14px)') && auraRule.includes('animation:breatheGlow 9s ease-in-out infinite'));
}

// --- Diff discipline (exact reconstruction): undoing the four known changes
//     (D1 sentence, aura span, FIX7 CSS block, D2c scrollIntoView) must
//     reproduce the base byte-for-byte.
{
  const reconstructed = id.split(FIX7_CSS).join('').split(NEW_LINE).join(OLD_LINE).split('<span class="cert-seal-aura" aria-hidden="true"></span>').join('').split("scrollIntoView({block:'nearest'})").join("scrollIntoView({block:'center'})");
  assert('D1+D2+D3: undoing the 4 known changes reproduces the FIX6 base exactly', reconstructed === BASE_STR);
  assert('D1+D3: FIX7 CSS block present verbatim, exactly once', count(id, 'CERT-FIX7 (2026-11-29)') === 1 && id.includes(FIX7_CSS));
assert('D1+D2+D3: FIX7 block has exactly one comment open and one close (a stray */ kills every rule after it)', count(FIX7_CSS, '/*') === 1 && count(FIX7_CSS, '*/') === 1);
  assert('D1+D3: aura span present exactly once', count(id, '<span class="cert-seal-aura" aria-hidden="true"></span>') === 1);
}

// --- D2 assertions. ---
assert('D2: taken face is a scrolling column (FIX1 pattern, scoped to taken)', id.includes('.cert-plaque:has(.alias-status[data-state="taken"]) .identity-face { display:flex; flex-direction:column; overflow-y:auto; }'));
assert('D2: taken zones keep content height (no shrink)', id.includes('.cert-plaque:has(.alias-status[data-state="taken"]) .identity-face .face-zone { flex-shrink:0; }'));
assert('D2: taken foot children never shrink', id.includes('.cert-plaque:has(.alias-status[data-state="taken"]) .face-foot > * { flex-shrink:0; }'));
assert('D2: taken Enter keeps full height 69px (beats the 44px phone / 52px desk squash rules)', count(id, 'min-height:69px; }') === 2);
assert('D2: taken I gets a real 16px gap below Enter', id.includes('.cert-plaque:has(.alias-status[data-state="taken"]) .cert-foot-row { margin-top:16px; }'));
assert('D2: taken group centres with overflow-safe auto margins', id.includes('.face-head { align-self:stretch; margin-top:auto; }') && id.includes('.face-foot { margin-bottom:auto; }'));
assert('D2: taken status sits in flow below the input (margin-top 2px)', id.includes('.cert-plaque:has(.alias-status[data-state="taken"]) .alias-status { margin-top:2px; }'));
assert('D2b: taken name is static in flow (clear of title + certifies — file\'s own is-certified pattern)', id.includes('.cert-plaque:has(.alias-status[data-state="taken"]) .cert-name { position:static; transform:none; width:auto; margin:6px 0 10px; }'));
assert('D2b: taken face padding tightens (12px top / 16px bottom) so the name row fits', id.includes('.cert-plaque:has(.alias-status[data-state="taken"]) .identity-face { padding-top:12px; padding-bottom:16px; }'));
assert('D2b: taken seal shrinks 64->56 on phone only', id.includes('@media (max-width:640px) { .cert-plaque:has(.alias-status[data-state="taken"]) .cert-seal { width:56px; height:56px; } }'));

// --- D3 assertions. ---
assert('D3: aura span is the first child of the seal wrap (behind the ball)', id.includes('<div class="cert-seal-wrap"><span class="cert-seal-aura" aria-hidden="true"></span><div class="cert-seal"'));
assert('D3: aura is BEHIND (z 0 under seal z 1, orbit z 2)', id.includes('.cert-seal-wrap .cert-seal { z-index:1; }') && id.includes('.cert-seal-wrap .cert-seal-orbit { z-index:2; }'));
assert('D3: breatheGlow keyframes NOT redefined (still exactly one)', count(id, BREATHE) === 1);
assert('D3: seal img rule untouched (no front glow on the marble)', id.includes('.seal-img { position: absolute; left: 50%; top: 50%; width: 178.8%; height: auto; pointer-events: none; transform: translate(-50%, -50%); }'));
assert('D3: orbit still 60s linear, img static', id.includes('animation: seal-orbit-spin 60s linear infinite') && count(id, 'seal-spin') === 0);

// --- Everything else: FIX6 standing assertions (re-proven, not re-derived). ---
assert('KEEP: no clock, no date, no time anywhere in the file', countND(id, 'sysClock') === 0 && countND(id, 'tickClock') === 0 && countND(id, 'formatCertStamp') === 0 && countND(id, 'formatCertDate') === 0 && countND(id, 'UTC') === 0 && countND(id, 'November') === 0 && countND(id, 'setInterval') === 0);
assert('KEEP: emblem fully out (no img, no CSS, no data URI)', count(id, 'cert-emblem') === 0 && !id.includes('id="certEmblem"'));
assert('KEEP: foot row is JUST the I, bottom-anchored (rest state)', id.includes('.face-foot { align-self: stretch; }') && id.includes('.cert-foot-row { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 16px; margin-top: auto; }'));
assert('KEEP: phone frame on desk (430px slab, rounded 28px, centred stage)', id.includes('.identity-pro-card { width: min(430px, 100%); border-radius: 28px; }') && id.includes('.activation-stage { align-items: center; padding: 12px 16px 16px; }'));
assert('KEEP: panel is a framed card in the phone frame (dimmed backdrop, 342px board, spring)', id.includes('background: rgba(2,2,3,0.70); backdrop-filter: blur(3px);') && id.includes('.cert-privacy-card { width: min(342px, 100%);') && id.includes('@keyframes privacy-in'));
assert('KEEP: ENTER reads "Enter NayaNET" (HTML + _unclaim restore, no ENTER left)', id.includes('>Enter NayaNET<') && count(id, '>ENTER<') === 0 && id.includes("if (_t) _t.textContent = 'Enter NayaNET';"));
assert('KEEP: ENTER green edge #07925f, one input style', id.includes('.activate-btn { border-color: #07925f') && id.includes('.alias-field-wrapper, .cert-line, .activate-btn { width: 100%; max-width: 460px'));
assert('KEEP: I-panel headline exact', id.includes('Claim your smart name &mdash; one person, one route, forever.'));
assert('KEEP: privacy body intact except the closing line', id.includes('Your alias is your Smart Link, your Smart Mail, and your identity in NayaNET.') && id.includes('shared only by your consent') && id.includes('We don&rsquo;t sell your data') && !id.includes('Your name is never shared'));
assert('KEEP: name font untouched (Newsreader serif var intact)', id.includes("--serif: 'Newsreader'"));
assert('KEEP: heading 28px', id.includes(".cert-title { font-size: 28px; letter-spacing: 0.02em;"));
assert('KEEP: certificate standard intact', id.includes('Certificate of the Collective Agreement') && id.includes('Smart Link') && id.includes('Secure Smart Mail ID') && id.includes('Certificate N\u00ba'));
{
  const blocks = [...id.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  let bad = [];
  blocks.forEach((code, i) => { try { new vm.Script(code); } catch (e) { bad.push(i + ': ' + e.message); } });
  assert('all ' + blocks.length + ' inline scripts compile (vm.Script)', bad.length === 0);
  if (bad.length) console.log('  COMPILE FAILURES: ' + bad.join(' | '));
}
const idOut = Buffer.from(id, 'utf8');
writeFileSync(LANE + 'identity.html', idOut);
console.log('identity.html', idOut.length, 'B sha256', sha(idOut), '(base was 609245 B)');
console.log('BUILD DONE');
