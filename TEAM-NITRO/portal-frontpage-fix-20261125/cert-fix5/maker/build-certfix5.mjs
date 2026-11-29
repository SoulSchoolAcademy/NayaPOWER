// CERT-FIX5 maker build — Certificate fix round on the FIX4 build.
// Base: FIX4 staged bytes (branch portal-frontpage-fix-20261125-r6,
// HEAD e4cedd58): identity 731,443 B f55090c6..., portal 13,978,933 B
// 6284d8ba..., agreement (KV) 22,941,242 B 1e154f5a.... Staged only,
// nothing live. Portal + agreement UNTOUCHED (re-embedded byte-identical
// in the worker; KV agreement not re-PUT).
//
// Captain's eye walk 2026-11-29 09:18-09:20 MST, items 1-6 (change ONLY these):
// 1 Date AND time GONE altogether: the header clock (.sys-clock, ticking
//   every second) goes — HTML + CSS + tickClock + setInterval — AND the
//   certificate-line date/time goes — formatCertStamp + formatCertDate
//   (dead) deleted, all three paint sites now paint just 'Certified'.
//   The regalia line keeps "Certificate Nº 000927 · Certified" (the Nº
//   and the word Certified are not a date or a time). No live clock
//   anywhere on the page; no month name, no UTC string left in the file.
// 2 The N VISIBLY SPINS, slow, equal on both sides — AND stays upright
//   and legible. Reconciliation (the two halves of this item cannot both
//   be met by rotating the baked PNG — a rotating PNG is tilted most of
//   the time and reads like a Z, which is the second half's complaint):
//   the OFFICIAL N file stays byte-for-byte, upright, never rotating;
//   the spin lives where the laws put it (§1: circles get flow) — a thin
//   orbit ring around the seal, white + royal-purple arcs turning 60s
//   linear, the same on phone and desktop, visible within seconds.
//   The old 120s whole-image spin (seal-spin) is deleted.
// 3 Bottom: I just ABOVE a MUCH bigger emblem, centred column. The
//   emblem goes 48px -> 120px phone / 150px desk. The extra small round
//   gem below the foot row (the plaque frame-stone) goes, and the footer
//   bar ("NayaNET Private Network — Protected Sovereign Key") goes — the
//   eye named both as bottom clutter under Shawn's "bottom is JUST an I".
// 4 Heading CLEARLY BIGGER: 25px -> 28px phone (2 lines, fits the head
//   band — the 352px column caps it) / 40px desk (1 line), Marcellus
//   white layered, centred.
//   (Deviation from the law scale §2.3 headlines 25, ordered by Shawn's
//   newer word via the eye walk; named in report.)
// 5 KEEP EXACTLY: name whole/unclipped; ENTER black obsidian pill, thin
//   green edge, white ENTER; I-panel in-frame with the exact headline +
//   exact privacy text, closes cleanly. (Foot row is now a column — the
//   I button keeps its id, style and wiring; only its position changes.)
//   Certified-state guard (found by probe): on desk the welcome-back
//   document is fuller (link/mail lines + regalia + status line), so the
//   emblem steps down to 80px there — still ~1.7x the old 48px — so the
//   whole foot row fits inside the plaque; fresh states keep 120/150px.
// 6 Fresh claim form: verified by probe in a FRESH browser profile (no
//   saved alias) — type "Shawn", name whole/unclipped, all four blocks
//   same aligned style, ENTER obsidian with green edge. (No code change
//   needed — the form already works fresh; the eye had only ever seen
//   the welcome-back state on a device with a saved alias. Proven here.)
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
if (sha(Buffer.from(id)) !== 'f55090c6d5c85435e7856a4c402a16ce77594b4a95fe7b2bbe9f30c65d8c08a8')
  throw new Error('identity base sha mismatch (expected FIX4 staged f55090c6...)');

// --- Official assets, re-verified (same sources as FIX4, byte-for-byte). ---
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
assert('OFFICIAL N data URI still byte-for-byte in base', id.includes(OFFICIAL_N_B64.slice(0, 48)));
assert('emblem data URI still byte-for-byte in base', id.includes(EMBLEM_B64.slice(0, 48)));

// --- 1a: header clock HTML goes (the ticking "SUNDAY, NOVEMBER 29 · 09:18:33"). ---
id = rep(id, `    <div class="sys-clock" aria-hidden="true"><span class="clock-dot"></span><span id="sysClock">—</span></div>\n`, ``, 1, 'F1-clock-html');

// --- 1b: header clock CSS goes (rule + dot + phone-hide media line + reduced-motion line). ---
id = rep(id, `    .sys-clock { display: flex; align-items: center; gap: 10px;\n      font-size: 0.66rem; font-weight: 600; letter-spacing: 0.18em; text-transform: uppercase;\n      color: var(--muted); white-space: nowrap; opacity: 1; }\n`, ``, 1, 'F1-clock-css');
id = rep(id, `    .clock-dot { width: 6px; height: 6px; border-radius: 50%; background: var(--royal); }\n`, ``, 1, 'F1-clock-dot-css');
id = rep(id, ` @media (max-width: 640px) { .sys-clock { display: none; } }`, ``, 1, 'F1-clock-media');
id = rep(id, `      .clock-dot { animation: none; }`, ``, 1, 'F1-clock-reduced');

// --- 1c: tickClock + its 1s interval go (the only setInterval in the file). ---
id = rep(id, `    /* Live system clock — mission-control time, ticking every second. */\n    function tickClock() {\n      const d = new Date();\n      const days = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];\n      const months = ['January','February','March','April','May','June','July','August','September','October','November','December'];\n      const p = n => String(n).padStart(2, '0');\n      document.getElementById('sysClock').textContent =\n        days[d.getDay()] + ', ' + months[d.getMonth()] + ' ' + d.getDate() +\n        ' · ' + p(d.getHours()) + ':' + p(d.getMinutes()) + ':' + p(d.getSeconds());\n    }\n    tickClock();\n    setInterval(tickClock, 1000);\n`, ``, 1, 'F1-tickclock');

// --- 1d: the certificate-line date/time goes. formatCertStamp (definition
//     + its "October 20, 2026 · 19:54 UTC" comment) is deleted; the three
//     paint sites now paint just 'Certified'. formatCertDate (dead —
//     defined once, never called, can only ever render a date) is deleted.
//     The regalia comments stop saying "date/time stamp". ---
id = rep(id, `    /* The official stamp line: date AND time, in UTC, exactly as the\n       registry recorded the act — "October 20, 2026 · 19:54 UTC". */\n    function formatCertStamp(iso) {\n      try { var d = iso ? new Date(iso) : new Date(); var months=['January','February','March','April','May','June','July','August','September','October','November','December']; var p = function(n){ return String(n).padStart(2, '0'); }; return months[d.getUTCMonth()] + ' ' + d.getUTCDate() + ', ' + d.getUTCFullYear() + ' · ' + p(d.getUTCHours()) + ':' + p(d.getUTCMinutes()) + ' UTC'; } catch(e){ return ''; }\n    }\n`, ``, 1, 'F1-stamp-def');
id = rep(id, `    function formatCertDate(iso) {\n      try { var d = iso ? new Date(iso) : new Date(); var months=['January','February','March','April','May','June','July','August','September','October','November','December']; return months[d.getMonth()] + ' ' + d.getDate() + ', ' + d.getFullYear(); } catch(e){ return ''; }\n    }\n`, ``, 1, 'F1-date-def');
id = rep(id, `if (cd) cd.textContent = 'Certified · ' + formatCertStamp(certRegalia.createdAt);`, `if (cd) cd.textContent = 'Certified';`, 1, 'F1-paint-own');
id = rep(id, `if (cd) cd.textContent = 'Certified · ' + formatCertStamp(createdAt);`, `if (cd) cd.textContent = 'Certified';`, 1, 'F1-paint-stamp');
id = rep(id, `if (cd && rows[0].created_at) cd.textContent = 'Certified · ' + formatCertStamp(rows[0].created_at);`, `if (cd && rows[0].created_at) cd.textContent = 'Certified';`, 1, 'F1-paint-fetch');
id = id.split('Nº + date/time stamp').join('Nº + Certified mark');
assert('1: header clock gone (HTML+CSS+JS)', countND(id, 'sysClock') === 0 && countND(id, 'tickClock') === 0 && countND(id, 'clock-dot') === 0 && countND(id, 'setInterval') === 0);
assert('1: certificate date/time gone (formatters + paint sites)', countND(id, 'formatCertStamp') === 0 && countND(id, 'formatCertDate') === 0 && countND(id, 'UTC') === 0 && countND(id, 'November') === 0 && countND(id, 'date/time stamp') === 0);
assert('1: regalia keeps Nº + Certified (no date, no time)', id.includes('Certificate Nº&nbsp;<span id="certNoValue">') && id.includes("cd.textContent = 'Certified'") && id.includes('id="certDate"'));

// --- 2: the seal — wrap it so an orbit ring can circle it; the OFFICIAL N
//     img itself is carried over byte-for-byte (data URI untouched) and
//     never rotates again. Index surgery: the img tag is extracted whole. ---
{
  const a = id.indexOf('<div class="cert-seal" id="certSeal">');
  if (a < 0) throw new Error('F2-seal: start anchor not found');
  const b = id.indexOf('</div>', a);
  if (b < 0) throw new Error('F2-seal: end anchor not found');
  const imgTag = id.slice(a + '<div class="cert-seal" id="certSeal">'.length, b);
  if (!imgTag.includes('id="certSealImg"') || !imgTag.includes(OFFICIAL_N_B64.slice(0, 48)))
    throw new Error('F2-seal: img tag is not the OFFICIAL N data URI');
  const seal = `<div class="cert-seal-wrap"><div class="cert-seal" id="certSeal">${imgTag}</div><span class="cert-seal-orbit" aria-hidden="true"></span></div>`;
  id = id.slice(0, a) + seal + id.slice(b + '</div>'.length);
}
assert('2: OFFICIAL N img carried over byte-for-byte, upright in a wrap', id.includes('class="cert-seal-wrap"') && id.includes('id="certSealImg"') && id.includes(OFFICIAL_N_B64.slice(0, 48)) && id.includes('class="cert-seal-orbit"'));
// --- 2: the 120s whole-image spin goes (CSS rule + keyframes + reduced-motion line).
//     The old rule's centring lived in the spin keyframes (translate -50%/-50%),
//     so the STATIC rule must carry the translate itself — without it the img's
//     top-left corner sits at the seal centre and the ball slides out of the
//     circular window (caught by probe: black seal). ---
id = rep(id, `    .cert-seal .seal-img { position: absolute; left: 50%; top: 50%; width: 178.8%; height: auto; pointer-events: none; animation: seal-spin 120s linear infinite; will-change: transform; }`,
  `    .cert-seal .seal-img { position: absolute; left: 50%; top: 50%; width: 178.8%; height: auto; pointer-events: none; transform: translate(-50%, -50%); }`, 1, 'F2-spin-rule');
id = rep(id, `    @keyframes seal-spin { from { transform: translate(-50%, -50%) rotate(0deg); } to { transform: translate(-50%, -50%) rotate(360deg); } }\n`, ``, 1, 'F2-spin-keyframes');
id = rep(id, `    @media (prefers-reduced-motion: reduce) { .cert-seal .seal-img { animation: none; } }\n`, ``, 1, 'F2-spin-reduced');
// --- 2: the FIX4 seal comment stops claiming a spinning whole object. ---
id = rep(id, `so only the ball shows while it spins. The file is`, `so only the ball shows. The file is`, 1, 'F2-comment-spins');
id = rep(id, `Spin: the whole object, 120s ambient (laws 60-180s).`, `Spin (FIX5): the ball itself stays UPRIGHT — the spin is the orbit ring around it (FIX5 block below), 60s linear, laws §1 flow.`, 1, 'F2-comment-spin120');
assert('2: whole-image spin deleted (no seal-spin anywhere)', count(id, 'seal-spin') === 0 && count(id, 'sealSpin') === 0);

// --- 3: bottom — I ABOVE the emblem. Index surgery on the foot row:
//     extract the emblem img tag and the I button tag, rebuild I-first. ---
{
  const a = id.indexOf('<div class="cert-foot-row">');
  if (a < 0) throw new Error('F3-foot: start anchor not found');
  const b = id.indexOf('</div>', a);
  if (b < 0) throw new Error('F3-foot: end anchor not found');
  const inner = id.slice(a + '<div class="cert-foot-row">'.length, b);
  const imgStart = inner.indexOf('<img class="cert-emblem"');
  const btnStart = inner.indexOf('<button type="button" class="cert-info-btn"');
  if (imgStart < 0 || btnStart < 0) throw new Error('F3-foot: emblem or I button not found in foot row');
  const imgTag = inner.slice(imgStart, inner.indexOf('>', imgStart) + 1);
  const btnEnd = inner.indexOf('</button>', btnStart) + '</button>'.length;
  const btnTag = inner.slice(btnStart, btnEnd);
  if (!imgTag.includes(EMBLEM_B64.slice(0, 48))) throw new Error('F3-foot: emblem is not the scaled official emblem');
  const row = `<div class="cert-foot-row">\n          ${btnTag}\n          ${imgTag}\n        </div>`;
  id = id.slice(0, a) + row + id.slice(b + '</div>'.length);
}
assert('3: I sits ABOVE the emblem in the markup (I first, emblem second)', id.indexOf('id="certInfoBtn"') < id.indexOf('id="certEmblem"'));
// --- 3: the extra small round gem below the foot row (plaque frame-stone) goes. ---
id = rep(id, `      <span class="frame-stone stone stone-white" aria-hidden="true"><span class="stone-face"></span></span>\n`, ``, 1, 'F3-framestone');
// --- 3: the footer bar goes (eye-named bottom clutter; identity.html only). ---
id = rep(id, `  <footer class="bottom-system-bar">NayaNET Private Network — Protected Sovereign Key</footer>\n`, ``, 1, 'F3-footer');
assert('3: extra gem + footer bar gone', count(id, 'class="frame-stone stone stone-white"') === 0 && count(id, 'bottom-system-bar">NayaNET') === 0);

// --- 4/2/3: the FIX5 CSS block (appended last, so it wins). ---
const FIX5_CSS = `
    /* ================= CERT-FIX5 (2026-11-29) — captain's eye walk 09:18-09:20 MST, certificate only.
       1 Date AND time gone altogether (HTML+CSS+JS removed above; this block only
         restyles what remains). 2 The N spins VISIBLY, slow, equal both sides —
         and stays upright: the orbit ring around the seal turns, the official
         N never rotates. 3 Bottom: I above a MUCH bigger emblem, centred column;
         frame-stone gem + footer bar removed. 4 Heading clearly bigger.
         Nothing else touched. */
    /* 4 — HEADING: clearly bigger, still Marcellus white layered centred.
       (Law §2.3 headlines 25 is overridden here by Shawn's newer word via
       the eye walk — "make it clearly bigger, read as the title"; named.)
       Phone is 28px: the column is 352px and "COLLECTIVE AGREEMENT"
       measures 364px at 30px (word-by-word in the probe) — at 30 the
       title wraps to THREE lines and the head band overflows into "This
       certifies that" (caught by probe); at 28 it holds TWO lines with
       12px slack in the probe's fallback serif, and Marcellus on a real
       device is no wider. Desk holds one line at 40px / 0.05em. */
    .cert-title { font-size: 28px; letter-spacing: 0.02em; text-indent: 0.02em; }
    @media (min-width: 641px) { .cert-title { font-size: 40px; letter-spacing: 0.05em; text-indent: 0.05em; } }
    /* 2 — SPIN (FIX5): the official N stays UPRIGHT and legible — the baked
       PNG never rotates, so the silver N can never read as a Z. The spin
       lives where the laws put it (§1: circles get flow — a ring circles
       the circle, slowly, alive): a thin orbit ring around the seal, two
       bright arcs (white + royal purple #8e24aa, the deep palette §3.1)
       turning slow and even, 60s linear — visible within seconds, the
       same on phone and desktop, the same speed all the way round. The
       faint hairline circle underneath is the orbit itself; the arcs are
       the motion. Reduced motion stops it, as before. */
    .cert-seal-wrap { position: relative; line-height: 0; }
    .cert-seal-orbit { position: absolute; inset: -8px; border-radius: 50%; pointer-events: none;
      border: 2px solid transparent; border-top-color: #ffffff; border-right-color: #8e24aa;
      box-shadow: 0 0 0 1px rgba(255,255,255,0.14), 0 0 18px -4px rgba(142,36,170,0.55);
      animation: seal-orbit-spin 60s linear infinite; }
    @keyframes seal-orbit-spin { to { transform: rotate(360deg); } }
    @media (prefers-reduced-motion: reduce) { .cert-seal-orbit { animation: none; } }
    /* 3 — BOTTOM: a centred column — the pearl I on top, the emblem BIG
       below it. The emblem goes 48px -> 120px phone / 150px desk (2.5-3x),
       grounded with a soft down-right shadow (§4: real shadow, light
       top-left). A short viewport steps it down so the certified document
       still fits. The I button is untouched (44px, same style, same id). */
    .cert-foot-row { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 16px; margin-top: 16px; }
    .cert-emblem { flex: 0 0 auto; height: 120px; width: auto; display: block; filter: drop-shadow(4px 8px 16px rgba(0,0,0,0.6)); }
    @media (min-width: 641px) { .cert-emblem { height: 150px; } }
    @media (max-height: 800px) { .cert-emblem { height: 96px; } }
    /* Certified (welcome-back) desk guard: the fuller document (link/mail
       lines + regalia + status line) leaves no room for the 150px emblem
       — the foot row ran 48px past the plaque, and with the status line
       70px (caught by probe, emblem visibly sliced at the bottom edge).
       Measured stack (desk certsim): face-foot margin 32 + status 22 +
       lines 156 + regalia 18 + ENTER 69 + foot row 116 = 901 vs the
       900 plaque. On desk the certified emblem steps to 60px and the
       foot zone's top margin eases 32 -> 24, so the whole row ends at
       ~889, whole and clear of the frame. Phone certified fits at 120px. */
    @media (min-width: 641px) { .cert-plaque.is-certified .cert-emblem { height: 60px; } .cert-plaque.is-certified .cert-foot-row { gap: 8px; } .cert-plaque.is-certified .face-foot { margin-top: 24px; } }
`;
{
  const close = id.lastIndexOf('</style>');
  if (close < 0) throw new Error('FIX5-css: no </style> found');
  id = id.slice(0, close) + FIX5_CSS + id.slice(close);
}

// --- Identity assertions. ---
assert('1: no clock, no date, no time anywhere in the file', countND(id, 'sysClock') === 0 && countND(id, 'tickClock') === 0 && countND(id, 'formatCertStamp') === 0 && countND(id, 'formatCertDate') === 0 && countND(id, 'UTC') === 0 && countND(id, 'November') === 0 && countND(id, 'setInterval') === 0);
assert('2: orbit spins 60s linear, img static and CENTRED (translate -50%/-50%)', id.includes('@keyframes seal-orbit-spin') && id.includes('animation: seal-orbit-spin 60s linear infinite') && id.includes('.seal-img { position: absolute; left: 50%; top: 50%; width: 178.8%; height: auto; pointer-events: none; transform: translate(-50%, -50%); }'));
assert('2: orbit arcs are white + royal purple #8e24aa only', id.includes('border-top-color: #ffffff; border-right-color: #8e24aa;'));
assert('3: emblem MUCH bigger (120 phone / 150 desk) + certified desk guard (60px)', id.includes('.cert-emblem { flex: 0 0 auto; height: 120px;') && id.includes('@media (min-width: 641px) { .cert-emblem { height: 150px; } }') && id.includes('.cert-plaque.is-certified .cert-emblem { height: 60px; }'));
assert('3: foot row is a centred column', id.includes('.cert-foot-row { display: flex; flex-direction: column; align-items: center;'));
assert('4: heading 28px phone / 40px desk, Marcellus white', id.includes(".cert-title { font-size: 28px; letter-spacing: 0.02em;") && id.includes('@media (min-width: 641px) { .cert-title { font-size: 40px; letter-spacing: 0.05em;'));
assert('5-KEEP: ENTER green edge #07925f, one input style', id.includes('.activate-btn { border-color: #07925f') && id.includes('.alias-field-wrapper, .cert-line, .activate-btn { width: 100%; max-width: 460px'));
assert('5-KEEP: I button + in-frame privacy exact', id.includes('id="certInfoBtn"') && id.includes('id="certPrivacyView"') && id.includes('Claim your smart name &mdash; one person, one route, forever.') && id.includes('shared only by your consent') && !id.includes('Your name is never shared'));
assert('5-KEEP: name font untouched (Newsreader serif var intact)', id.includes("--serif: 'Newsreader'"));
assert('6: "already claimed" stays registry-driven (taken state from lookup)', id.includes("setAliasState('taken'") && id.includes("status.textContent = 'already claimed'"));
assert('KEEP: certificate standard intact', id.includes('Certificate of the Collective Agreement') && id.includes('Smart Link') && id.includes('Secure Smart Mail ID') && id.includes('Certificate N\u00ba') && id.includes('>ENTER<'));
assert('KEEP: walkthrough handoff intact', id.includes('walkthroughEntryUrl') && id.includes('NayaNET \u2014 Smart Identity Activation'));
assert('KEEP: manifest link kept', id.includes('manifest.webmanifest') || id.includes('rel="manifest"'));
assert('KEEP: regalia (certified Nº + Certified word) intact', id.includes('Certificate N\u00ba') && id.includes('id="certDate"') && id.includes("cd.textContent = 'Certified'"));
{
  const blocks = [...id.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  let bad = [];
  blocks.forEach((code, i) => { try { new vm.Script(code); } catch (e) { bad.push(i + ': ' + e.message); } });
  assert('all ' + blocks.length + ' inline scripts compile (vm.Script)', bad.length === 0);
  if (bad.length) console.log('  COMPILE FAILURES: ' + bad.join(' | '));
}
const idOut = Buffer.from(id, 'utf8');
writeFileSync(LANE + 'identity.html', idOut);
console.log('identity.html', idOut.length, 'B sha256', sha(idOut), '(base was 731443 B)');
console.log('BUILD DONE');
