// CERT-FIX6 maker build — Certificate fix round on the FIX5 build.
// Base: FIX5 staged bytes (branch portal-frontpage-fix-20261125-r6,
// HEAD 85361d4c): identity 733,120 B 9a8ad085..., portal 13,978,933 B
// 6284d8ba..., agreement (KV) 22,941,242 B 1e154f5a.... Staged only,
// nothing live. Portal + agreement UNTOUCHED (re-embedded byte-identical
// in the worker; KV agreement not re-PUT).
//
// Shawn's addition, same morning (2026-11-29) — SUPERSEDES FIX5 item 3
// (emblem bigger). Do ALL of these in this one round:
// 1 Emblem OUT of the bottom entirely. Bottom is JUST the I, centred,
//   nothing beside it, nothing below it. (Replaces FIX5 item 3 — do NOT
//   make the emblem bigger; remove it from the bottom entirely.)
// 2 The RIGHT PHONE FRAME: the certificate must read as a proper
//   phone-framed page, not plain text floating in a big black void.
//   The I panel too: when you tap the I, it must pop up INTO the phone
//   frame, formatted, on-brand, with the phone labelled around it —
//   not plain text in the middle of a blank page.
// 3 THE RIGHT N, NOT SPINNING UPSIDE DOWN: the N itself, the middle N,
//   is NOT supposed to move — only the outside ring/flow moves around
//   it. N stays upright and still, only the outer flow spins. OFFICIAL
//   N upright and legible — reads as an N, never a Z. (FIX5 already
//   built exactly this — N static, orbit ring spins. No code change
//   for the seal in this round; re-proven by timed renders on the
//   FIX6 bytes. The "spinning N" Shawn saw was the pre-FIX5 load —
//   FIX5's staged bytes were verified identical to the lane — a tab
//   opened before the FIX5 deploy still shows FIX4's 120s whole-image
//   spin until it reloads; the worker serves identity with no-store
//   and the page registers no service worker.)
// 4 ENTER button label: "Enter NayaNET", not just "ENTER". Black
//   obsidian pill, thin green edge, white text — unchanged.
// 5 The whole page PRO and professional. No flat buttons — real depth,
//   elevation, same family, proper spacing, centred to the Enter
//   button. (Audit: ENTER, I, input well, link/mail lines all already
//   carry layered depth; the one flat control — the privacy X — is
//   rebuilt in the I button's own pearl. Nothing else restyled.)
// Everything else from FIX5 still stands: date/time gone altogether
// (header clock AND certificate-line date/time, no live clock), heading
// clearly bigger, name whole/unclipped, all four input blocks same
// aligned style, I-panel in-frame with the exact headline + exact
// privacy text, family source only
// workspace/user/files/NayaNET_Element_Family__3.html (436,400 B,
// sha 8a25720d...), staged only, nothing live, nothing to Shawn.
//
// How item 2 is built (the judgment calls, all in the file's own frame
// language — ONE-BUILD: the plaque IS the frame, same parts, no new
// layout, no invented component; the family file holds no phone-frame
// element to harvest — its "shell" is boards-within-boards, which is
// what the plaque already is):
// - PHONE (390, the acceptance width): the plaque fills the screen —
//   it IS the phone. The bottom void (the empty black below the I once
//   the emblem is out) is killed by ANCHORING the I to the bottom of
//   the frame: the foot zone stretches to its band and the foot row
//   takes the free space above it (margin-top:auto). ENTER stays
//   directly beneath the input (the harness gate, gap <= 24px) and
//   the I sits at the frame's bottom edge. In tall states (typing,
//   certified) the stack fills the band, so the anchor is a no-op.
// - DESKTOP: the plaque becomes a centred phone-width slab — 430px,
//   rounded 28px, floating on the dark page below the top bar —
//   instead of a full-bleed void. Inside it the page renders at
//   phone sizes (28px title, phone name clamp, phone face padding),
//   so the desk view IS the phone view. Long documents scroll
//   INSIDE the phone (overflow-y:auto on the face) instead of
//   clipping — a phone scrolls, it never slices.
// - PANEL: the privacy view stops being a full-screen black takeover
//   ("plain text in the middle of a blank page") and becomes a framed
//   obsidian card INSIDE the phone frame — dimmed backdrop (the
//   phone's labels, title and frame stay visible around it), the
//   ENTER button's own 6-layer depth recipe, the I button's own pearl
//   for the X, and a short spring pop-in as the card lands.
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = new URL('./', import.meta.url).pathname;
const count = (h, sub) => h.split(sub).length - 1;
const assert = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) process.exitCode = 1; };
const rep = (h, oldS, newS, n, label) => {
  const c = h.split(oldS).length - 1;
  if (c !== n) throw new Error(label + ': expected ' + n + ' occurrence(s), found ' + c + ' :: ' + oldS.slice(0, 90));
  return h.split(oldS).join(newS);
};
// Counts on the file WITHOUT data URIs: base64 noise can contain short
// substrings like 'UTC' by chance, so date/clock asserts must not scan blobs.
const noData = h => h.replace(/data:image\/[^"']+/g, 'DATAURI');
const countND = (h, sub) => noData(h).split(sub).length - 1;

// ================= IDENTITY =================
let id = readFileSync(LANE + 'identity-base.html', 'utf8');
if (sha(Buffer.from(id)) !== '9a8ad08555ba27c0657407d37796563797b3c453ac97a122e9cfb29daafaef8a')
  throw new Error('identity base sha mismatch (expected FIX5 staged 9a8ad085...)');

// --- Official assets, re-verified (same sources as FIX5, byte-for-byte). ---
const OFFICIAL_N = readFileSync('/home/hatch/workspace/user/media_library/image/OFFICAL_N.png');
if (sha(OFFICIAL_N) !== '9da7396c8eea2fd08e5b9a4014b1ee2d9acef2b1e4d4fecde47ae3200bb8c0bd')
  throw new Error('OFFICAL_N.png sha mismatch');
const OFFICIAL_N_B64 = OFFICIAL_N.toString('base64');
const EMBLEM_ORIG = readFileSync('/home/hatch/workspace/user/media_library/image/NAYA_ICON.png');
if (sha(EMBLEM_ORIG) !== '1e3deb55ae00552a2cbe26baaa610e04dc91812b6bc68c3532a061be020c8bf4')
  throw new Error('NAYA_ICON.png sha mismatch');
const EMBLEM_SCALED = readFileSync(LANE + 'naya-icon-256.png');
if (sha(EMBLEM_SCALED) !== '33df69a5c61586f1c263b92848040ccc797c6bf4c072ecd191265ad5289d1262')
  throw new Error('naya-icon-256.png sha mismatch');
const EMBLEM_B64 = EMBLEM_SCALED.toString('base64');
const FAMILY = readFileSync('/home/hatch/workspace/user/files/NayaNET_Element_Family__3.html');
if (FAMILY.length !== 436400 || sha(FAMILY) !== '8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971')
  throw new Error('family file sha/size mismatch (expected 436400 B 8a25720d...)');
assert('OFFICIAL N data URI still byte-for-byte in base', id.includes(OFFICIAL_N_B64.slice(0, 48)));
assert('emblem data URI still byte-for-byte in base (it is removed by this build)', id.includes(EMBLEM_B64.slice(0, 48)));

// --- 1: the emblem img goes — the whole line, data URI and all. Bottom
//     becomes JUST the I. (No JS references the emblem: grep clean.) ---
{
  const before = id.split('\n').length;
  id = id.split('\n').filter(l => !l.includes('class="cert-emblem"')).join('\n');
  const after = id.split('\n').length;
  if (before - after !== 1) throw new Error('F6-emblem-html: expected to drop exactly 1 line, dropped ' + (before - after));
}
assert('1: emblem img gone (no id, no data URI left)', !id.includes('id="certEmblem"') && !id.includes(EMBLEM_B64.slice(0, 48)));

// --- 1: the emblem's CSS goes too — the pre-FIX5 base rule (48px). ---
id = rep(id, `    .cert-emblem { flex: 0 0 auto; height: 48px; width: auto; display: block; }\n`, ``, 1, 'F6-emblem-base-css');

// --- 1/2: the FIX5 emblem CSS block goes (comment + column rule + sizes +
//     certified guard) and is replaced by the FIX6 bottom: the foot row
//     is a centred column with ONE child — the I — and it anchors to the
//     bottom of the phone frame (margin-top:auto). ---
const FIX6_BOTTOM = `    /* 3 — BOTTOM (FIX6, Shawn — SUPERSEDES FIX5's bigger emblem): the
       emblem is OUT of the bottom entirely. Bottom is JUST the I,
       centred, nothing beside it, nothing below it. The foot row is a
       centred column with one child — the pearl I, untouched (44px,
       same style, same id). The I anchors to the bottom of the phone
       frame: the foot zone stretches to its band (see the
       align-self:stretch change below) and the foot row takes the free
       space above it (margin-top:auto) — ENTER stays directly beneath
       the input (the harness gate, gap <= 24px) and the I sits at the
       frame's bottom edge. In tall states (typing, certified) the stack
       fills the band, so the anchor is a no-op and nothing moves. */
    .cert-foot-row { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 16px; margin-top: auto; }
`;
{
  const a = id.indexOf('    /* 3 — BOTTOM: a centred column');
  if (a < 0) throw new Error('F6-emblem-css: start anchor not found');
  const bLine = '    @media (min-width: 641px) { .cert-plaque.is-certified .cert-emblem { height: 60px; } .cert-plaque.is-certified .cert-foot-row { gap: 8px; } .cert-plaque.is-certified .face-foot { margin-top: 24px; } }';
  const b = id.indexOf(bLine, a);
  if (b < 0) throw new Error('F6-emblem-css: end anchor not found');
  id = id.slice(0, a) + FIX6_BOTTOM + id.slice(b + bLine.length);
}
assert('1: no emblem CSS left anywhere', count(id, 'cert-emblem') === 0);

// --- 2: the foot zone STRETCHES in EVERY state (was align-self:start
//     for the fresh state only, which pinned the foot content to the top
//     of its band and left the void below the I — and in the certified
//     state the zone stayed centred in its band, so the welcome-back I
//     floated 101px above the frame's bottom edge on the phone, caught
//     by probe). ENTER still sits at the zone's top — directly beneath
//     the input — because the foot row's margin-top:auto absorbs the
//     free space below ENTER, not above it. The certified stack is tall,
//     so the shift there is small (the I lands at the frame's bottom
//     edge, which IS the balance Shawn asked for); in tall states the
//     anchor is a no-op. ---
id = rep(id, `    .cert-plaque:not(.is-certified) .face-foot { align-self: start; }`,
  `    /* CERT-FIX6 (2): the foot zone stretches to its band in EVERY state
       so the I can anchor to the frame's bottom (foot-row margin-top:auto).
       ENTER stays at the zone's top, directly beneath the input — the harness
       gate (gap <= 24px) is preserved: the auto margin sits BELOW
       ENTER, between ENTER and the I, never above it. */
    .face-foot { align-self: stretch; }`, 1, 'F6-foot-stretch');

// --- 2: the FIX5 header comment stops claiming the emblem is there. ---
id = rep(id, `N never rotates. 3 Bottom: I above a MUCH bigger emblem, centred column;`,
  `N never rotates. 3 Bottom: SUPERSEDED by CERT-FIX6 (Shawn) — emblem OUT,`, 1, 'F6-comment-1');
id = rep(id, `frame-stone gem + footer bar removed. 4 Heading clearly bigger.`,
  `bottom is JUST the I, centred, bottom-anchored. 4 Heading clearly bigger.`, 1, 'F6-comment-2');

// --- 2b: the I panel becomes a framed card INSIDE the phone frame.
//     The view stops being a solid-black full-screen takeover: a dimmed
//     backdrop lets the phone's labels, title and frame stay visible
//     around the card. The card is a real obsidian board — the ENTER
//     button's own 6-layer depth recipe, same family — 342px, so it
//     sits inside the 390 phone frame with the frame showing around it
//     (and inside the 430 desk frame the same way). The X close stops
//     being a flat black circle: it is the I button's own pearl — same
//     radial, same white rim, same shadow, same press physics. ---
id = rep(id, `    .cert-privacy-view { position: fixed; inset: 0; z-index: 200; display: flex; align-items: center; justify-content: center; background: #050607; padding: 24px; }`,
  `    .cert-privacy-view { position: fixed; inset: 0; z-index: 200; display: flex; align-items: center; justify-content: center; background: rgba(2,2,3,0.70); backdrop-filter: blur(3px); -webkit-backdrop-filter: blur(3px); padding: 24px; }`, 1, 'F6-panel-view');
id = rep(id, `    .cert-privacy-card { max-width: 560px; text-align: center; }`,
  `    .cert-privacy-card { width: min(342px, 100%); text-align: center; padding: 30px 26px 26px; border-radius: 22px; background: linear-gradient(180deg, #17171c 0%, #050505 55%, #0a0a0e 100%); border: 1px solid rgba(255,255,255,0.16); box-shadow: inset 0 1px 0 rgba(255,255,255,0.48), inset 0 2px 6px rgba(255,255,255,0.22), inset 0 -8px 18px rgba(0,0,0,0.75), 0 4px 14px rgba(0,0,0,0.50), 0 14px 40px rgba(0,0,0,0.60), 0 0 30px -8px rgba(160,107,255,0.50); }`, 1, 'F6-panel-card');
id = rep(id, `    .cert-privacy-close { margin: 28px auto 0; display: flex; align-items: center; justify-content: center; width: 48px; height: 48px; border-radius: 50%; border: 1.5px solid #ffffff; background: #050607; color: #ffffff; font-size: 28px; line-height: 1; cursor: pointer; box-shadow: 0 4px 14px rgba(0,0,0,.6); transition: transform .18s ease; }`,
  `    .cert-privacy-close { margin: 28px auto 0; display: flex; align-items: center; justify-content: center; width: 48px; height: 48px; border-radius: 50%; border: 1.5px solid #ffffff; background: radial-gradient(circle at 34% 28%, #2a2438, #050607 62%); color: #ffffff; font-size: 28px; line-height: 1; cursor: pointer; box-shadow: 0 4px 14px rgba(0,0,0,.6), 0 0 18px -4px rgba(255,255,255,.35); transition: transform .18s ease, box-shadow .26s ease; }`, 1, 'F6-panel-close');
// --- 2b: the panel JS comment (FIX4 "no pop-up") now says card-in-frame. ---
id = id.replace(/\/\* CERT-FIX4 \(5\) — the privacy "I":[\s\S]*?returns to the certificate\. \*\//,
  `/* CERT-FIX6 (2b) — the privacy "I": opens the privacy text as a framed
       card INSIDE the phone frame (a view inside this page — no new page,
       no navigation away); the dimmed backdrop keeps the phone's labels
       and frame visible around the card; the centred X returns to the
       certificate. */`);
if (!id.includes('CERT-FIX6 (2b) — the privacy "I"')) throw new Error('F6-panel-comment: replacement did not land');

// --- 4: ENTER reads "Enter NayaNET" — HTML label + the _unclaim restore.
//     ("Claiming…" during the claim itself is a transient state label,
//     not the button's name — left as it is.) ---
id = rep(id, `>ENTER<`, `>Enter NayaNET<`, 1, 'F6-enter-html');
id = rep(id, `if (_t) _t.textContent = 'ENTER';`, `if (_t) _t.textContent = 'Enter NayaNET';`, 1, 'F6-enter-js');

// --- 2/2b/4/5: the FIX6 CSS block (appended last, so it wins). ---
const FIX6_CSS = `
    /* ================= CERT-FIX6 (2026-11-29) — Shawn's addition, same morning.
       1 Emblem OUT of the bottom (restated in the FIX5 block above).
       2 The RIGHT PHONE FRAME: on wide screens the certificate is a
         centred phone-width slab — 430px, rounded 28px, floating on the
         dark page below the top bar — instead of a full-bleed void. The
         frame is the plaque itself (ONE-BUILD: same frame, same parts,
         only its outer width capped); inside it the page renders at
         phone sizes (28px title, phone name clamp, phone face padding),
         so the desk view IS the phone view. Long documents scroll
         INSIDE the phone (overflow-y:auto on the face) instead of
         clipping — a phone scrolls, it never slices. The certified
         foot margin eases 24 -> 16 on desk to buy the document room.
       2b The I panel pops up INTO the phone frame (panel rules above,
         restated as a framed card + the spring below). 3 The N stays
         upright; only the outer orbit flows (FIX5, unchanged — re-proven
         here by timed renders). 4 ENTER reads "Enter NayaNET" (the
         uppercase transform on .ab-title is lifted for this button
         only, below). 5 PRO: no flat buttons — the X close is the I
         button's own pearl (panel rules above). */
    @media (min-width: 641px) {
      .activation-stage { align-items: center; padding: 12px 16px 16px; }
      .identity-pro-card { width: min(430px, 100%); border-radius: 28px; }
      .identity-face { padding-left: 20px; padding-right: 20px; padding-bottom: 20px; overflow-y: auto; }
      .cert-title { font-size: 28px; letter-spacing: 0.02em; text-indent: 0.02em; }
      .cert-name { font-size: clamp(2.55rem, 13.5vw, 3.4rem); }
      .cert-plaque.is-certified .face-foot { margin-top: 16px; }
    }
    /* ENTER reads "Enter NayaNET" — mixed case, so the uppercase
       transform on .ab-title is lifted for this button only. The
       letter-spacing stays (the family's spaced small-caps voice). */
    .activate-btn .ab-title { text-transform: none; }
    /* The I panel pops IN: a short spring as the card lands in the frame. */
    @keyframes privacy-in { from { opacity: 0; transform: translateY(12px) scale(.96); } to { opacity: 1; transform: translateY(0) scale(1); } }
    .cert-privacy-view:not([hidden]) .cert-privacy-card { animation: privacy-in .28s cubic-bezier(.2,.9,.25,1.25); }
`;
{
  const close = id.lastIndexOf('</style>');
  if (close < 0) throw new Error('FIX6-css: no </style> found');
  id = id.slice(0, close) + FIX6_CSS + id.slice(close);
}

// --- Identity assertions. ---
assert('1: no clock, no date, no time anywhere in the file', countND(id, 'sysClock') === 0 && countND(id, 'tickClock') === 0 && countND(id, 'formatCertStamp') === 0 && countND(id, 'formatCertDate') === 0 && countND(id, 'UTC') === 0 && countND(id, 'November') === 0 && countND(id, 'setInterval') === 0);
assert('1: emblem fully out (no img, no CSS, no data URI)', count(id, 'cert-emblem') === 0 && !id.includes('id="certEmblem"') && !id.includes(EMBLEM_B64.slice(0, 48)));
assert('2: I anchors to the frame bottom in EVERY state (stretch + margin-top:auto)', id.includes('.face-foot { align-self: stretch; }') && id.includes('.cert-foot-row { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 16px; margin-top: auto; }'));
assert('2: foot row is JUST the I (one button, no img beside/below it)', id.includes('id="certInfoBtn"') && id.indexOf('</div>', id.indexOf('<div class="cert-foot-row">')) > id.indexOf('id="certInfoBtn"'));
assert('2: phone frame on desk (430px slab, rounded 28px, centred stage)', id.includes('.identity-pro-card { width: min(430px, 100%); border-radius: 28px; }') && id.includes('.activation-stage { align-items: center; padding: 12px 16px 16px; }'));
assert('2: inside the frame the page renders at phone sizes (title 28, name phone clamp, face padding 20)', id.includes('@media (min-width: 641px) {\n      .activation-stage { align-items: center;') && id.includes('.cert-title { font-size: 28px; letter-spacing: 0.02em; text-indent: 0.02em; }\n      .cert-name { font-size: clamp(2.55rem, 13.5vw, 3.4rem); }'));
assert('2: long documents scroll INSIDE the phone, never clip', id.includes('.identity-face { padding-left: 20px; padding-right: 20px; padding-bottom: 20px; overflow-y: auto; }'));
assert('2b: panel is a framed card in the phone frame (dimmed backdrop, 342px obsidian board, spring pop-in)', id.includes('background: rgba(2,2,3,0.70); backdrop-filter: blur(3px);') && id.includes('.cert-privacy-card { width: min(342px, 100%);') && id.includes('@keyframes privacy-in') && id.includes('.cert-privacy-view:not([hidden]) .cert-privacy-card { animation: privacy-in .28s cubic-bezier(.2,.9,.25,1.25); }'));
assert('2b/5: X close is the I button pearl (same radial, rim, shadow)', count(id, 'radial-gradient(circle at 34% 28%, #2a2438, #050607 62%)') === 2);
assert('3: orbit spins 60s linear, img static and CENTRED (translate -50%/-50%)', id.includes('@keyframes seal-orbit-spin') && id.includes('animation: seal-orbit-spin 60s linear infinite') && id.includes('.seal-img { position: absolute; left: 50%; top: 50%; width: 178.8%; height: auto; pointer-events: none; transform: translate(-50%, -50%); }'));
assert('3: orbit arcs are white + royal purple #8e24aa only', id.includes('border-top-color: #ffffff; border-right-color: #8e24aa;'));
assert('3: whole-image spin still deleted (no seal-spin anywhere)', count(id, 'seal-spin') === 0 && count(id, 'sealSpin') === 0);
assert('4: ENTER reads "Enter NayaNET" (HTML + _unclaim restore, no ENTER left)', id.includes('>Enter NayaNET<') && count(id, '>ENTER<') === 0 && id.includes("if (_t) _t.textContent = 'Enter NayaNET';") && count(id, "textContent = 'ENTER'") === 0);
assert('4: mixed-case label survives the uppercase transform (lifted for this button)', id.includes('.activate-btn .ab-title { text-transform: none; }'));
assert('4/5-KEEP: ENTER green edge #07925f, one input style', id.includes('.activate-btn { border-color: #07925f') && id.includes('.alias-field-wrapper, .cert-line, .activate-btn { width: 100%; max-width: 460px'));
assert('5-KEEP: I button + in-frame privacy exact', id.includes('id="certInfoBtn"') && id.includes('id="certPrivacyView"') && id.includes('Claim your smart name &mdash; one person, one route, forever.') && id.includes('shared only by your consent') && !id.includes('Your name is never shared'));
assert('5-KEEP: name font untouched (Newsreader serif var intact)', id.includes("--serif: 'Newsreader'"));
assert('6: "already claimed" stays registry-driven (taken state from lookup)', id.includes("setAliasState('taken'") && id.includes("status.textContent = 'already claimed'"));
assert('KEEP: certificate standard intact', id.includes('Certificate of the Collective Agreement') && id.includes('Smart Link') && id.includes('Secure Smart Mail ID') && id.includes('Certificate N\u00ba') && id.includes('>Enter NayaNET<'));
assert('KEEP: walkthrough handoff intact', id.includes('walkthroughEntryUrl') && id.includes('NayaNET \u2014 Smart Identity Activation'));
assert('KEEP: manifest link kept', id.includes('manifest.webmanifest') || id.includes('rel="manifest"'));
assert('KEEP: regalia (certified Nº + Certified word) intact', id.includes('Certificate N\u00ba') && id.includes('id="certDate"') && id.includes("cd.textContent = 'Certified'"));
assert('KEEP: heading clearly bigger (28px phone, 28px in the desk frame)', id.includes(".cert-title { font-size: 28px; letter-spacing: 0.02em;"));
{
  const blocks = [...id.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  let bad = [];
  blocks.forEach((code, i) => { try { new vm.Script(code); } catch (e) { bad.push(i + ': ' + e.message); } });
  assert('all ' + blocks.length + ' inline scripts compile (vm.Script)', bad.length === 0);
  if (bad.length) console.log('  COMPILE FAILURES: ' + bad.join(' | '));
}
const idOut = Buffer.from(id, 'utf8');
writeFileSync(LANE + 'identity.html', idOut);
console.log('identity.html', idOut.length, 'B sha256', sha(idOut), '(base was 733120 B)');
console.log('BUILD DONE');
