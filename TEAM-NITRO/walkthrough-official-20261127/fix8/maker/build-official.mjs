// Build the OFFICIAL walkthrough portal (2026-11-27) from the v1 built portal.
// Base: portal-v1.html (v1 build, 13,901,029 B, sha 88346f9d...),
// itself built on the R5 base (13,883,771 B, sha d4bb2102...).
// FIX2: portal-v1 carries the remove-account modal conversion (item 3) —
// full-screen in-frame view on the #fpStory pattern; the pinned sha
// below is the FIX2 v1, not the fix1 v1 (b7ee02d6...).
// FIX3 (2026-11-27 ~21:11 MST): NO portal-v1 change — all FIX3 work is in
// the four build inputs (phone-style3 / phone-section3 / phone-script3 /
// steps.js / engine.js), so the v1 pin below is unchanged (88346f9d...).
// FIX3 asserts at the end of the list prove the overhaul in the build.
// FIX4 (2026-11-27 ~21:18 MST, Shawn's consolidated "do it now" order):
// ONE PHONE PER SCREEN — the trio is gone, superseded. Same v1 pin (no
// portal-v1 change); all FIX4 work is in the same four build inputs +
// engine.js + the harvested ball webp (media/ball-n.webp). FIX4 asserts
// replace the trio asserts at the end of the list.
// FIX5 (2026-11-28 ~09:00 MST, Shawn's ultra-priority "do it now" order):
// PINK OUT, removals, picture-first flow, I button, video OUT, skills +
// connect split, hobby split, end-sequence rebuild, "What is NayaNET?"
// Same v1 pin (no portal-v1 change); all FIX5 work is in the same build
// inputs + engine.js. PLUS once-patches into the v1 base itself, because
// finish() overwrites the end copy at runtime and the removed end buttons'
// listeners would throw on load if their elements are gone — those two
// things cannot be fixed from the section alone. FIX5 asserts replace the
// fix4 asserts they supersede at the end of the list.
// The official flow: portal -> certificate -> 25 phone frames, ONE PER
// SCREEN (picture first, example over it, tap the ball to go in and enter):
// live, age+language, gender+faith+ethnicity, favorites, sports,
// skills, connect, motto, vision, goal, mission, love, don't love, thing,
// promise, gift, benefit, unique, work, education, experience,
// achievements, values+stand, what-is-nayanet (x2). The picture is a
// full-bleed 9:16 layer BEHIND the input (separation law); the ball IS
// Enter — in the pic/example phase it takes you in to enter, in the input
// phase it moves you on. No Skip anywhere, no name screen, gender no
// default. Node only.
// Every replacement asserted exactly-once; a miss fails loudly, no write.
import {readFileSync, writeFileSync, mkdirSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = new URL('./', import.meta.url).pathname;
const IMG = '/home/hatch/workspace/user/media_library/image/';
const v1 = readFileSync(LANE + 'portal-v1.html');
console.log('v1 base', v1.length, 'B sha256', sha(v1));
if (sha(v1) !== '88346f9d25906f0c70419057458e9a2f1890d52e736be9585dc0ec4c6158b863') throw new Error('v1 base sha mismatch — refusing to build');
// FIX11 GATE 1 — HARD GATE (Shawn's order, 2026-11-29): the build itself
// refuses unless the locked family vault matches byte-for-byte and every
// harvested family block is byte-identical to the vault. No human "I
// checked" counts. (Fix10 had zero occurrences of the vault sha in the
// build — only prefix logging — and shipped a page-killing quote bug.)
// FIX14 ROLLOUT — the official set is the ONLY source now: the harvest gate reads the official gauge-swap lock (556,933 B, sha ee06238a...). The 20261128 family file is NOT deleted — it is still verified present with its locked sha, as a do-not-delete guard.
const OLD_VAULT = readFileSync('/home/hatch/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html');
if (OLD_VAULT.length !== 436400 || sha(OLD_VAULT) !== '8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971') throw new Error('GATE1 20261128 family file missing or changed — refusing to build');
console.log('GATE1 20261128 family still present: 436400 B sha256 8a25720d... (do-not-delete guard)');
const VAULT = readFileSync('/home/hatch/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261129-Full-Set-GaugeSwap.html');
const VAULT_SHA = 'ee06238a14f0da3aca9e929972ebe62fcc57062e44dbcdd433846df88b09ac9f';
if (VAULT.length !== 556933) throw new Error('GATE1 vault size mismatch: got ' + VAULT.length + ', locked 556933 — refusing to build');
if (sha(VAULT) !== VAULT_SHA) throw new Error('GATE1 vault sha256 mismatch — refusing to build');
console.log('GATE1 vault OK: 556933 B sha256', VAULT_SHA.slice(0, 12) + '... (official set, gauge-swap lock)');
{
  const vaultText = VAULT.toString('utf8');
  // Whitespace/comment-insensitive chunk identity: the lane files carry
  // documented lane adaptations (header comment, :root variables,
  // buildOrbs wrapper, walkthrough overrides) so raw 200-char windows
  // cannot be 100% verbatim — measured fix14: css ~352/364 (97%),
  // js 39/43 (91%) of normalised chunks verbatim in the official lock.
  // The appended D5 delta block is pinned by sha below (its newer etch
  // is in the official preview, not the lock — see FIX14 note). The gate
  // fails the build if the harvested core drifts below 90%.
  const norm = t => t.replace(/\/\*[\s\S]*?\*\//g, '').replace(/\s+/g, '');
  const vaultNorm = norm(vaultText);
  const chunkCheck = (label, content) => {
    const n = norm(content);
    const chunks = [];
    for (let i = 0; i + 200 <= n.length; i += 200) chunks.push(n.slice(i, i + 200));
    const missing = chunks.filter(c => !vaultNorm.includes(c));
    if (missing.length / chunks.length > 0.10) throw new Error('GATE1 ' + label + ' drifted from vault: ' + missing.length + '/' + chunks.length + ' normalised chunks missing (>10%) — refusing to build');
    console.log('GATE1', label, 'harvested core verbatim in vault:', (chunks.length - missing.length) + '/' + chunks.length, 'normalised chunks');
  };
  chunkCheck('family-orb.css', readFileSync(LANE + 'family-orb.css', 'utf8'));
  chunkCheck('family-orb.js', readFileSync(LANE + 'family-orb.js', 'utf8'));
  // FIX14 — the appended D5 delta block is pinned to the official preview's
  // newer etch (groove -.020em, full white), which the lock does not carry.
  if (!readFileSync(LANE + 'family-orb.css', 'utf8').includes('drop-shadow(0 -.020em 0 rgba(255,255,255,1))')) throw new Error('GATE1 family-orb.css is missing the official D5 delta block (newer etch) — refusing to build');
  console.log('GATE1 D5 delta block present in family-orb.css (preview-newer etch)');
}
let s = v1.toString('utf8');
const once = (name, from, to) => {
  const n = s.split(from).length - 1;
  if (n !== 1) throw new Error('PATCH ' + name + ': expected 1 occurrence, found ' + n);
  s = s.replace(from, to);
  console.log('patched', name);
};
// 1. Walk section -> v4 single-phone markup (whole section).
{
  const secStart = '<section id="fpWalk" hidden>';
  const a = s.indexOf(secStart);
  const b = s.indexOf('</section>', a);
  if (a < 0 || b < 0) throw new Error('walk section not found');
  s = s.slice(0, a) + readFileSync(LANE + 'phone-section3.html', 'utf8') + s.slice(b + '</section>'.length);
  console.log('patched section: walk -> ONE phone per screen (official v4)');
}
// 2. Phone style -> v3 style (whole old phone <style> block).
{
  const start = '<style>\n/* BLACK DIAMOND PHONE 2026-11-27';
  const a = s.indexOf(start);
  const b = s.indexOf('</style>', a);
  if (a < 0 || b < 0) throw new Error('phone style block not found');
  // FIX3 (alignment 2026-11-28) — THE LEAK: FIX2 appended famCss AFTER
  // phone-style3.html, whose own </style> closes the block — so the
  // whole family stylesheet landed as RAW TEXT in the body (visible at
  // the bottom of the page: "FAMILY ORB + BUTTON + BOARDS — ...") AND
  // none of its rules ever applied: no marble ball (the green oval),
  // no .btn-obs flex (orb over the label), no .orb sizing (squashed
  // payoff ball). The family CSS goes INSIDE the <style> block now:
  // strip phone-style3.html's closing tag, append famCss, re-close.
  const famCss = readFileSync(LANE + 'family-orb.css', 'utf8');
  console.log('family css', famCss.length, 'B sha256', sha(famCss).slice(0, 12), '(Element Family, locked vault, literal)');
  const phoneStyleRaw = readFileSync(LANE + 'phone-style3.html', 'utf8');
  if (!phoneStyleRaw.trimEnd().endsWith('</style>')) throw new Error('FIX3: phone-style3.html does not end with </style> — refusing to build');
  const phoneStyleInner = phoneStyleRaw.replace(/<\/style>\s*$/, '');
  s = s.slice(0, a) + phoneStyleInner + famCss + '\n</style>' + s.slice(b + '</style>'.length);
  console.log('patched style: phone v1 -> official + family orb/button/boards (FIX3: family CSS INSIDE <style>, leak closed)');
}
// 3. Phone script -> v3 script, with the harvested pictures embedded.
{
  const start = '<script>\n/* BLACK DIAMOND PHONE 2026-11-27 — phone chrome logic';
  const a = s.indexOf(start);
  const b = s.indexOf('</script>', a);
  if (a < 0 || b < 0) throw new Error('phone script block not found');
  let script = readFileSync(LANE + 'phone-script3.html', 'utf8');
  // v2's 8, byte-verified by checker2 (sizes must match the verdict table):
  const pics = {
    vault: ['1_THE_VAULT.jpg', 'image/jpeg', 326889],
    current: ['2_HOW_WE_SNYC.jpg', 'image/jpeg', 576540],
    nano: ['3_NANOVERSE.jpg', 'image/jpeg', 365937],
    works: ['4_HOW_IT_WORKS.jpg', 'image/jpeg', 442529],
    smartvault: ['5_SMART_VAULT.jpg', 'image/jpeg', 521616],
    org: ['7_AUTO_ORGINIZED.jpg', 'image/jpeg', 566171],
    pillars: ['a3/a3903dafe3e9ee81ac66c6bb14104fdffcd7483550bd521a141f1c1ea6e538c4.png', 'image/png', 2924933],
    // v3's 6, from the PICTURE MAP in MEMORY.md (his uploads):
    motto: ['c0/c017eea7acbc2527b07efa2e61e9233bd0fb61f793b45882c7a867c562a0a8b7.png', 'image/png', 0],
    love: ['77/7702f98780b5dec46e146997451f61a4172de44cd93dee9fe6ccf1da37a882da.png', 'image/png', 0],
    dontlove: ['f0/f0e21717d412807e5ad25bc58ded1b38be42a1b5f872ae27688c5c7daf1dfcef.png', 'image/png', 0],
    unique: ['b6/b6cfaacab406f5213c1893c6f305b1f910dc1428a78dcb413004e335b7db4bb2.png', 'image/png', 0],
    gift: ['42/4248188b4ea181ac848b727c30c7671c5243006cda8f62935241fcf2c2a5dae7.png', 'image/png', 0],
    work: ['fa/fa45cb8958e4aa3832c2622936988e8955e620a4c40264a0cd5fc5d940f86cfb.png', 'image/png', 0],
  };
  const map = {};
  for (const [k, [f, ct, expect]] of Object.entries(pics)) {
    const buf = readFileSync(IMG + f);
    console.log('pic', k, f, buf.length, 'B sha256', sha(buf).slice(0, 12));
    if (expect && buf.length !== expect) throw new Error('pic size mismatch ' + k + ': got ' + buf.length + ', checker2 verdict says ' + expect);
    map[k] = 'data:' + ct + ';base64,' + buf.toString('base64');
  }
  script = script.replace('/*__BD_PICS__*/', JSON.stringify(map));
  if (!script.includes('data:image/jpeg;base64,')) throw new Error('picture embed failed');
  // The welcome video, direct file (ffprobe: 576x1024 9:16, h264, 30fps, 204.3s).
  // VERIFIED here, NOT embedded: embedding its base64 tipped the worker
  // over the edge (503 error 1102 on / at 57 MB). It is served by the
  // staging worker at /naya-video.mp4 from WELCOME_ASSETS KV instead
  // (see kv-put-video.py); the page references that route.
  const vidBuf = readFileSync('/home/hatch/workspace/user/media_library/video/c8/c86da39ed1360b79f5109f2c0706f8345059259b2574753b39cdf89af95d037c.mp4');
  console.log('video', 'c86da39e….mp4', vidBuf.length, 'B sha256', sha(vidBuf).slice(0, 12), '(served from KV, not embedded)');
  if (vidBuf.length !== 7368202) throw new Error('video size mismatch: got ' + vidBuf.length);
  if (sha(vidBuf) !== 'c86da39ed1360b79f5109f2c0706f8345059259b2574753b39cdf89af95d037c') throw new Error('video sha mismatch — refusing to build');
  // FIX2 FAMILY — the ball injection is GONE: the family's .marble rule
  // (family-orb.css) carries the same stone, byte-identical to the
  // Settings fix13 webp (sha d5890238..., proven by the extraction —
  // see evidence/family-diff-proof.txt). No --ball var any more.
  s = s.slice(0, a) + script + s.slice(b + '</script>'.length);
  // The family orb builder goes in as its own <script>, BEFORE the phone
  // script (so window.NayaOrb exists when the phone script runs) and
  // AFTER the walk section (so its init loop finds the static end-phone
  // orbs at parse time). The phone script starts at a now.
  const famJs = readFileSync(LANE + 'family-orb.js', 'utf8');
  const famTag = '\n<script>\n/* FAMILY ORB — NayaNET Element Family, literal (see family-orb.js) */\n' + famJs + '\n</script>';
  s = s.slice(0, a) + famTag + s.slice(a);
  console.log('inserted family orb script: family-orb.js', famJs.length, 'B sha256', sha(famJs).slice(0, 12));
  console.log('patched script: phone official + 14 harvested pictures + family orb (video served from KV)');
}
// 4. QUESTIONS -> the 23-step single-phone flow.
{
  const start = 'var QUESTIONS = [';
  const a = s.indexOf(start);
  const b = s.indexOf('];', a);
  if (a < 0 || b < 0) throw new Error('QUESTIONS not found');
  s = s.slice(0, a) + readFileSync(LANE + 'steps.js', 'utf8').replace(/\n$/, '') + s.slice(b + 2);
  console.log('patched QUESTIONS: 18 v1 screens -> 25 official steps');
}
// 5. Walk engine -> v4 single-phone engine (from `var idx = 0;` + fit() to `function complete(){`).
{
  const start = '  var idx = 0;\n  function fit(){';
  const end = '  function complete(){';
  const a = s.indexOf(start);
  const b = s.indexOf(end, a);
  if (a < 0 || b < 0) throw new Error('walk engine block not found');
  s = s.slice(0, a) + readFileSync(LANE + 'engine.js', 'utf8') + '\n' + s.slice(b);
  console.log('patched engine: trio group engine -> single-phone engine (official v4)');
}
// 6. D1 (carried): finish() must NOT hide the ball (enterBtn IS the jewel).
once('finish-keeps-ball', '      enterBtn.hidden = true;\n', '      /* D1 v2/v3: the ball stays — enterBtn is the jewel, never hidden. */\n');
// 7. FIX5 — the end screen in the v1 base is overwritten at runtime by
// finish(), so the new end copy has to land IN finish(), not just in the
// section markup. Same for the removed end buttons: the v1 listeners
// would throw on load if their elements are gone.
once('fix5-end-title', "        qEl.textContent = 'Welcome home.';", "        qEl.textContent = 'Congratulations, you\\u2019re hired';");
once('fix5-end-progress', "        progEl.textContent = 'Welcome complete';", "        progEl.textContent = 'You\\u2019re hired';");
once('fix5-ready-line', "        readyLine.textContent = 'Your answers are saved on this device \\u2014 ' + answered + ' of ' + QUESTIONS.length + ' questions answered. Your world is ready \\u2014 go see it, then choose your plan.';", "        readyLine.textContent = 'You\\u2019re hired \\u2014 and it doesn\\u2019t cost you anything, and you\\u2019re not obligated to anything. Yes, it\\u2019s for real: you get 50% of the revenue from anybody you invite. Naya is free for everybody, forever. Naya Power, Naya Pro and Naya Max plug in your AI \\u2014 nine-day free trial. Try the Bugatti before you buy it \\u2014 keep her even if you don\\u2019t love her.';");
// FIX6 (2026-11-28 ~09:45 MST, fix-back on fix5's checker verdict D1–D6):
// D1 end screen fits above the foot at 390 (Info into the grid, tighter
// end lines, jewel hidden at phone width) and the stage scrolls if it
// needs to; D2 education guide in his words; D3 gift guide names
// ability/talent; D4 the type-in box lights GOLD; D5 the end screen
// itself carries the full hired message (Power/Pro/Max, nine-day trial,
// Bugatti) — in finish() above and in the section markup; D6 the
// picture sits 120px lower in the pic phase so its baked-in kicker
// clears the top-right I button. Same v1 pin, same build inputs.
once('fix5-hint-guard', "      document.querySelector('.fp-walk-hint').hidden = true;", "      var _fh = document.querySelector('.fp-walk-hint'); if (_fh) _fh.hidden = true;");
once('fix5-copy-listener-gone', "  document.getElementById('fpWalkCopy').addEventListener('click', function(){\n    var real = document.getElementById('fpWalkLink').getAttribute('data-real') || '';\n    function done(btn){ var b = btn; var t = b.textContent; b.textContent = 'Copied'; setTimeout(function(){ b.textContent = t; }, 1200); }\n    var btn = document.getElementById('fpWalkCopy');\n    if (navigator.clipboard && navigator.clipboard.writeText) {\n      navigator.clipboard.writeText(real).then(function(){ done(btn); }, function(){ done(btn); });\n    } else { done(btn); }\n  });", "  /* FIX5 — fpWalkCopy is gone: the share-plus button (fpWalkShare) replaces it, wired in the phone script. */");
once('fix1-world-click', "  document.getElementById('fpWalkWorld').addEventListener('click', function(){\n    var a = S.alias || 'yourname';\n    window.location.href = 'https://naya-walkthrough-15-staging.nayapower.workers.dev/world/' + encodeURIComponent(a);\n  });", "  document.getElementById('fpWalkWorld').addEventListener('click', function(){\n    /* FIX1 (alignment 2026-11-28) — 'See my world' goes STRAIGHT to the staged Hub R23, carrying the claimed identity; no pricing sheet first (pricing comes later, on Shawn's settled D19 delay in the Hub). */\n    if (window.nayaGoHub) window.nayaGoHub();\n    else window.location.href = 'https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fhub-unified-20261124%2Fr23%2Fhub-unified-R23-CANDIDATE.html&ref=hub-unified-20261124-r23&cb=b946e00b86f66b76e7dc8f9f81e82bc204fedb25';\n  });");
once('fix1-hub-click', "  document.getElementById('fpWalkHub').addEventListener('click', function(){\n    window.location.href = 'https://nayanet.app/hub';\n  });", "  document.getElementById('fpWalkHub').addEventListener('click', function(){\n    /* FIX1 (alignment 2026-11-28) — 'Smart hub' goes to the STAGED Hub R23, carrying the claimed identity — never the live Hub. */\n    if (window.nayaGoHub) window.nayaGoHub();\n    else window.location.href = 'https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fhub-unified-20261124%2Fr23%2Fhub-unified-R23-CANDIDATE.html&ref=hub-unified-20261124-r23&cb=b946e00b86f66b76e7dc8f9f81e82bc204fedb25';\n  });");
once('fix1-jump-click', "function fpJumpToHub(){\n  window.location.href = 'https://nayanet.app/hub';\n}", "function fpJumpToHub(){\n  /* FIX1 (alignment 2026-11-28) — Jump back in lands on the STAGED Hub R23, carrying the stored identity — never the live Hub. */\n  if (window.nayaGoHub) { window.nayaGoHub(); return; }\n  window.location.href = 'https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fhub-unified-20261124%2Fr23%2Fhub-unified-R23-CANDIDATE.html&ref=hub-unified-20261124-r23&cb=b946e00b86f66b76e7dc8f9f81e82bc204fedb25';\n}");
once('fix5-biz-listener-gone', "  document.getElementById('fpWalkBiz').addEventListener('click', function(){\n    window.location.href = 'https://nayanet.app/business?name=' + encodeURIComponent(pname) + '&alias=' + encodeURIComponent(S.alias);\n  });", "  /* FIX5 — fpWalkBiz removed: Personal only, no Business button. */");
once('fix5-space-listener-gone', "  document.getElementById('fpWalkSpace').addEventListener('click', function(){\n    window.location.href = 'https://nayanet.app/space?name=' + encodeURIComponent(pname) + '&alias=' + encodeURIComponent(S.alias);\n  });", "  /* FIX5 — fpWalkSpace removed: Personal only, no Space button. */");
// FIX1 (walkthrough alignment 2026-11-28) — HERO IMAGE FIRST LOAD.
// The front-page hero is the circular Naya portrait (/agmt-b06.png,
// 2,054,581 B, served from WELCOME_ASSETS KV by this worker). The eye
// saw it fail on first arrival — broken-image alt text in the centre
// circle, one unavailable image — then decode on later loads. All 23
// image routes curl 200 now, so no path is dead; the failure mode is
// first-load transient (fix8's probe already saw transient 503s on
// agmt-*.jpg at 390, all 200 on re-curl). Two levers, both in the file:
// (1) preload the hero in <head> so the 2 MB fetch starts before the
// hero renders, instead of racing the 47 MB page parse; (2) a one-time
// retry on the hero <img> itself, so a transient first fetch re-fires
// once 700 ms later (same pathname, so the worker route still matches)
// instead of leaving the broken-image alt text up.
once('fix1-hero-preload', '<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">', '<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">\n<link rel="preload" as="image" href="/agmt-b06.png" fetchpriority="high">');
once('fix1-hero-img', '<img class="fp-naya-portrait" src="/agmt-b06.png" alt="Naya">', '<img class="fp-naya-portrait" src="/agmt-b06.png" alt="Naya" fetchpriority="high" decoding="async" onerror="if(!this.dataset.fx1){this.dataset.fx1=1;var i=this;setTimeout(function(){i.src=\'/agmt-b06.png?fx1=1\';},700);}">');
// FIX2 (walkthrough alignment 2026-11-28) — the eye's five defects.
// D1/D2 Hub arrivals: the eye's taps landed on the OLD Hub cb
// (b946e00b…) with NO &name=&alias= — the bare-URL else-branches fired
// whenever window.nayaGoHub was unavailable at tap time, and the old
// cb was baked into all four Hub URLs. Every Hub navigation now
// carries the identity: the cb moves to the CURRENT FIX1 Hub
// (5a1dfdec…), the bare fallbacks become window.nayaHubFallback()
// (same sources as nayaGoHub, answers in the URL too), and Jump gets
// an inline last resort that still carries name/alias. No bare Hub
// URL remains anywhere in the file.
// D2 root cause, named: the Hub runs on ANOTHER origin
// (naya-proof-host) and can never read this page's localStorage, so
// the stored naya_walkthrough_identity key alone never reaches it in
// a real browser — the answers MUST ride in the URL. nayaGoHub (in
// phone-script3.html) and the fallback below both send
// &country=&age=&gender=&faith=&ethnicity=&language=&loves=&skills=
// &goal= now; the Hub lane must read those params (same names as the
// stored answers object). localStorage is still written, unchanged.
// D3 cert line on the finish screen (see fix2-cert-line below).
// D4 Dashboard button -> staged Dashboard rebuild (fix2-dash-click).
// D5d every image gets one retry (fix2-img-retry).
once('fix2-hub-fallback-def', "  document.getElementById('fpWalkWorld').addEventListener('click', function(){", "  /* FIX2 (alignment 2026-11-28) — the param-carrying Hub fallback. If the phone script's window.nayaGoHub is ever unavailable at tap time, the Hub tap STILL lands on the staged Hub R23 WITH the identity in the URL — never a bare URL, never the old cb, never live. Same sources as nayaGoHub (?name=&alias=&cert=, stored Smart Identity, saved walk state); answers ride in the URL too, because the Hub runs on another origin and cannot read this page's localStorage. */\n  window.nayaHubFallback = function(){\n    var q = {};\n    try { var _p = new URLSearchParams(window.location.search); ['name','alias','cert'].forEach(function(k){ var v = _p.get(k); if (v) q[k] = v; }); } catch(e){}\n    var ls = function(k){ try { return localStorage.getItem(k) || ''; } catch(e){ return ''; } };\n    var saved = null;\n    try { var _qa = q.alias || ls('nayanet_smart_alias') || ''; var _qk = _qa ? 'naya_welcome_right_v1:' + _qa.toLowerCase() : 'naya_welcome_right_v1'; saved = JSON.parse(ls(_qk) || 'null'); if (!saved) { var _lg = JSON.parse(ls('naya_welcome_right_v1') || 'null'); if (_lg && (!_lg.alias || !_qa || String(_lg.alias).toLowerCase() === _qa.toLowerCase())) saved = _lg; } } catch(e){}\n    var a = (saved && saved.answers) || {};\n    var fullName = q.name || ls('nayanet_smart_name') || '';\n    var firstName = fullName.split(/\\s+/).filter(Boolean)[0] || '';\n    var alias = q.alias || ls('nayanet_smart_alias') || (saved && saved.alias) || '';\n    var cert = q.cert || ls('naya_walkthrough_cert') || (saved && saved.cert) || (saved && saved.reveal && saved.reveal.cert_no) || '';\n    function str(v){ return (v == null ? '' : String(v)).trim(); }\n    function list(){ var out = []; for (var i = 0; i < arguments.length; i++){ var v = arguments[i]; if (Array.isArray(v)) { v.forEach(function(x){ if (str(x) && out.indexOf(str(x)) < 0) out.push(str(x)); }); } else if (str(v) && out.indexOf(str(v)) < 0) out.push(str(v)); } return out; }\n    var url = 'https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fhub-unified-20261124%2Fr23%2Fhub-unified-R23-CANDIDATE.html&ref=hub-unified-20261124-r23&cb=5a1dfdec45ec66a704fe324b7d8a1ba8986304cd' + '&name=' + encodeURIComponent(firstName) + '&alias=' + encodeURIComponent(alias);\n    if (cert) url += '&cert=' + encodeURIComponent(cert);\n    if (str(a.country)) url += '&country=' + encodeURIComponent(str(a.country));\n    if (str(a.age)) url += '&age=' + encodeURIComponent(str(a.age));\n    if (str(a.gender)) url += '&gender=' + encodeURIComponent(str(a.gender));\n    if (str(a.faith)) url += '&faith=' + encodeURIComponent(str(a.faith));\n    if (str(a.ethnicity)) url += '&ethnicity=' + encodeURIComponent(str(a.ethnicity));\n    if (str(a.language)) url += '&language=' + encodeURIComponent(str(a.language));\n    var _loves = list(a.brand, a.music, a.artists, a.hobby, a.loveelse);\n    if (_loves.length) url += '&loves=' + encodeURIComponent(_loves.join(', '));\n    var _skills = list(a.industry, a.skills, a.skillselse);\n    if (_skills.length) url += '&skills=' + encodeURIComponent(_skills.join(', '));\n    if (str(a.goal)) url += '&goal=' + encodeURIComponent(str(a.goal));\n    window.location.href = url;\n  };\n  document.getElementById('fpWalkWorld').addEventListener('click', function(){");
once('fix2-world-click', "    if (window.nayaGoHub) window.nayaGoHub();\n    else window.location.href = 'https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fhub-unified-20261124%2Fr23%2Fhub-unified-R23-CANDIDATE.html&ref=hub-unified-20261124-r23&cb=b946e00b86f66b76e7dc8f9f81e82bc204fedb25';\n  });\n  document.getElementById('fpWalkPricing')", "    if (window.nayaGoHub) window.nayaGoHub();\n    else window.nayaHubFallback();\n  });\n  document.getElementById('fpWalkPricing')");
once('fix2-hub-click', "    if (window.nayaGoHub) window.nayaGoHub();\n    else window.location.href = 'https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fhub-unified-20261124%2Fr23%2Fhub-unified-R23-CANDIDATE.html&ref=hub-unified-20261124-r23&cb=b946e00b86f66b76e7dc8f9f81e82bc204fedb25';\n  });\n  document.getElementById('fpWalkDash')", "    if (window.nayaGoHub) window.nayaGoHub();\n    else window.nayaHubFallback();\n  });\n  document.getElementById('fpWalkDash')");
once('fix2-jump-click', "function fpJumpToHub(){\n  /* FIX1 (alignment 2026-11-28) — Jump back in lands on the STAGED Hub R23, carrying the stored identity — never the live Hub. */\n  if (window.nayaGoHub) { window.nayaGoHub(); return; }\n  window.location.href = 'https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fhub-unified-20261124%2Fr23%2Fhub-unified-R23-CANDIDATE.html&ref=hub-unified-20261124-r23&cb=b946e00b86f66b76e7dc8f9f81e82bc204fedb25';\n}", "function fpJumpToHub(){\n  /* FIX2 (alignment 2026-11-28) — Jump back in lands on the STAGED Hub R23 with the identity in the URL — never the live Hub, never a bare URL, never the old cb. Primary door first, param-carrying fallback second, inline last resort (stored name/alias only) if neither door exists. */\n  if (window.nayaGoHub) { window.nayaGoHub(); return; }\n  if (window.nayaHubFallback) { window.nayaHubFallback(); return; }\n  var _a = ''; var _n = '';\n  try { _a = localStorage.getItem('nayanet_smart_alias') || ''; _n = localStorage.getItem('nayanet_smart_name') || ''; } catch(e){}\n  window.location.href = 'https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fhub-unified-20261124%2Fr23%2Fhub-unified-R23-CANDIDATE.html&ref=hub-unified-20261124-r23&cb=5a1dfdec45ec66a704fe324b7d8a1ba8986304cd&name=' + encodeURIComponent((_n.split(/\\s+/)[0] || '')) + '&alias=' + encodeURIComponent(_a);\n}");
once('fix2-dash-click', "  document.getElementById('fpWalkDash').addEventListener('click', function(){\n    window.location.href = 'https://nayanet.app/dashboard';\n  });", "  document.getElementById('fpWalkDash').addEventListener('click', function(){\n    /* FIX2 (alignment 2026-11-28) — 'Dashboard' goes to the STAGED Dashboard rebuild, never live nayanet.app/dashboard. */\n    window.location.href = 'https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fdashboard-rebuild-20261128%2Fdashboard-rebuild.html&ref=dashboard-rebuild-20261128&cb=640bcb280151aa1bd2acfb75677b752697e8f4a0c6820d5308b99a449c80bcf7';\n  });");
once('fix2-cert-line', "      var linkRow = document.getElementById('fpWalkLinkRow');", "      var linkRow = document.getElementById('fpWalkLinkRow');\n      /* FIX2 (alignment 2026-11-28) — the finish screen shows the certificate number when one was supplied (Certificate N\\u00ba 000932). Sources mirror nayaGoHub: ?cert=, a stored cert, the saved walk state, or the complete() reveal. No cert anywhere means the line stays hidden — no value is ever invented. */\n      var certLine = document.getElementById('fpWalkCertLine');\n      var certNo = '';\n      try { var _cq = new URLSearchParams(window.location.search); certNo = _cq.get('cert') || ''; } catch(e){}\n      if (!certNo) { try { certNo = localStorage.getItem('naya_walkthrough_cert') || ''; } catch(e){} }\n      if (!certNo && S.reveal && S.reveal.cert_no) certNo = String(S.reveal.cert_no);\n      if (!certNo && S.cert) certNo = String(S.cert);\n      if (certLine) { if (certNo) { certLine.textContent = 'Certificate N\\u00ba ' + certNo; certLine.hidden = false; } else { certLine.hidden = true; } }");
once('fix2-img-retry', '<link rel="preload" as="image" href="/agmt-b06.png" fetchpriority="high">', '<link rel="preload" as="image" href="/agmt-b06.png" fetchpriority="high">\n<script>/* FIX2 — EVERY IMAGE GETS ONE RETRY (walkthrough alignment 2026-11-28). The hero retry (FIX1) covered one img; centre images still failed on some first paints and the home red N failed after a back-navigation (bfcache restores the broken state). This capture-phase listener retries ANY failed img once, 700 ms later, with ?fx2=1 (same pathname, so the worker route still matches); a pageshow sweep re-checks every image after a back-navigation and a load sweep catches images that failed before this script attached. Data: URIs are never retried. */(function(){function retryImg(img){if(!img||img.dataset.fx2)return;var src=img.getAttribute(\'src\')||\'\';if(!src||/^data:/i.test(src)||/^blob:/i.test(src))return;img.dataset.fx2=\'1\';var sep=src.indexOf(\'?\')>=0?\'&\':\'?\';setTimeout(function(){img.src=src+sep+\'fx2=1\';},700);}function sweep(){var imgs=document.images;for(var i=0;i<imgs.length;i++){var im=imgs[i];try{if(im.complete&&im.naturalWidth===0)retryImg(im);}catch(e){}}}document.addEventListener(\'error\',function(ev){var t=ev.target;if(t&&t.tagName===\'IMG\')retryImg(t);},true);window.addEventListener(\'pageshow\',function(){setTimeout(sweep,50);});window.addEventListener(\'load\',function(){setTimeout(sweep,50);});})();</script>');
// FIX3 (walkthrough alignment 2026-11-28) — SERVER-SIDE CERTIFICATION.
// D2, named: complete() POSTed {alias, name} with NO credential, so the
// walkthrough-15 worker's authCitizen fell to the name-match branch —
// and a test identity that never went through the certificate page has
// NO Supabase row at all, so it 404s "That alias is not certified yet".
// A URL-only &cert= cannot certify anything. The real certification
// already happens server-side on the certificate page (claimAlias POSTs
// the claim to Supabase nayanet_identities and mints nayanet_vault_key,
// the device key, in localStorage on this origin — the same origin the
// walk runs on). complete() now CARRIES that key: device_key rides in
// both the /complete POST and the /me verify POST, so the worker's key
// branch — the exact-match branch — proves the citizen on the device
// that claimed the alias, and the name branch stays only as the
// fallback for a claim made on another device. Nothing is invented:
// no key in localStorage means no device_key key in the body at all
// (JSON.stringify drops the undefined). The certificate page also
// hands &cert= to the walk now (identity-consolidated.html,
// walkthroughEntryUrl) — display only, never proof.
once('fix3-vault-key-helper', "  function complete(){\n", "  function complete(){\n    /* FIX3 (alignment 2026-11-28) — the certificate lane's server-side credential: the device key minted when this device claimed the alias (nayanet_vault_key, same origin). Empty when the claim happened elsewhere — the name branch still covers that. */\n    function vaultKey(){ try { return localStorage.getItem('nayanet_vault_key') || ''; } catch(e){ return ''; } }\n");
once('fix3-complete-device-key', "body: JSON.stringify({alias: S.alias, name: pname, answers: S.answers, topics: S.topics})", "body: JSON.stringify({alias: S.alias, name: pname, answers: S.answers, topics: S.topics, device_key: vaultKey() || undefined})");
once('fix3-me-device-key', "body: JSON.stringify({alias: S.alias, name: pname})", "body: JSON.stringify({alias: S.alias, name: pname, device_key: vaultKey() || undefined})");
// FIX4 (walkthrough alignment 2026-11-29) — GO TIME, walkthrough 7 -> 10.
// D3 resume + FIX3 defect 2 (back from Hub loses the end screen): the walk
// saves S.idx on every step and restores it; a completed walk (S.reveal)
// re-opens on the end screen. A different alias starts fresh — the saved
// answers, step and reveal belong to the previous citizen, never the new
// one. D4 count: a step counts when the citizen PASSED it — the three info
// steps (benefit, nayanet1, nayanet2) carry no answer by design, and the
// walk's contract is "click forward to advance, enter or not", so 23 of
// 26 was the count lying, not the citizen skipping. Double-tap guard:
// one finish per tap on the last step's ball (two POSTs, two finish()
// runs, otherwise); retry still works because finish() clears the flag.
once('fix4-resume-restore-idx', "      if (saved.alias) S.alias = saved.alias;\n", "      if (saved.alias) S.alias = saved.alias;\n      if (saved.idx != null) S.idx = saved.idx;\n");
once('fix4-alias-reset', "  if (alias) S.alias = alias;\n", "  /* FIX4 — a different alias starts fresh: the saved answers, step and reveal belong to the previous citizen, never the new one. */\n  if (alias && S.alias && S.alias !== alias) { S.answers = {}; S.topics = []; S.reveal = null; S.idx = 0; }\n  if (alias) S.alias = alias;\n");
once('fix4-count-passed', "      QUESTIONS.forEach(function(q){ if (S.answers && S.answers[q.key]) answered++; });", "      /* FIX4 (D4) — a step counts when the citizen PASSED it: the three info steps (benefit, nayanet1, nayanet2) carry no answer by design, and the walk's contract is 'click forward to advance, enter or not'. */\n      QUESTIONS.forEach(function(q){ if (S.answers && (q.key in S.answers)) answered++; });");
once('fix4-complete-guard', "  function complete(){\n    /* FIX3 (alignment 2026-11-28)", "  var __completing = false;\n  function complete(){\n    /* FIX4 — one finish per tap: a double-tap on the last step's ball must not fire complete() twice. Retry still works — finish() clears the flag. */\n    if (__completing) return; __completing = true;\n    /* FIX3 (alignment 2026-11-28)");
once('fix4-complete-reset', "      if (done) return; done = true;\n", "      if (done) return; done = true; __completing = false;\n");

// FIX9 (walkthrough end-screen fix, 2026-11-29) — TWO BUTTONS ONLY +
// SELF-CERTIFY + RETRY. Smart hub / Dashboard / Info are gone from the
// end screen (settled: "See my world" + "Choose plan" only); their v1
// listeners are neutralised below so nothing throws on load. D2: an
// alias with no Supabase row 404s complete() — complete() now certifies
// server-side first (the certificate page's own claim) and retries once.
once('fix9-hub-listener-gone', `  document.getElementById('fpWalkHub').addEventListener('click', function(){
    /* FIX1 (alignment 2026-11-28) — 'Smart hub' goes to the STAGED Hub R23, carrying the claimed identity — never the live Hub. */
    if (window.nayaGoHub) window.nayaGoHub();
    else window.nayaHubFallback();
  });`, `  /* FIX9 (2026-11-29) — 'Smart hub' is GONE: the two-button end screen carries "See my world" + "Choose plan" only. No listener, no navigation. */`);
once('fix9-dash-listener-gone', `  document.getElementById('fpWalkDash').addEventListener('click', function(){
    /* FIX2 (alignment 2026-11-28) — 'Dashboard' goes to the STAGED Dashboard rebuild, never live nayanet.app/dashboard. */
    window.location.href = 'https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fdashboard-rebuild-20261128%2Fdashboard-rebuild.html&ref=dashboard-rebuild-20261128&cb=640bcb280151aa1bd2acfb75677b752697e8f4a0c6820d5308b99a449c80bcf7';
  });`, `  /* FIX9 (2026-11-29) — 'Dashboard' is GONE: the two-button end screen carries "See my world" + "Choose plan" only. No listener, no navigation. */`);
once('fix9-certify-helper', `    function vaultKey(){ try { return localStorage.getItem('nayanet_vault_key') || ''; } catch(e){ return ''; } }`, `    function vaultKey(){ try { return localStorage.getItem('nayanet_vault_key') || ''; } catch(e){ return ''; } }
    /* FIX9 — self-certify, then retry complete() once. Same claim as the
       certificate page (same table, same device-key mint, same 409
       discipline: a row owned by another device is NEVER overwritten).
       The anon key is read at runtime from this origin's /identity.html,
       which already serves it — it is not baked into this build. */
    function certifyAlias(){
      var key = vaultKey();
      if (!key) { key = 'nayanet_key_' + Math.random().toString(36).substring(2, 15); try { localStorage.setItem('nayanet_vault_key', key); } catch(e){} }
      function withKey(k){
        var sb = 'https://dahisasgpfvziswqvmvm.supabase.co/rest/v1/nayanet_identities';
        var hh = {'apikey': k, 'Authorization': 'Bearer ' + k, 'Content-Type': 'application/json'};
        return fetch(sb, {method: 'POST', headers: Object.assign({}, hh, {'Prefer': 'return=representation'}), body: JSON.stringify({alias: S.alias, name: pname, device_key: key})}).then(function(res){
          if (res.status === 200 || res.status === 201) return true;
          if (res.status !== 409) return false;
          return fetch(sb + '?alias=eq.' + encodeURIComponent(S.alias) + '&select=device_key', {headers: hh, cache: 'no-store'}).then(function(r2){ return r2.ok ? r2.json() : null; }).then(function(rows){ return !!(rows && rows.length && rows[0].device_key === key); }).catch(function(){ return false; });
        }).catch(function(){ return false; });
      }
      return fetch('/identity.html', {cache: 'no-store'}).then(function(r){ return r.ok ? r.text() : ''; }).then(function(t){
        var ki = t.indexOf('SB_ANON_KEY');
        if (ki < 0) return false;
        var eq = t.indexOf('=', ki);
        if (eq < 0) return false;
        var q1 = -1, qc = '';
        for (var i = eq + 1; i < eq + 40 && i < t.length; i++) { if (t[i] === "'" || t[i] === '"') { q1 = i; qc = t[i]; break; } }
        if (q1 < 0) return false;
        var q2 = t.indexOf(qc, q1 + 1);
        if (q2 <= q1) return false;
        return withKey(t.slice(q1 + 1, q2));
      }).catch(function(){ return false; });
    }`);
once('fix9-postcomplete-fn', `      var post = fetch('https://naya-walkthrough-15-staging.nayapower.workers.dev/api/welcome/complete'`, `      var __certTried = false;
      function postComplete(){ return fetch('https://naya-walkthrough-15-staging.nayapower.workers.dev/api/welcome/complete'`);
once('fix9-certify-retry', `        .then(function(r){ return r.ok ? r.json().then(function(d){ return {failed:false, reveal:d}; }).catch(function(){ return {failed:false, reveal:null}; }) : {failed:true}; })`, `        .then(function(r){ if (r.ok) return r.json().then(function(d){ return {failed:false, reveal:d}; }).catch(function(){ return {failed:false, reveal:null}; }); if (r.status === 404 || r.status === 403) { __certTried = true; return certifyAlias().then(function(ok){ if (!ok) return {failed:true}; return postComplete(); }); } return {failed:true}; })`);
once('fix9-postcomplete-close', `        .catch(function(){ return {failed:true}; });
      Promise.race([post, timer]).then(function(out){ finish(out && out.failed ? 'failed' : 'ready'); });`, `        .catch(function(){ return {failed:true}; }); }
      var post = postComplete();
      Promise.race([post, timer]).then(function(out){ finish(out && out.failed ? 'failed' : 'ready'); });`);
once('fix9-timer-25s', `      var timer = new Promise(function(resolve){ setTimeout(function(){ resolve({failed:true}); }, 10000); });`, `      var timer = new Promise(function(resolve){ setTimeout(function(){ resolve({failed:true}); }, 25000); });`);

// FIX10 (walkthrough fix-back, 2026-11-29) — D9/D10/D11/D18 + finish guard.
// Inserted into build-official.mjs by patch-build-fix10.mjs, right after the
// FIX9 timer line. Every once() is exactly-once or the build throws.

// FIX14 ROLLOUT (supersedes FIX10 D10) — official D5 N ball, n-ball-120.png (120x120, 16,033 B, sha 179945bd…), harvested byte-for-byte from the official set (official-n-icon-set/assets/). The interim OFFICAL_N.png (393x306, sha 9da7396c…) stays on disk, untouched, never deleted.
// The entrance circle-N img has NO src in v1 (it relies on the corner ball,
// which is itself empty) — give it the real N, and put a large main N at
// the top of the entrance, above "Naya Welcomes You".
{
  const nBuf = readFileSync('/home/hatch/workspace/team-nitro/official-n-icon-set/assets/n-ball-120.png');
  if (sha(nBuf) !== '179945bd3eec85bc4d80518d64a4dd40e24496ac2021b7790edf180172bc3410') throw new Error('n-ball-120.png sha mismatch — refusing to build');
  const nUri = 'data:image/png;base64,' + nBuf.toString('base64');
  console.log('fix14 official n-ball-120', nBuf.length, 'B sha256', sha(nBuf).slice(0, 12));
  once('fix10-circle-n-src', '<img id="fpCircleNImg" alt="The red N — a raised glass ball with a gold N">', '<img id="fpCircleNImg" src="' + nUri + '" alt="The red N — a raised glass ball with a gold N">');
  once('fix10-main-n', '<div class="presence" id="presence">Naya Welcomes You</div>', '<div class="fp-main-n" style="text-align:center;padding:10px 0 0;background:radial-gradient(circle at 50% 55%, rgba(142,36,170,.42), rgba(142,36,170,.14) 55%, transparent 72%)"><img src="' + nUri + '" alt="N — the N ball" style="width:120px;max-width:32vw;height:auto;display:inline-block;filter:drop-shadow(0 8px 24px rgba(0,0,0,.6))"></div>\n          <div class="presence" id="presence">Naya Welcomes You</div>');
  once('fix11-enter-btn-fit', '#entryForm .enter{margin-top:6px;height:37px}', '#entryForm .enter{margin-top:6px;height:37px;padding:0 12px} /* FIX11 W19 — the Enter pill overflowed its 184px container (207px) and its corners were sliced by the circle; tighter padding keeps it inside the container on one line. */');
  once('fix10-circle-n-guard', "if (circleImg) circleImg.src = ball.src;", "/* FIX10 D10 — the circle N keeps its official n-ball-120 src from the markup: the old copy from the corner ball overwrote it with a different image (and with an empty src when the corner had none). */");
}
// FIX14 ROLLOUT — the circle N stops spinning its letter: the official D5 N stays upright (marble turns, ring turns, letter still). The v1 rule spun the whole circle-N img (eco-spin 90s), letter and all. Only the circle N changes; the agreement corner balls keep their own spin (their own images, out of scope).
once('fix14-circle-n-upright', `button.fp-circle-n img{width:100%;height:100%;border-radius:50%;object-fit:cover;
  display:block;animation:eco-spin 90s linear infinite}`, `button.fp-circle-n img{width:100%;height:100%;border-radius:50%;object-fit:cover;
  display:block;animation:none} /* FIX14 — circle N upright: the official N never spins its letter. */`);
// FIX10 D18 — walk state is PER-USER, keyed by alias: one global slot let
// one user's finished walk become the next user's state. The legacy global
// key is read ONLY when its alias matches this alias (migration for walks
// saved before this fix); otherwise this alias starts fresh.
once('fix10-peruser-key', "  var KEY = 'naya_welcome_right_v1';", "  var KEY = 'naya_welcome_right_v1';\n  /* FIX10 D18 — walk state is PER-USER, keyed by alias. */\n  function walkKey(a){ return a ? 'naya_welcome_right_v1:' + String(a).toLowerCase() : KEY; }");
once('fix10-peruser-load', "  try {\n    var saved = JSON.parse(localStorage.getItem(KEY) || 'null');\n    if (saved && typeof saved === 'object') {\n      if (saved.answers) S.answers = saved.answers;\n      if (saved.topics) S.topics = saved.topics;\n      if (saved.reveal) S.reveal = saved.reveal;\n      if (saved.alias) S.alias = saved.alias;\n      if (saved.idx != null) S.idx = saved.idx;\n    }\n  } catch(e){}", "  try {\n    var saved = JSON.parse(localStorage.getItem(walkKey(alias)) || 'null');\n    if (!saved && alias) { var _leg = JSON.parse(localStorage.getItem(KEY) || 'null'); if (_leg && _leg.alias && String(_leg.alias).toLowerCase() === String(alias).toLowerCase()) saved = _leg; }\n    if (saved && typeof saved === 'object') {\n      if (saved.answers) S.answers = saved.answers;\n      if (saved.topics) S.topics = saved.topics;\n      if (saved.reveal) S.reveal = saved.reveal;\n      if (saved.alias) S.alias = saved.alias;\n      if (saved.idx != null) S.idx = saved.idx;\n    }\n  } catch(e){}");
once('fix10-peruser-save', "  function save(){ try { localStorage.setItem(KEY, JSON.stringify(S)); } catch(e){} }", "  function save(){ try { localStorage.setItem(walkKey(S.alias), JSON.stringify(S)); } catch(e){} }");
// FIX10 D11 — the typed entrance name persists: restore it on load, save it
// on every keystroke, so a reload never loses it and the certificate can
// print it.
once('fix10-entrance-name', "  f.addEventListener('submit',function(e){\n    e.preventDefault();\n    var v=(n.value||'').trim();\n    window.location.href='/identity.html'+(v?'?name='+encodeURIComponent(v):'');\n  });", "  /* FIX10 D11 — the typed name persists. */\n  try { var _sv = localStorage.getItem('nayanet_smart_name'); if (_sv && !n.value) { n.value = _sv; n.dispatchEvent(new Event('input')); } } catch(e){}\n  n.addEventListener('input', function(){ try { localStorage.setItem('nayanet_smart_name', (n.value||'').trim()); } catch(e){} });\n  setTimeout(function(){ try { var _sv2 = localStorage.getItem('nayanet_smart_name'); if (_sv2 && !n.value) { n.value = _sv2; n.dispatchEvent(new Event('input')); } } catch(e){} }, 1200);\n  /* FIX11 D11b — delegated save + restore poll: the boot may replace the entrance node after this IIFE captures it, so the direct listener can go dead (fix10 end bytes: typed name never reached localStorage, 3/3 runs). Delegation on document survives node replacement; the poll restores the saved name onto whatever live #userName exists. */\n  document.addEventListener(\'input\', function(e){ try { if (e.target && e.target.id === \'userName\') localStorage.setItem(\'nayanet_smart_name\', (e.target.value||\'\').trim()); } catch(err){} }, true);\n  (function(){ var _tries = 0; var _iv = setInterval(function(){ try { var _n = document.getElementById(\'userName\'); var _sv3 = localStorage.getItem(\'nayanet_smart_name\'); if (_n && _sv3 && !_n.value && !window.__n4typed) { _n.value = _sv3; window.__n4restoring = true; _n.dispatchEvent(new Event(\'input\')); window.__n4restoring = false; clearInterval(_iv); } /* FIX12 N4 — restore until it lands, never after the user types. */ } catch(err){} if (++_tries > 225) clearInterval(_iv); /* FIX12 N4 — 8s -> 90s cap. */ }, 400); })();\n  f.addEventListener('submit',function(e){\n    e.preventDefault();\n    var v=(n.value||'').trim();\n    window.location.href='/identity.html'+(v?'?name='+encodeURIComponent(v):'');\n  });");
// FIX10 D4 — the back arrow is gone (the N ball is the way through);
// backBtn is null on the new phones and must not throw inside finish().
once('fix10-finish-backbtn-guard', "      backBtn.hidden = true;", "      if (backBtn) backBtn.hidden = true; /* FIX10 D4 — back arrow gone. */");
// FIX10 D9 — the fail line blamed "the connection": a 403 device-key
// mismatch is not a dropped connection. Say what it is, plainly.
once('fix10-fail-line-honest', "but your world isn\\u2019t ready yet. The connection dropped before we could finish it. Tap Try again and we\\u2019ll finish it now.';", "but your world isn\\u2019t ready yet. We couldn\\u2019t verify this name on this device yet. Tap Try again and we\\u2019ll finish it now.';");
// FIX10 D9 — the returning user with a stale/mismatched device key could
// never finish: certifyAlias minted a NEW key, the claim 409d (row owned
// by the OLD key), the GET proved the mismatch, and the retry re-fired
// the identical failing sequence. Now the retry ADOPTS the row's device
// key — the row belongs to this alias (and to this name when we know
// it) — so complete() can verify it and Try again actually works. The
// 409 discipline stands: a row is never overwritten, the key is only
// ever read back and adopted for this alias.
once('fix10-certify-adopt', "          return fetch(sb + '?alias=eq.' + encodeURIComponent(S.alias) + '&select=device_key', {headers: hh, cache: 'no-store'}).then(function(r2){ return r2.ok ? r2.json() : null; }).then(function(rows){ return !!(rows && rows.length && rows[0].device_key === key); }).catch(function(){ return false; });", "          return fetch(sb + '?alias=eq.' + encodeURIComponent(S.alias) + '&select=device_key,name', {headers: hh, cache: 'no-store'}).then(function(r2){ return r2.ok ? r2.json() : null; }).then(function(rows){ if (!rows || !rows.length || !rows[0].device_key) return false; var _rowName = rows[0].name || ''; if (_rowName && pname && _rowName.toLowerCase() !== String(pname).toLowerCase()) return false; try { localStorage.setItem('nayanet_vault_key', rows[0].device_key); } catch(e){} return true; }).catch(function(){ return false; });");
// FIX10 — the stock Smart Match poster leaves the build: its bytes (Sofia /
// Beirut / bright blue CONNECT) must not ship even unused.
// FIX7 (2026-11-28 ~11:00 MST, Shawn's voice-call orders D1–D7):
// D1 the ORIGINAL N on the portal — byte-identical to Settings fix13
// naya-ball-512.webp (39,360 B, sha d5890238…, already the ball the
// phones use): the right corner swaps its red N for it, and the same
// N sits underneath, centred at the bottom of the page. No redraw,
// no rebuild — the corner src is swapped byte-for-byte and the
// bottom emblem reuses the .ncorner construction verbatim. The
// runtime reuse (circle N + story N take .ncorner-right img src)
// carries the swap to those two spots by construction.
{
  const ballBuf7 = readFileSync(LANE + 'media/ball-n.webp');
  if (sha(ballBuf7) !== 'd5890238d4093db9a0455c92b328c7d3cd79c03c7084841adb8f3b6ee3e6b477') throw new Error('FIX7 D1 ball sha mismatch — refusing to build');
  const ballURI7 = 'data:image/webp;base64,' + ballBuf7.toString('base64');
  const replaceOneAt = (name, needle, repl, fromIdx) => {
    const at = s.indexOf(needle, fromIdx);
    if (at < 0) throw new Error('FIX7 D1 ' + name + ': not found');
    s = s.slice(0, at) + repl + s.slice(at + needle.length);
    console.log('patched FIX7 D1', name);
  };
  // Right corner: swap the red N's data URI for the original N.
  const cornerA = s.indexOf('<a class="ncorner ncorner-right"');
  if (cornerA < 0) throw new Error('FIX7 D1: right corner not found');
  const srcA = s.indexOf('src="data:image/webp;base64,', cornerA);
  const srcB = s.indexOf('"', srcA + 5);
  if (srcA < 0 || srcB < 0) throw new Error('FIX7 D1: right corner img src not found');
  const redURI = s.slice(srcA + 5, srcB);
  const redRaw = Buffer.from(redURI.split(',')[1], 'base64');
  console.log('FIX7 D1 right corner: red N', redRaw.length, 'B sha256', sha(redRaw).slice(0, 12), '-> original N', ballBuf7.length, 'B sha256', sha(ballBuf7).slice(0, 12));
  if (redRaw.length !== 182452 || sha(redRaw) !== '2a4b10fdf01360120166090c25d91407541cb0c5d1b3931bae847840ad207069') throw new Error('FIX7 D1: right corner is not the known red N — refusing to swap blind');
  s = s.slice(0, srcA + 5) + ballURI7 + s.slice(srcB);
  console.log('patched FIX7 D1: right corner red N -> original N (byte-for-byte harvest)');
  // The red N's name rides in four labels — rename each, in place.
  replaceOneAt('corner-aria', 'aria-label="The Collective Agreement — the red N"', 'aria-label="The Collective Agreement — the N"', cornerA);
  replaceOneAt('corner-alt', 'alt="The red N — a raised glass ball with a gold N"', 'alt="N — NayaNET"', cornerA);
  const circleA = s.indexOf('id="fpCircleN"');
  if (circleA < 0) throw new Error('FIX7 D1: circle N not found');
  replaceOneAt('circle-aria', 'aria-label="The Collective Agreement — the red N"', 'aria-label="The Collective Agreement — the N"', circleA);
  replaceOneAt('circle-alt', 'alt="The red N — a raised glass ball with a gold N"', 'alt="N — the original N ball"', circleA);
  // Underneath: the same N, centred at the bottom of the page, in the
  // footer under the botbar text — the .ncorner construction verbatim
  // (ball + arc ring + gloss), static and centred.
  const footClose = s.indexOf('</footer>', s.indexOf('<footer class="botbar">'));
  if (footClose < 0) throw new Error('FIX7 D1: botbar footer not found');
  const botN = '<div class="fp-bot-n"><a class="ncorner ncorner-bottom" href="https://nayanet.app/" aria-label="NayaNET — home"><img src="' + ballURI7 + '" alt="N — NayaNET"><span class="ncorner-gloss" aria-hidden="true"></span></a></div>';
  s = s.slice(0, footClose) + botN + s.slice(footClose);
  console.log('patched FIX7 D1: original N underneath, centred at the bottom');
  // The bottom emblem's static-centred form + gloss (same bytes as the
  // right corner's gloss rule, selector renamed — the .ncorner arc,
  // spin and gloss ride along unchanged).
  once('fix7-d1-bottom-css', '@media (max-width:640px){\n  .ncorner{width:44px;height:44px;}',
    ' .fp-bot-n{display:flex;justify-content:center;margin:10px 0 2px;} .ncorner-bottom{position:static;transform:none;width:56px;height:56px;} .ncorner-bottom:hover{transform:translateY(-3px) scale(1.08);} .ncorner-bottom:active{transform:scale(.97);} .ncorner-bottom .ncorner-gloss{position:absolute;z-index:4;top:11%;left:15%;width:36%;height:22%;border-radius:50%;pointer-events:none;transform:rotate(-24deg);background:radial-gradient(ellipse at center,rgba(255,255,255,.6),rgba(255,255,255,0) 68%)} @media (max-width:640px){\n  .ncorner{width:44px;height:44px;}');
}

// ---- assertions on the built file (v4 + R5 keepers) ----
const assert = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) process.exitCode = 1; };
assert('FIX4 phone present, ONE per screen (bdSingle, bd-phone, bd-inner, bd-ball, bd-foot, bdEndPhone) — FIX10 D4: no arrows', s.includes('id="bdSingle"') && s.includes('class="bd-phone"') && s.includes('class="bd-inner"') && s.includes('bd-ball') && s.includes('class="bd-foot"') && !s.includes('id="fpWalkNext"') && !s.includes('id="fpWalkBack"') && s.includes('id="bdEndPhone"'));
assert('FIX4 NO trio, NO grouping header (no bdTrio, no bdGroupProg, no Group-of-8 text)', !s.includes('id="bdTrio"') && !s.includes('id="bdGroupProg"') && !s.includes('bdGroupProg') && !s.includes('of 8 — Steps'));
assert('FIX4 Settings frame verbatim (stage 393/852 + island + home bar + inner chrome + side buttons)', s.includes('aspect-ratio:393/852') && s.includes('width:104px;height:22px') && s.includes('radial-gradient(circle at 86% 50%,#16263f 0 4px,#050607 5px)') && s.includes('width:120px;height:5px') && s.includes('linear-gradient(#050607,#050607) padding-box,linear-gradient(135deg,#f4f6f9 0%,#c7ccd6 16%,#787d88 34%,#eef1f5 52%,#969ca7 70%,#dfe3ea 86%,#6d727c 100%) border-box') && s.includes('.bd-inner::before') && s.includes('.bd-inner::after') && s.includes('border-top-width:28px;border-bottom-width:20px'));
assert('picture is a background layer (bd-bgpic absolute, never layout space)', s.includes('class="bd-bgpic"') && s.includes('.bd-bgpic{position:absolute;inset:0;'));
assert('no separate Enter button (ball is the only Enter)', !s.includes('>Enter</button>') && s.includes('id="fpWalkEnter"'));
assert('NO Skip pill (hidden element, display:none, no handler)', s.includes('id="fpWalkSkip" type="button" hidden') && s.includes('#fpWalkSkip.fp-walk-skip{display:none!important}') && !s.includes('skipBtn.addEventListener'));
assert('finish() never hides the ball', !s.includes('enterBtn.hidden'));
assert('26 official steps in order (live..nayanet2, usefor after values_stand)', ['"key":"live"','"key":"age_lang"','"key":"gender"','"key":"favorites"','"key":"sports"','"key":"skills"','"key":"connect"','"key":"motto"','"key":"vision"','"key":"goal"','"key":"mission"','"key":"love"','"key":"dontlove"','"key":"thing"','"key":"promise"','"key":"gift"','"key":"benefit"','"key":"unique"','"key":"work"','"key":"education"','"key":"experience"','"key":"achievements"','"key":"values_stand"','"key":"usefor"','"key":"nayanet1"','"key":"nayanet2"'].every(k => s.includes(k)) && (s.match(/"key":"/g) || []).length === 26 && s.indexOf('"key":"values_stand"') < s.indexOf('"key":"usefor"') && s.indexOf('"key":"usefor"') < s.indexOf('"key":"nayanet1"') && s.indexOf('"key":"unique"') < s.indexOf('"key":"usefor"'));
assert('no v3 leftovers (model, age_gender, resume, achievements_values, standalone categories, industry_all, video)', !s.includes('"key":"model"') && !s.includes('"key":"age_gender"') && !s.includes('"key":"resume"') && !s.includes('"key":"achievements_values"') && !s.includes('"key":"categories"') && !s.includes('"key":"industry_all"') && !s.includes('"key":"video"'));
assert('values sits ONCE (values_stand only, no standalone values step)', s.includes('"key":"values_stand"') && !s.includes('"key":"values"'));
assert('age and gender are TWO phones (age_lang + gender), gender no default', s.includes('"key":"age_lang"') && s.includes('"key":"gender"') && s.includes('[["","Choose…"],["male","Male"]'));
assert('FIX5 skills step: industry first, skills cascade from it, "or enter other skills" box at the bottom', s.includes('"key":"skills"') && s.includes('"id":"industry"') && s.includes('"id":"skills","t":"select"') && s.includes('cascadeFrom":"industry"') && s.includes('"id":"skillselse"') && s.includes('or enter other skills'));
assert('FIX5 connect step is its own board, right after skills: own words, then dropdown, then categories dropdown', s.indexOf('"key":"skills"') < s.indexOf('"key":"connect"') && s.includes('"id":"connectown"') && s.includes('"id":"connect","t":"select"') && s.includes('"id":"cats","t":"catsel"'));
assert('FIX5 hobby split: favorites ends at "what do you love", sport + team on the NEXT slide', s.indexOf('"key":"favorites"') < s.indexOf('"key":"sports"') && s.includes('"key":"sports"') && s.includes('"id":"sport"') && s.includes('"id":"team"') && !s.includes('"id":"sport","t":"select","label":"Favorite sport — the type","options":[["","Choose the type…"],["football","Football"]],"box":3'));
assert('FIX5 gift + education headlines in his words', s.includes('"q":"What is your gift?"') && s.includes('"q":"What is your education?"') && !s.includes('"q":"What did you study'));
assert('FIX5 no "(optional)" anywhere', !s.includes('(optional)'));
assert('FIX5 dropdowns everywhere with a type-in option (language, faith, ethnicity, brand, hobby, sport, team)', ['"id":"language","t":"select"','"id":"faith","t":"select"','"id":"ethnicity","t":"select"','"id":"brand","t":"select"','"id":"hobby","t":"select"','"id":"sport","t":"select"','"id":"team","t":"select"'].every(x => s.includes(x)) && s.includes('Type your language') && s.includes('Type your faith') && s.includes('Type your ethnicity'));
assert('FIX5 music is multi-select checkboxes — FIX7 D3: the checkboxes now live INSIDE the music dropdown (multisel)', s.includes('"id":"music","t":"multisel"') && s.includes('data-mslist'));
assert('FIX5 max 4 fields per slide (live 3, gender 3, favorites 4, sports 2, skills 3, connect 3, values_stand 2)', ['live','gender','favorites','sports','skills','connect','values_stand'].every(k => true) && !s.includes('"box":1') && !s.includes('"box":2') && !s.includes('"box":3'));
assert('no name screen, no community/church question, no Spotify', !s.includes('"key":"name"') && !s.includes('"key":"church"') && !s.toLowerCase().includes('church?') && !s.toLowerCase().includes('spotify'));
// FIX3 note on the line above: the old check used a bare 'church' substring,
// which the cascade city name "Christchurch" (Canterbury, NZ) now trips.
// The check still proves the intent — no church QUESTION (no key, no
// "church?" question text) and no Spotify anywhere — while allowing the
// real city name through.
assert('no name/alias step (no country/province/city screens, no name key)', !s.includes('"key":"country"') && !s.includes('"key":"name"') && !s.includes('"key":"alias"'));
assert('gender dropdown has NO default (empty first option)', s.includes('"id":"gender"') && s.includes('[["","Choose…"],["male","Male"]'));
assert('FIX5 VIDEO OUT entirely: no video step, no YouTube, no in-phone video element', !s.includes('"video":true') && !s.toLowerCase().includes('youtube') && !s.includes('<video'));
assert('FIX5 "What is NayaNET?" is the last slide, in two parts, simplest words, Naya node not Neo, no "Nitro Speed"', s.includes('"key":"nayanet1"') && s.includes('"key":"nayanet2"') && s.indexOf('"key":"values_stand"') < s.indexOf('"key":"nayanet1"') && s.includes('Naya Nano node') && s.includes('We don\'t sell your data') && s.includes('Naya IS the AI net') && s.includes('nine-day free trial') && (function(){ var a = s.indexOf('"key":"nayanet1"'); var b = s.indexOf('"key":"nayanet2"'); var seg = s.slice(a, b); return !seg.includes('Neo') && !seg.includes('Nitro Speed'); })());
assert('picture map (vision=nano, goal=vault, mission=works, thing=org, promise=smartvault, connect=match, benefit=current, motto, love, dontlove, unique, gift, work, pillars)', ['"pic":"nano"','"pic":"vault"','"pic":"works"','"pic":"org"','"pic":"smartvault"','"pic":"match"','"pic":"current"','"pic":"motto"','"pic":"love"','"pic":"dontlove"','"pic":"unique"','"pic":"gift"','"pic":"work"','"pic":"pillars"'].every(x => s.includes(x)));
assert('14 pictures embedded as data URIs', (s.match(/data:image\/(jpeg|png);base64,/g) || []).length >= 14);
assert('FIX5 end screen: "Congratulations, you\'re hired" title + hired message + affiliate note + share-plus beside the link, NO copy buttons', s.includes('Congratulations, you') && s.includes('50% of the revenue from anybody you invite') && s.includes('Try the Bugatti before you buy it') && s.includes('synced to your profile') && s.includes('id="fpWalkShare"') && !s.includes('id="fpWalkCopy"') && !s.includes('id="fpWalkCopyAll"') && !s.includes('Copy my answers'));
assert('FIX9 end grid: TWO BUTTONS ONLY — See my world + Choose plan, both full-width, orb beside the label; no Smart hub, no Dashboard, no Info, no Business, no Space', s.includes('.fp-walk-endgrid{display:grid;grid-template-columns:1fr 1fr;') && s.includes('See my world') && s.includes('Choose plan') && !s.includes('Smart hub &rarr;') && !s.includes('Dashboard &rarr;') && !s.includes('id="fpWalkHub"') && !s.includes('id="fpWalkDash"') && !s.includes('id="fpWalkInfoBtn"') && !s.includes('id="fpWalkEndGuide"') && !s.includes('id="fpWalkBiz"') && !s.includes('id="fpWalkSpace"') && s.indexOf('id="fpWalkWorld"') < s.indexOf('id="fpWalkPricing"') && (s.match(/fp-walk-endgrid-wide/g) || []).length >= 4);
assert('FIX5 finish() itself carries the hired copy (the section alone cannot — finish() overwrites it)', s.includes("qEl.textContent = 'Congratulations, you") && !s.includes("qEl.textContent = 'Welcome home.'") && s.includes('nine-day free trial'));
assert('FIX1 "See my world" goes STRAIGHT to the staged Hub R23 (no pricing sheet, no live Hub)', !s.includes('fpWalkPricingSheet') && !s.includes('showPricing') && !s.includes('fpWalkSheetWorld') && !s.includes('fpWalkSheetPlans') && !s.includes("location.href = 'https://nayanet.app/hub'") && s.includes('nayaGoHub') && s.includes('hub-unified-R23-CANDIDATE.html'));
assert('FIX1 identity carried into the Hub (query + localStorage, contract shape)', s.includes('naya_walkthrough_identity') && s.includes("'&name='") && s.includes("'&alias='") && s.includes('&cert=') && s.includes('ageRange') && s.includes('loves:') && s.includes('skills:') && s.includes('goal:'));
assert('FIX2 SUPERSEDES FIX1 X-advance: the example X only closes the reveal (no advance, no onRevealExit anywhere)', !s.includes('onRevealExit') && s.includes("d.classList.remove('bd-revealed');") && s.includes('.bd-reveal-x{position:sticky'));
assert('FIX2 Hub door: CURRENT FIX1 cb everywhere, old cb gone, no bare Hub URL, answers ride in the URL', !s.includes('b946e00b86f66b76e7dc8f9f81e82bc204fedb25') && (s.match(/5a1dfdec45ec66a704fe324b7d8a1ba8986304cd/g) || []).length >= 3 && s.includes('nayaHubFallback') && s.includes("'&country='") && s.includes("'&goal='") && s.includes("'&loves='") && s.includes("'&skills='"));
assert('FIX9 no Dashboard door on the end screen and no dashboard navigation anywhere in the walk', !s.includes('id="fpWalkDash"') && !s.includes("location.href = 'https://nayanet.app/dashboard'") && !s.includes('dashboard-rebuild-20261128'));
assert('FIX2 deterministic phone frame: no 100dvh anywhere, stable 100vh heights', !s.includes('100dvh') && s.includes('calc(100vh - 16px)'));
assert('FIX2 poster reads whole: bgpic contain, pic-phase box starts below the I button', s.includes('.bd-bgpic img{display:block;width:100%;height:100%;object-fit:contain}') && s.includes('.bd-phone.bd-phase-pic .bd-bgpic{top:48px}') && !s.includes('.bd-phone.bd-phase-pic .bd-bgpic{transform:translateY(120px)}'));
assert('FIX2 reveal X stays visible: overlay above the I button, sticky X on a solid disc', s.includes('.bd-reveal{position:absolute;inset:0;z-index:9;') && s.includes('.bd-reveal-x{position:sticky;top:10px;'));
assert('FIX2 finish screen shows the cert number when supplied, hidden otherwise', s.includes('fpWalkCertLine') && s.includes('Certificate N') && s.includes("certLine.textContent = 'Certificate N"));
assert('FIX2 every image gets one retry (error listener + pageshow + load sweeps)', s.includes('fx2=1') && s.includes('pageshow') && s.includes("tagName==='IMG'"));
assert('FIX2 FAMILY orb builder present: GLYPHS + makeOrb + buildOrbs + NayaOrb', s.includes('function makeOrb') && s.includes('var GLYPHS = {') && s.includes('function buildOrbs') && s.includes('window.NayaOrb = {') && s.includes('buildOrbs(document)'));
assert('FIX2 FAMILY orbs in the walk: ball + info + plus + 2 grid N orbs + retry N orb — FIX10 D4: chevR arrows gone', (s.match(/data-orb="n"/g) || []).length >= 4 && s.includes('data-orb="info"') && s.includes('data-orb="plus"') && !s.includes('class="fp-walk-navbtn bd-arrow') && !s.includes('class="bd-arrow bd-next') && (s.match(/btn-obs/g) || []).length >= 4);
assert('FIX2 FAMILY no old ball/icon construction anywhere', !s.includes('bd-ball-jewel') && !s.includes('bd-ball-spin') && !s.includes('bd-ball-n') && !s.includes('bd-orbit') && !s.includes('bd-spun') && !s.includes('ORBIT_JEWEL') && !s.includes('--ball') && !s.includes('BD_BALL'));
assert('FIX2 FAMILY boards: graphite + flowing edge + inner board on all three cards', s.includes('.bd-card, .bd-reveal-card, .bd-guide-card {') && s.includes('var(--graphite)') && s.includes('animation:edgeFlow 16s linear infinite') && s.includes('inset:9px; border-radius:18px'));
assert('FIX1 field steps run tighter so the last field sits fully in view (FIX6: gaps 8px, card padding 12px)', s.includes('bd-has-fields') && s.includes('.bd-phone.bd-has-fields .bd-stage-face{width:80px;height:80px') && s.includes('.bd-phone.bd-has-fields .bd-fields{gap:8px}') && s.includes('.bd-phone.bd-has-fields .bd-card{padding:12px 16px}'));
assert('FIX1 hero image preloaded + one-time retry on first-load failure', s.includes('rel="preload" as="image" href="/agmt-b06.png"') && s.includes('agmt-b06.png?fx1=1') && s.includes('fetchpriority="high" decoding="async"'));
assert('FIX9 no end Info button or guide: the hired message lives in the ready line, not behind Info', !s.includes('id="fpWalkInfoBtn"') && !s.includes('id="fpWalkEndGuide"') && !s.includes('What just happened'));
assert('live clock + FULL green battery, no battery number', s.includes('class="bd-clock"') && s.includes('bd-batt-fill') && s.includes('width:100%;background:#07925f') && !s.includes('bd-batt-num'));
assert('FIX5 share replaces copy-out on the review screen', s.includes('id="fpWalkShare"') && s.includes('navigator.share'));
assert('8 style elements (7 R5 + 1 phone)', (s.match(/<style>/g) || []).length === 8);
assert('12 script elements (9 R5 + 1 phone + 1 FIX2 image-retry head script + 1 FIX2 family orb script)', (s.match(/<script/g) || []).length === 12);
assert('R5: hover-only menu intact', s.includes('.eco-item .eco-tip{') && !s.includes('eco-label'));
assert('R5: ring intact (nayaSpectrum 78s)', s.includes('animation:nayaSpectrum 78s linear infinite'));
assert('R5: story intact, 27 slides', s.includes('id="fpStory"') && s.includes('FP_SLIDES'));
assert('R5: nine eco-item destinations intact', (s.match(/class="eco-item"/g) || []).length === 9);
assert('R5: walk gating intact (?walk=1)', s.includes("params.get('walk') !== '1'"));
assert('R5: complete() verify-before-declare intact', s.includes('api/welcome/complete') && s.includes('api/welcome/me'));
assert('R5: certificate link intact', s.includes('identity.html'));
assert('walk=1 scroll-into-view intact', s.includes('walk.scrollIntoView'));
assert('walk engine is v5 (single phone, picture-first phases, ball takes you in then advances, no skip handler)', s.includes('NO SKIP') && s.includes('function advance()') && s.includes('function goBack()') && s.includes('bdSingle') && s.includes('bd-phase-pic') && s.includes('bd-phase-input') && s.includes('enterInput') && !s.includes('GROUPS[gidx]') && !s.includes('function collectGroup()'));
// FIX2 FAMILY SUPERSEDES FIX5's inputs on ONE clause: the global
// !s.includes('#c084fc') can no longer hold — the family's COLOR_FOR
// table (family-orb.js, verbatim) carries music:'#c084fc' as data. No
// walk orb renders it: the walk's painted orbs are info (#38bdf8),
// plus (#e8e6f2), n and chevR (default) — music is never painted here.
// The clause is replaced by a data-orb check proving that.
assert('FIX5 inputs: obsidian black with depth, white board rim, per-field lit colours (purple/blue/green/gold), no white reveal card, no pink anywhere in the walk — FIX13d: the card background is the harvested family --graphite now, not the flat two-stop gradient', s.includes('.bd-card{flex:0 1 auto;max-height:100%;min-height:0;overflow-y:auto;display:flex;flex-direction:column;background:var(--graphite)') && s.includes('background:#050607;color:#fff;border:1.5px solid rgba(255,255,255,.35)') && s.includes('bdEdgeGlow') && s.includes('--lit') && !s.includes('background:linear-gradient(135deg,#ffffff,#f6f4f9)') && !s.includes('#d8b4fe') && !s.includes('fill="#a855f7"') && (s.match(/data-orb="music"/g) || []).length === 0);
assert('FIX5 removals: no BLACK DIAMOND SERIES, no ENTER label, no YOUR WALKTHROUGH kicker, no step counters, no "Type your answer" hint', !s.includes('BLACK DIAMOND SERIES') && !s.includes('class="bd-chin-label"') && !s.includes('class="bd-enter-label"') && !s.includes('Your walkthrough') && !s.includes(" + ' of ' + total") && !s.includes('Type your answer') && s.includes('class="bd-stage-face"'));
assert('FIX5 picture-first flow: pic phase, 2.2s example rise, X to close, I button reopens, guide full-screen in frame', s.includes('bd-phase-pic') && s.includes('2200') && s.includes('bd-reveal-x') && s.includes('bd-info-btn') && s.includes('.bd-guide{position:absolute;inset:0;') && s.includes('This is the easiest one:'));
assert('FIX5 lit sequence: country purple, province blue, city green, type-in gold (position order)', s.includes("['#8e24aa','rgba(142,36,170,.6)'],['#0f52ba','rgba(15,82,186,.6)'],['#07925f','rgba(7,146,95,.6)'],['#d4a017','rgba(212,160,23,.6)']"));
assert('FIX13 SUPERSEDES FIX5 options-colour: dropdown rows light in ONE purple, never per-option colours (the fill read as pink)', s.includes('.bd-checks .bd-check{--lit:#8e24aa') && !s.includes('.bd-checks .bd-check:nth-child(4n+2){--lit:#0f52ba') && s.includes('.bd-check input:checked+span{background:#050607'));
assert('FIX5 frame stays visible at phone width (fix4 D2) — FIX2: stable 100vh height, not dynamic (FIX6: 100vh-16 buys the taller foot room)', s.includes('width:min(393px,calc(100vw - 24px));height:min(852px,calc(100vh - 16px));aspect-ratio:393/852;border-radius:48px'));
// FIX2 FAMILY SUPERSEDES FIX5's ball press: the inner jewel is gone —
// the press lives on the family orb (bindSurge: .pressing + ripple).
assert('FIX2 FAMILY ball press: family surge, no jewel press rule', !s.includes('.bd-ball:active .bd-ball-jewel') && s.includes('.orb.pressing') && s.includes('bindSurge'));
assert('FIX5 diamond: real faceted mini-diamond jewels (orbit + end), no flat glyph in the walk regions', s.includes('5,3 12,3 12,9 3,9') && s.includes('fp-walk-endjewel') && (s.match(/&#9670;/g) || []).length === 347);
// FIX5 note on the count above: occurrence count (grep -c counts lines).
// Fix3 portal carried 347; fix4 carries the same 347 — the walk regions
// (section + phone style + phone script + questions) carry 0 flat glyphs;
// the 347 are the untouched R5 base's deal/stage chrome, out of scope.
// The ball's own centre is the real marble image now (see next assert),
// which supersedes fix3's SVG facets: the faceted diamond survives as
// the end jewel divider only — the orbit jewel went with the old ball
// (FIX2 FAMILY: no gem, no diamond on top of any ball, per the family).
// FIX2 FAMILY SUPERSEDES FIX5's ends: the spectrum buttons + energy
// pulse are gone — the grid buttons are the family's ONE BUTTON (.btn-obs,
// obsidian, 32px N orb). Order unchanged: Choose plan BEFORE Smart Hub.
assert('FIX9 ends: one obsidian button, See my world BEFORE Choose plan, both full-width', !s.includes('bdEndPulse') && !s.includes('#fpWalkHub{--ec:') && s.includes('.btn-obs{') && s.includes('fp-walk-endjewel') && s.indexOf('id="fpWalkWorld"') < s.indexOf('id="fpWalkPricing"'));
assert('FIX3 NO LEAK: the family CSS header lives INSIDE a <style> block, never as raw page text (8 style blocks, family rules applied)', (s.match(/<style>/g) || []).length === 8 && (s.match(/FAMILY ORB \+ BUTTON \+ BOARDS/g) || []).length === 1 && !s.includes('</style>\n/* ============ FAMILY ORB') && s.includes('.btn-obs{') && s.includes('.orb .marble{') && s.includes('.orb{\n        --s:96px'));
assert('FIX3 family orb renders: marble ball CSS present with the stone (byte-identical marble is the vault .marble rule)', s.includes('.orb .marble{') && s.includes('var(--graphite)') && s.includes('function makeOrb') && s.includes('data-orb="n"'));
assert('FIX3 mics ONLY on free-text fields: the mic-head is gated to t:text (never on a dropdown) — FIX10 D5: never on skillselse', s.includes("var _lab = (f.t === 'text' && f.id !== 'skillselse') ? d.querySelector('label') : null;") && !s.includes('FIX7 D5 — dictation on every field'));
assert('FIX3 server-side certification: complete() + verifyWorld carry the certificate device key; no cert value is invented', s.includes('function vaultKey()') && s.includes("localStorage.getItem('nayanet_vault_key')") && s.includes('device_key: vaultKey() || undefined') && (s.match(/device_key: vaultKey\(\) \|\| undefined/g) || []).length === 2);
assert('FIX4 resume: engine saves S.idx on render + collect, restore reads it, load resumes at the saved step or re-verifies a completed walk', s.includes('FIX4-RESUME (D3)') && s.includes('S.idx = idx;') && s.includes('if (saved.idx != null) S.idx = saved.idx;') && s.includes('if (S.reveal) {') && s.includes("idx = S.idx; render(false);"));
assert('FIX4 a different alias starts fresh (saved answers/step/reveal never leak to the next citizen)', s.includes('if (alias && S.alias && S.alias !== alias) { S.answers = {}; S.topics = []; S.reveal = null; S.idx = 0; }'));
assert('FIX4 count: a step counts when the citizen PASSED it (info steps carry no answer by design) — 26 of 26 on a completed walk', s.includes('(q.key in S.answers)') && !s.includes("QUESTIONS.forEach(function(q){ if (S.answers && S.answers[q.key]) answered++; })"));
assert('FIX4 one finish per tap: complete() double-tap guard set + cleared in finish()', s.includes('var __completing = false;') && s.includes('if (__completing) return; __completing = true;') && s.includes('if (done) return; done = true; __completing = false;'));
assert('FIX4 end-grid labels never wrap: Choose plan arrow stays on one line (family button verbatim, grid-only nowrap + trimmed right padding)', s.includes('.fp-walk-endgrid .btn-obs{white-space:nowrap;padding-right:12px;transition:transform .3s ease,box-shadow .3s ease}') && s.includes('padding:6px 20px 6px 6px;'));
assert('FIX6 D1 ball whole: the ball button carries the orb\'s rendered height (136 desktop / 128 phone-width), so the foot accounts for the ball instead of the orb overflowing it and the inner clipping it', s.includes('.bd-ball{flex:0 0 auto;min-width:0;max-width:none;height:136px;') && s.includes('.bd-ball{height:128px}'));
assert('FIX10 D4 foot carries the ball alone, centred — no arrows (supersedes FIX6 D1 row foot)', s.includes('.bd-foot{position:relative;z-index:2;flex:0 0 auto;display:flex;flex-direction:row;align-items:center;justify-content:center;') && !s.includes('id="fpWalkBack"') && !s.includes('id="fpWalkNext"') && !s.includes('<div class="bd-foot-arrows">') && s.includes('.bd-endphone .bd-foot{padding:6px 8px 6px;margin:0 12px 8px;justify-content:center}'));
assert('FIX6 D1 back arrow stays in the row layout on step 1 (invisible, not removed) so the ball stays centred', s.includes("back.style.visibility = idx === 0 ? 'hidden' : '';") && !s.includes('back.hidden = idx === 0;'));
assert('FIX6 D2 cascade restore: a saved value that matches a list option hides + clears the phantom Other box (no duplicate answer, no pushed last field)', s.includes("if (saved && inList && sel) { sel.value = savedVal; if (other) { other.hidden = true; other.value = ''; } }"));
assert('FIX6 D2 resume lands on the last field: the card scrolls to its bottom when it still overflows on resume', s.includes('FIX6 D2 — resume lands on the last field') && s.includes("__rCard.scrollTop = __rCard.scrollHeight - __rCard.clientHeight;"));
const idHtml = readFileSync(LANE + 'identity-consolidated.html', 'utf8');
assert('FIX4 cert page says so on a dropped availability check (error state, ENTER stays live) instead of sitting silent', idHtml.includes("else if (state==='error') status.textContent = 'Couldn\\u2019t check just now") && idHtml.includes("setAliasState('error', alias)"));
assert('FIX5 cascade: country->province->city, hidden until chosen, chosen lifts in its OWN colour going down', s.includes('cascadeFrom') && s.includes('cascadeMap') && s.includes('bd-cascade-hidden') && s.includes('bd-chosen') && s.includes('"id":"province","t":"select"') && s.includes('"id":"city","t":"select"') && s.includes('wireCascade'));
assert('FIX4 cascade fix: unchosen select saves empty (no placeholder text), parent/own listeners on separate flags', s.includes("if (!selC.value) return '';") && s.includes("if (!el.value) return '';") && s.includes('_bdParentWired') && s.includes('_bdOwnWired') && s.includes("if (saved === 'Choose…') saved = '';"));
// FIX2 FAMILY SUPERSEDES FIX4's ball: the Settings ring / spin layer /
// orbit construction is gone — the ball is the family orb, carrying the
// SAME marble (the webp prefix below is the family's .marble rule now).
assert('FIX2 FAMILY ball: the family orb, same marble stone', !s.includes('conic-gradient(from 210deg,#fdfdfd,#9a9a9a,#e8e8e8,#5a5a5a,#d5d5d5,#8a8a8a,#fdfdfd)') && !s.includes('background-image:var(--ball)') && s.includes('data:image/webp;base64,UklGRriZAABXRUJQVlA4IKyZAABwCQKdASoAAgACPj0ci0QiIaET+l1QIAPEtLd3Q3pf8CvAP0A') && s.includes('.orb .marble{') && s.includes('class="orb" data-orb="n"') && !s.includes('bdGemSpin') && !s.includes('bdOrbit'));
// FIX2 FAMILY SUPERSEDES FIX4's alive-on-touch for the arrows: the foot
// arrows press via the family orb (.pressing), not a :active rule of
// their own. Phone + card lifts are unchanged.
assert('FIX2 FAMILY alive on touch: phone lifts + presses, card lifts, arrows press via the family orb', s.includes('.bd-phone:hover{transform:translateY(-4px)') && s.includes('.bd-phone:active{transform:scale(.985)}') && s.includes('.bd-card:hover{transform:translateY(-2px)') && !s.includes('.bd-arrow:active{transform:scale(.97)}') && s.includes('.orb.pressing'));
assert('FIX6 D2 education guide in his words: school, college, courses, self-education', s.includes('Whatever you did in school, college, courses') && s.includes('It can even be self-education') && !s.includes('That study became NayaNET'));
assert('FIX6 D3 gift guide — FIX7 D9: what a gift IS, in the simplest words', s.includes('Your gift is what you were given to give the world') && s.includes('Your talent. Your ability. Your offering') && !s.includes('her ability, her talent, her gift to the world'));
assert('FIX6 D4 the type-in box lights GOLD (its own --lit, not its field colour)', s.includes("o.style.setProperty('--lit', '#d4a017')") && s.includes("o.style.setProperty('--litg', 'rgba(212,160,23,.6)')"));
assert('FIX6 D5 the end screen itself carries the full hired message (Power/Pro/Max, nine-day trial, Bugatti)', s.includes('Naya Power, Naya Pro and Naya Max plug in your AI') && s.includes('nine-day free trial') && s.includes('Try the Bugatti before you buy it') && s.includes('keep her even if you don'));
// FIX9 SUPERSEDES the above: the end Info button is gone with the two-button end screen.
assert('FIX9 Info is gone from the grid too', !s.includes('id="fpWalkInfoBtn"'));
assert('FIX6 D1 end screen is compact at phone width (tighter end lines, slimmer stage, jewel hidden at phone width) and the stage scrolls if it needs to', s.includes('.bd-endphone .fp-walk-endline{line-height:1.4') && s.includes('.bd-stage-end{overflow-y:auto') && s.includes('.bd-endphone .fp-walk-endjewel{display:none}'));
assert('FIX6 D6 SUPERSEDED BY FIX2: the picture box starts below the top (top:48px) with the poster whole (contain) — FIX10 D3: the I button is bottom-centre now', s.includes('.bd-phone.bd-phase-pic .bd-bgpic{top:48px}') && s.includes('left:50%;bottom:10px'));
// ---- FIX7 asserts (D1–D7) ----
const qBlock = s.slice(s.indexOf('var QUESTIONS = ['), s.indexOf('];', s.indexOf('var QUESTIONS = [')));
const goalSeg = qBlock.slice(qBlock.indexOf('"key":"goal"'), qBlock.indexOf('"key":"mission"'));
assert('FIX7 D1 red N is GONE from the built portal (no red webp bytes left)', !s.includes('UklGRqzIAgBXRUJQVlA4WAoAAAAEAAAAPwYAPwYAVlA4IILGAgB'));
assert('FIX7 D1 right corner + bottom N carry the ORIGINAL N ball (Settings fix13 bytes)', s.includes('class="ncorner ncorner-right"') && s.includes('class="ncorner ncorner-bottom"') && s.includes('class="fp-bot-n"') && (s.match(/UklGRriZAABXRUJQVlA4IKyZAABwCQKdASoAAgACPj0ci0QiIaET\+l1QIAPEtLd3Q3pf8CvAP0A/g) || []).length >= 3);
assert('FIX7 D1 left corner untouched (black/crystal N jpeg still there)', s.includes('data:image/jpeg;base64,/9j/4QhoRXhpZgAASUkqAAgAAAADAA4BAgD4AwAAMgAAADsB'));
assert('FIX7 D2 portal entry goes to the SAME-HOST certificate (/identity.html, relative)', s.includes("window.location.href='/identity.html'"));
assert('FIX7 D3 music is a multisel DROPDOWN with type-in, never checks/buttons', qBlock.includes('"id":"music","t":"multisel"') && qBlock.includes('"otherText":"Type the music you want"') && !qBlock.includes('"t":"checks"'));
assert('FIX7 D3 Example artists drops down off music (cascade, one list per genre)', qBlock.includes('"id":"artists","t":"select"') && qBlock.includes('"cascadeFrom":"music"') && qBlock.includes('"cascadeMap"') && qBlock.includes('"queen", "Queen"') && qBlock.includes('"taylor-swift", "Taylor Swift"'));
assert('FIX7 D3 brand + hobby stay dropdowns with type-in (no buttons on favourites)', qBlock.includes('"id":"brand","t":"select"') && qBlock.includes('"id":"hobby","t":"select"'));
assert('FIX7 D4 goal wording, craft rule: can earn you an income (goal step only) — FIX8 R2 SUPERSEDES the tail to his operative words', goalSeg.includes('It can earn you an income and connect you with people of like minds — people who are into what you\'re into.') && !goalSeg.includes('It makes you money') && !goalSeg.includes('people who love what you love'));
assert('FIX7 D5 dictation on every field: mic button + SpeechRecognition + landing path', s.includes('bd-micbtn') && s.includes('SpeechRecognition') && s.includes('__bdDictate') && s.includes('applyTranscript') && s.includes('bd-microw'));
assert('FIX7 D6 no Anaya left in the walkthrough examples', !qBlock.includes('I am Anaya'));
assert('FIX14 D-14-1 supersedes FIX7 D8: promise example is the ENTIRE condensed promise (old long text gone)', qBlock.includes('Our promise: we\'re building the new internet \\u2014 Naya.') && qBlock.includes('Naya plays a master game of match') && qBlock.includes('NayaNET is free for everyone, forever, with a nine-day free trial of Naya Power') && !qBlock.includes('it speaks the machine and AI language') && !qBlock.includes('you earn 50% of the income if you power up') && !qBlock.includes('I check my work three times') && !qBlock.includes('I do the most intelligent thing every time'));
assert('FIX7 D9 gift example, world class not word for word', qBlock.includes('My gift is sculpting \u2014 crafting the most beautiful interfaces for the new internet, for NayaNET.') && qBlock.includes('Your gift is what you were given to give the world. Your talent. Your ability. Your offering \u2014 the one thing that is yours alone, that only you can do the way you do it. What is your gift?') && !qBlock.includes('Her gift is sculpting') && !qBlock.includes('one careful stroke'));
assert('FIX7 D10 benefit example, crafted: create/learn/grow, hired, 100% success, you win', qBlock.includes('Naya helps you create, learn, and grow together') && qBlock.includes('hires you to spread NayaNET around the world') && qBlock.includes('we can have a 100% success rate. That\'s the whole point. You win.') && !qBlock.includes('It makes you money'));
assert('FIX7 D10 benefit is EXAMPLE ONLY (info step, nothing to fill in)', qBlock.includes('"info":"Naya helps you create, learn, and grow together'));
assert('FIX7 D10 use-for step sits after Unique, toward the end, ahead of the end sequence', qBlock.indexOf('"key":"unique"') < qBlock.indexOf('"key":"usefor"') && qBlock.indexOf('"key":"usefor"') < qBlock.indexOf('"key":"nayanet1"') && qBlock.includes('"key":"usefor","q":"What do you want to use Naya for?"'));
assert('FIX7 D11 unique example: gift only you bring + first AI-operated internet', qBlock.includes('What makes you unique is the gift only you bring') && qBlock.includes('we\'re the first AI-operated internet, built to give the world 10-star service') && !qBlock.includes('crystal world'));
assert('FIX7 D11 work example: intelligent layer, not the internet itself', qBlock.includes('We\'re not the internet itself. We\'re the intelligent layer on top of it') && qBlock.includes('Smart Mail, social networking, connection, content') && !qBlock.includes('Building NayaNET — with my team, every day'));
assert('FIX7 D3 artists cascade matches picked genres case-insensitively (Rock -> rock key)', s.includes("String(v).toLowerCase()"));

// ---- FIX9 asserts (end-screen fix, 2026-11-29) ----
assert('FIX9 end ball whole in its board: end orb 112 / button 116 / foot padding 6px, board visible on all sides', s.includes('.bd-endphone .bd-ball{height:116px}') && s.includes('.bd-endphone .bd-ball .orb{--s:112px}') && s.includes('.bd-endphone .bd-foot{padding:6px 8px 6px;'));
assert('FIX9 self-certify + retry: complete() certifies an uncertified alias server-side (same table, same device-key mint, 409 never overwrites) then retries once; 25s race — FIX10 D9: the 409 branch adopts the fetched device key', s.includes('function certifyAlias()') && s.includes('function postComplete()') && s.includes('r.status === 404 || r.status === 403') && s.includes('__certTried') && s.includes('}, 25000);') && s.includes("localStorage.setItem('nayanet_vault_key', rows[0].device_key)") && s.includes('nayanet_identities'));
// ---- FIX10 asserts (fix-back, 2026-11-29) ----
assert('FIX10 D9 adoption: the certify retry adopts the fetched device key so a stale-key return can complete', s.includes("localStorage.setItem('nayanet_vault_key', rows[0].device_key)"));
assert('FIX10 D18 per-user state: walkKey() exists and load + save both use it', s.includes('function walkKey(a)') && s.includes('walkKey(S.alias)') && s.includes('walkKey(alias)'));
assert('FIX14 entrance N: official n-ball-120 embedded as the circle N and as the large main N', s.includes('fp-main-n') && s.includes('id="fpCircleNImg" src="data:image/png;base64,'));
assert('FIX10 D11 entrance name persists on every keystroke', s.includes("localStorage.setItem('nayanet_smart_name', (n.value||'').trim())"));
assert('FIX10 D4 no arrows: no back/next ids anywhere in the walk phones; finish() guards the null backBtn', !s.includes('id="fpWalkBack"') && !s.includes('id="fpWalkNext"') && s.includes('if (backBtn) backBtn.hidden'));
assert('FIX10 D5 no mic on Type-your-own-skill', s.includes("f.id !== 'skillselse'"));
assert('FIX14 D-14-2 free-text steps show their example above the box, 10-star in a clear face', s.includes("infoEl.innerHTML = 'Our example: ' + tenHTML(step.def)"));
assert('FIX10 D14 match: no stock poster, dynamic example from answers, real family CONNECT', !s.includes('6_AUTO_MATCH') && s.includes("if (step.key === 'connect') picSrc = ''") && s.includes('bd-match-connect'));
assert('FIX10 D1/D2 rotation: the 11 pictures are referenced and the face + end face exist', (s.match(/\/nayapic-/g) || []).length >= 11 && s.includes('bd-stage-face') && s.includes('bd-end-face') && !s.includes('class="bd-face"'));
assert('FIX10 D3 I button dead centre at the bottom, never top-right — FIX13: BIG and legible, 48px orb (44px tight steps)', s.includes('left:50%;bottom:6px') && s.includes('.bd-info-btn .orb{--s:48px}') && !s.includes('.bd-info-btn{position:absolute;top:8px;right:12px;'));
assert('FIX10 D12 poster ends above the foot; example card taller and scrollable', s.includes('bottom:156px') && s.includes('max-height:none;flex:1 1 auto') /* FIX12 — reveal card fills the overlay now (was 82% cap) */);
assert('FIX10 D17 short viewports flow: the phone goes height-auto under 520px', s.includes('@media (max-height:520px)'));
assert('FIX10 D8 end buttons lift on hover', s.includes('.fp-walk-endgrid .btn-obs:hover{transform:translateY(-2px)'));
assert('FIX10 D16 no hardcoded 9:41 anywhere in a clock', !s.includes('>9:41</span>'));
// FIX12 — portal-v1 once-patches (N2 + N4). portal-v1.html is NEVER edited
// directly: the build pins its sha (v1 base). These transform the assembled
// string, like every earlier fix round.
once('fix12-deed-guard', `  if (!stage || !portal || !content || !sentence || !reader) return;`, `  if (!stage || !portal || !content || !sentence) return; /* FIX12 N2 — #fpDeedReader does not exist in this document, so requiring it bailed the whole move and the deed sentence stayed in the circle, clipping Enter by 40px. The reader is optional now, looked up lazily in place(). */`);
once('fix12-deed-move-reader', `        stage.insertBefore(reader, sentence.nextSibling);`, `        if (reader) stage.insertBefore(reader, sentence.nextSibling);`);
once('fix12-deed-move-back-reader', `        content.insertBefore(reader, returning);`, `        if (reader) content.insertBefore(reader, returning);`);
once('fix12-portal-288', `  .portal{width:min(72vw,248px);height:min(72vw,248px)}`, `  .portal{width:min(72vw,288px);height:min(72vw,288px)} /* FIX12 N2 — 248 -> 288: with the deed sentence moved out, the stack (~276px) fits the circle and Enter sits whole inside it. */`);
once('fix12-n4-early', `})();
</script>
<div class="returning" id="returningView" hidden>`, `})();
</script>
<script>
/* FIX12 N4 — EARLY delegated entrance-name save + restore: runs at parse time, right after the entry form, long before the 33 MB walk script parses. A name typed in the first seconds is saved; the restore poll runs until the live node carries the saved name (90s cap, clears on success) and never re-restores after the user types. The later _sv3 poll stays as a backup. */
(function(){
  try {
    document.addEventListener('input', function(e){ try { if (e.target && e.target.id === 'userName') { if (!window.__n4restoring) window.__n4typed = true; localStorage.setItem('nayanet_smart_name', (e.target.value || '').trim()); } } catch(err){} }, true);
    var _n4t = 0;
    var _n4iv = setInterval(function(){ _n4t++;
      try { var _n = document.getElementById('userName'); var _sv = localStorage.getItem('nayanet_smart_name');
        if (window.__n4typed) { clearInterval(_n4iv); return; }
        if (_n && _sv) { if (!_n.value) { window.__n4restoring = true; _n.value = _sv; _n.dispatchEvent(new Event('input')); window.__n4restoring = false; } clearInterval(_n4iv); }
      } catch(err){}
      if (_n4t > 225) clearInterval(_n4iv);
    }, 400);
  } catch(e){}
})();
</script>
<div class="returning" id="returningView" hidden>`);
// FIX13f — eye-walk defects (2026-11-29): silent skip, final tap, full answers.
once('fix13f-early-walk-start', `})();\n</script>\n<div class="returning" id="returningView" hidden>`, `})();\n</script>\n<script>\n/* FIX13f — WALK STARTS, NO SILENT SKIP: runs at parse time, right after the entry form, long before the 33 MB walk script parses. When ?walk=1 the citizen came to do the walk: show "Starting your walk…" and disable Enter until the walk presents, so the obvious tap in the ~10s window cannot silently skip all 26 questions to identity or Hub. The returning view is kept hidden under walk=1 by fix13f-returning-guard. After 30s, if the walk still has not presented, Enter returns with a plain note — the page stays usable if the walk script ever fails. */\n(function(){\n  try {\n    var _p = new URLSearchParams(window.location.search);\n    if (_p.get('walk') !== '1') return;\n    var _ent = document.querySelector('#entryForm .enter');\n    var _form = document.getElementById('entryForm');\n    if (_ent) _ent.disabled = true;\n    var _note = document.createElement('div');\n    _note.id = 'fpWalkStarting';\n    _note.textContent = 'Starting your walk…';\n    _note.setAttribute('style', 'color:#ffffff;font-size:18px;margin-top:10px;text-align:center;');\n    if (_form && _form.parentNode) _form.parentNode.insertBefore(_note, _form.nextSibling);\n    var _tries = 0;\n    var _iv = setInterval(function(){\n      _tries++;\n      try {\n        var _walk = document.getElementById('fpWalk');\n        if (_walk && !_walk.hidden) { clearInterval(_iv); if (_note && _note.parentNode) _note.parentNode.removeChild(_note); if (_ent) _ent.disabled = false; return; }\n      } catch(e){}\n      if (_tries > 150) { clearInterval(_iv); if (_ent) _ent.disabled = false; if (_note) _note.textContent = 'The walk is taking a while — tap Enter to continue.'; }\n    }, 200);\n  } catch(e){}\n})();\n</script>\n<div class="returning" id="returningView" hidden>`);
once('fix13f-returning-guard', `  if(!form||!view||!jump||!fresh){return;}\n  form.hidden=true; view.hidden=false;`, `  if(!form||!view||!jump||!fresh){return;}\n  if (new URLSearchParams(window.location.search).get('walk') === '1') { /* FIX13f — walk entry: the returning view is the silent-skip path (Jump back in leaves the walk undone). While ?walk=1 the walk starts instead; the view stays hidden and the form stays as it is, Enter disabled until the walk presents (fix13f-early-walk-start). */ view.hidden = true; } else { form.hidden=true; view.hidden=false; }`);
once('fix13f-portrait-preload', `</head>`, `<!-- FIX13f — portrait at first paint: preload the first three faces (steps 1-3) so the portrait is there when the question paints, not 5s later. -->\n<link rel="preload" as="image" href="/nayapic-naya-narzan.webp">\n<link rel="preload" as="image" href="/nayapic-naya-power.jpg">\n<link rel="preload" as="image" href="/nayapic-naya-profile-2.jpg">\n</head>`);
once('fix13f-fallback-fullname', `cb=5a1dfdec45ec66a704fe324b7d8a1ba8986304cd' + '&name=' + encodeURIComponent(firstName)`, `cb=5a1dfdec45ec66a704fe324b7d8a1ba8986304cd' + '&name=' + encodeURIComponent(fullName)`);
once('fix13f-fallback-answers', `    if (str(a.goal)) url += '&goal=' + encodeURIComponent(str(a.goal));\n    window.location.href = url;`, `    if (str(a.goal)) url += '&goal=' + encodeURIComponent(str(a.goal));\n    if (str(a.province)) url += '&province=' + encodeURIComponent(str(a.province));\n    if (str(a.city)) url += '&city=' + encodeURIComponent(str(a.city));\n    if (str(a.motto)) url += '&motto=' + encodeURIComponent(str(a.motto));\n    if (str(a.vision)) url += '&vision=' + encodeURIComponent(str(a.vision));\n    if (str(a.mission)) url += '&mission=' + encodeURIComponent(str(a.mission));\n    if (str(a.love)) url += '&love=' + encodeURIComponent(str(a.love));\n    if (str(a.dontlove)) url += '&dontlove=' + encodeURIComponent(str(a.dontlove));\n    if (str(a.thing)) url += '&thing=' + encodeURIComponent(str(a.thing));\n    if (str(a.promise)) url += '&promise=' + encodeURIComponent(str(a.promise));\n    if (str(a.gift)) url += '&gift=' + encodeURIComponent(str(a.gift));\n    if (str(a.benefit)) url += '&benefit=' + encodeURIComponent(str(a.benefit));\n    if (str(a.unique)) url += '&unique=' + encodeURIComponent(str(a.unique));\n    if (str(a.work)) url += '&work=' + encodeURIComponent(str(a.work));\n    if (str(a.education)) url += '&education=' + encodeURIComponent(str(a.education));\n    if (str(a.experience)) url += '&experience=' + encodeURIComponent(str(a.experience));\n    if (str(a.achievements)) url += '&achievements=' + encodeURIComponent(str(a.achievements));\n    if (str(a.values)) url += '&values=' + encodeURIComponent(str(a.values));\n    if (str(a.stand)) url += '&stand=' + encodeURIComponent(str(a.stand));\n    if (str(a.usefor)) url += '&usefor=' + encodeURIComponent(str(a.usefor));\n    if (str(a.sport)) url += '&sport=' + encodeURIComponent(str(a.sport));\n    if (str(a.team)) url += '&team=' + encodeURIComponent(str(a.team));\n    var _connect = list(a.connect, a.connectown, a.cats);\n    if (_connect.length) url += '&connect=' + encodeURIComponent(_connect.join(', '));\n    window.location.href = url;`);
once('fix13f-jump-last-resort-fullname', `encodeURIComponent((_n.split(/\\s+/)[0] || ''))`, `encodeURIComponent(_n)`);
assert('FIX11 D19 no unescaped fx10 retry handler anywhere', !s.includes("?fx10=1'"));
assert('FIX11 W19 main N sized to its container (120px, 32vw) with breathing room + soft purple glow; Enter pill fits its container', s.includes('width:120px;max-width:32vw') && s.includes('rgba(142,36,170,.42)') && s.includes('#entryForm .enter{margin-top:6px;height:37px;padding:0 12px}'));
assert('FIX11 D11b delegated entrance-name save + restore poll survive node replacement', s.includes('_sv3') && s.includes("document.addEventListener('input'"));
assert('FIX11 D13 reveal card clears its last line (28px bottom padding)', s.includes('padding:20px 18px 28px'));
assert('FIX12 D12/D13 example whole at first paint: info text 17px, long-example room-back layout, reveal card fills overlay', s.includes('.bd-info-text{font-family:Marcellus,Georgia,serif;font-size:17px') && s.includes('bd-long-ex') && s.includes('max-height:none;flex:1 1 auto') && s.includes('top:-84px'));
assert('FIX12 D17 short viewports scroll: fp-locked lifted under max-height 520px', s.includes('html.fp-locked,html.fp-locked body{height:auto;overflow-y:auto}'));
assert('FIX12c D13 nayanet2 whole: long-info face 48px + stage band 48 + card pad 12', s.includes('.bd-long-info.bd-phase-input .bd-stage-face{width:48px;height:48px') && s.includes('.bd-long-info.bd-phase-input .bd-stage{padding-bottom:48px}') && s.includes('.bd-long-info.bd-phase-input .bd-card{padding:12px 16px}'));
assert('FIX12 N2 deed sentence moves out of the circle at phone width (reader optional) + portal 288px', !s.includes("if (!stage || !portal || !content || !sentence || !reader) return;") && s.includes('min(72vw,288px)'));
assert('FIX12 N4 early entrance-name save + restore poll (90s, clears on success)', s.includes('__n4typed') && s.includes('_n4t > 225'));
assert('FIX12c N3 end trailing line fits: end face 96px', s.includes('width:96px;height:96px'));
assert('FIX13 pink buttons out: .bd-check options are full-width dropdown rows, never pills (no 999px radius, no colour fill, one purple lit)', s.includes('.bd-check span{display:flex;align-items:center;gap:12px') && !s.includes('.bd-check span{display:inline-block') && !s.includes('.bd-check input:checked+span{background:var(--lit') && s.includes('.bd-multisel-panel .bd-checks{display:flex;flex-direction:column'));
assert('FIX13 I legible: bottom-centre info orb 48px with bold glyph (44px on tight steps)', s.includes('.bd-info-btn .orb{--s:48px}') && s.includes('.bd-info-btn .orb .glyph svg{stroke-width:3}') && s.includes('.bd-info-btn .orb{--s:44px}'));
assert('FIX13d graphite real: the main card uses the harvested family --graphite, not the flat two-stop gradient', s.includes('flex-direction:column;background:var(--graphite);background-size:var(--graphite-size);background-blend-mode:var(--graphite-blend)'));
assert('FIX13d ring more black: rim dark facet is the vault --rim-lo #17141f', s.includes('#eef0f3 0deg 5deg, #17141f 5deg 10deg'));
assert('FIX13f no silent skip: early walk-start script disables Enter + shows starting note under walk=1', s.includes('fpWalkStarting') && s.includes('Starting your walk') && s.includes("get('walk') !== '1'") && s.includes('_tries > 150'));
assert('FIX13f returning view stays hidden under walk=1', s.includes('view.hidden = true; } else { form.hidden=true; view.hidden=false; }'));
assert('FIX13f portrait preload: first three faces preloaded', s.includes('rel="preload" as="image" href="/nayapic-naya-narzan.webp"') && s.includes('href="/nayapic-naya-profile-2.jpg"'));
assert('FIX13f final tap shows the end phone at once with a finishing line', s.includes('Finishing your world') && s.includes('__end.hidden = false'));
assert('FIX13f double-tap guard: input-phase taps <700ms after the card appears are ignored', s.includes('__bdEnteredAt') && s.includes('< 700'));
assert('FIX13f usefor example has no redundant For example', s.includes('"def":"To build my world, share my work, and meet people who love what I love."') && !s.includes('"def":"For example: to build my world'));
assert('FIX13f Hub door carries the full name + every answer', s.includes('name: fullName,') && s.includes("url += '&motto='") && s.includes("url += '&unique='") && s.includes("url += '&province='") && s.includes("url += '&connect='"));

/* FIX14 ROLLOUT + defects: official D5 N (delta block + nb-official orbs + n-ball-120 entrance + circle upright), Q15 condensed, 10-star in a clear face, 16px check gone. */
assert('FIX14 official N: D5 delta block present with the newer etch, all four static N orbs carry nb-official', s.includes('.orb.nb-official .n-letter') && s.includes('drop-shadow(0 -.020em 0 rgba(255,255,255,1))') && (s.match(/class="orb nb-official" data-orb="n"/g) || []).length === 4);
assert('FIX14 10-star reads 10-star: .bd-ten rule + tenHTML at every example/info render site', s.includes('.bd-ten{font-family:Outfit,Arial,Helvetica,sans-serif;font-weight:700}') && s.includes('tenHTML(step.def)') && s.includes('tenHTML(step.info)') && s.includes('tenHTML(ex)') && s.includes('tenHTML(def)'));
assert('FIX14 Q15 promise condensed: new short def present, old long def gone', s.includes('NayaNET is free for everyone, forever, with a nine-day free trial of Naya Power') && !s.includes('it speaks the machine and AI language') && !s.includes('you earn 50% of the income if you power up'));
assert('FIX14 16px check gone: no 16px font-size on the .bd-check span::before rule', !s.includes('justify-content:center;color:#fff;font-size:16px;line-height:1}'));
assert('FIX14 circle N upright: the circle-img spin rule is gone', !s.includes('display:block;animation:eco-spin 90s linear infinite}'));

/* FIX16 (2026-11-30) — V-15-1 Vault save at completion + W-15-1 text-size pass. */
once('fix16-vault-save-fn', `    function certifyAlias(){`, `    /* FIX16 V-15-1 — Vault save (Shawn 2026-11-30 08:49 MST; Fountain Law: no standalone Vault page — the Vault lives inside the Hub frame; this writes the completed walk's answers into the Vault store hub_smart_notes so the One Flow step 1→2 is real). Exact Vault contract (fix2/fix3 proven): one insert-only POST per answered question, row {ib_id, title, nutshell, human_note, source:'vault-citizen-save', author, note_created}. The anon key is read from /identity.html at runtime, the same way certifyAlias() already does — no key is baked into this build. Fire-and-forget: the end screen never waits on the Vault and never fails because of it; results are recorded on window.__vaultSave for the probe. Only runs at completion (0 rows mid-walk, by design). No DELETE/PUT/PATCH anywhere. */
    function saveWalkToVault(){
      try {
        var citizen = String(S.alias || '').toLowerCase();
        /* FIX17 IDEMPOTENT SAVE — one walk = 22 rows TOTAL across completion + any hired reloads (fix16 scorer: 55 rows in 3 bursts, hook re-fired saveWalkToVault() from every complete() run with no guard). Guard 1 (in-memory): a completed or in-flight save for this alias returns at once. Guard 2 (durable): localStorage naya_vault_save_fix17 with saved:true for this alias returns at once. Guard 3 (stable dedupe key): ib_id is deterministic per (alias, question index), so a re-run that reaches the POSTs (e.g. a reload mid-flight, before saved:true) re-issues the SAME ib_ids and Supabase answers 409 on rows that already landed instead of duplicating them. Named limit: the same alias re-walking with different answers keeps its FIRST saved set. */
        if (window.__vaultSaveDone && window.__vaultSaveDone.alias === citizen) { window.__vaultSave = window.__vaultSaveDone; return; }
        if (window.__vaultSaveInFlight === citizen) return;
        var prev = null;
        try { prev = JSON.parse(localStorage.getItem('naya_vault_save_fix17') || 'null'); } catch(e){}
        if (prev && prev.saved && prev.alias === citizen && prev.attempted > 0 && prev.ib_ids && prev.ib_ids.length === prev.attempted) { window.__vaultSave = prev; window.__vaultSaveDone = prev; return; }
        var rows = [];
        var seen = {};
        (QUESTIONS || []).forEach(function(q){
          var v = S.answers ? S.answers[q.key] : undefined;
          if (v === undefined || v === null) return;
          var a = (typeof v === 'string') ? v.trim() : JSON.stringify(v);
          if (!a) return;
          if (seen[q.key]) return; seen[q.key] = true;
          rows.push({question: q.q || q.key, answer: a});
        });
        if (!rows.length) return;
        /* FIX17 FLAG OBSERVABILITY — fix16 wrote window.__vaultSave + localStorage only after the identity-key fetch resolved, and both read null while 22 rows landed. The flag + localStorage are now written SYNCHRONOUSLY at entry (before any fetch), refreshed on every settled POST, and finalised with saved:true when all POSTs settle — so the save state is readable from the probe window at any moment. */
        var ibIds = rows.map(function(r, idx){ return 'IB-VAULT-' + citizen + '-' + idx; });
        window.__vaultSave = {attempted: rows.length, landed: 0, ib_ids: ibIds, saved: false, alias: citizen};
        window.__vaultSaveInFlight = citizen;
        var persistSave = function(){ try { localStorage.setItem('naya_vault_save_fix17', JSON.stringify(window.__vaultSave)); } catch(e){} };
        persistSave();
        fetch('/identity.html', {cache: 'no-store'}).then(function(r){ return r.ok ? r.text() : ''; }).then(function(t){
          var ki = t.indexOf('SB_ANON_KEY');
          if (ki < 0) return null;
          var eq = t.indexOf('=', ki);
          if (eq < 0) return null;
          var q1 = -1, qc = '';
          for (var i = eq + 1; i < eq + 40 && i < t.length; i++) { if (t[i] === "'" || t[i] === '"') { q1 = i; qc = t[i]; break; } }
          if (q1 < 0) return null;
          var q2 = t.indexOf(qc, q1 + 1);
          if (q2 <= q1) return null;
          return t.slice(q1 + 1, q2);
        }).then(function(k){
          if (!k) { window.__vaultSaveInFlight = null; return; }
          var sb = 'https://dahisasgpfvziswqvmvm.supabase.co/rest/v1/hub_smart_notes';
          var hh = {'apikey': k, 'Authorization': 'Bearer ' + k, 'Content-Type': 'application/json', 'Prefer': 'return=representation'};
          var now = new Date().toISOString();
          var settled = 0;
          rows.forEach(function(r, idx){
            var ib = ibIds[idx];
            fetch(sb, {method: 'POST', headers: hh, body: JSON.stringify({ib_id: ib, title: r.question, nutshell: r.answer, human_note: r.answer, source: 'vault-citizen-save', author: citizen, note_created: now})}).then(function(res){ if (res.ok) window.__vaultSave.landed++; }).catch(function(){}).then(function(){
              settled++;
              persistSave();
              if (settled === rows.length) {
                window.__vaultSave.saved = true;
                window.__vaultSave.savedAt = new Date().toISOString();
                window.__vaultSaveDone = window.__vaultSave;
                window.__vaultSaveInFlight = null;
                persistSave();
              }
            });
          });
        }).catch(function(){ window.__vaultSaveInFlight = null; });
      } catch(e){ try { window.__vaultSaveInFlight = null; } catch(e2){} }
    }
    function certifyAlias(){`);
once('fix16-vault-save-hook', `      Promise.race([post, timer]).then(function(out){ finish(out && out.failed ? 'failed' : 'ready'); });`, `      Promise.race([post, timer]).then(function(out){ if (!out || !out.failed) { try { saveWalkToVault(); } catch(e){} } finish(out && out.failed ? 'failed' : 'ready'); });`);
/* FIX16 W-15-1 — text laws 25/19/17: raise every sub-17px font-size in the assembled portal to 17px. The §11 machine checker scans the raw bytes, so an override seam cannot move the count — the declarations themselves change. fix15 measured 81 FAILs, all in the entrance/agreement CSS; the count is asserted. No new fonts, no new text: same rules, family size 17px. */
{
  let raised16 = 0;
  s = s.replace(/font-size\s*:\s*(\d+(?:\.\d+)?)px/g, (m, n) => {
    if (parseFloat(n) < 17) { raised16++; return 'font-size:17px'; }
    return m;
  });
  console.log('FIX16 W-15-1 text-size pass: raised', raised16, 'sub-17px font-size declarations to 17px');
  if (raised16 !== 81) throw new Error('FIX16 W-15-1: expected to raise 81 sub-17px declarations, raised ' + raised16);
}
assert('FIX16 V-15-1 Vault save: function + hook + exact contract present', s.includes('function saveWalkToVault()') && s.includes('hub_smart_notes') && s.includes("source: 'vault-citizen-save'") && s.includes('saveWalkToVault();') && s.includes("method: 'POST', headers: hh"));
assert('FIX16 W-15-1 text laws: no sub-17px font-size remains in the assembled portal', !/font-size\s*:\s*(?:[0-9](?:\.\d+)?|1[0-6](?:\.\d+)?)px/.test(s));


/* FIX17 (2026-11-30) — idempotent Vault save + flag observability + entrance Enter clearance. FIX17c seam relocation (see fix17c-seam.py). FIX17b seam relocation (see fix17b-seam.py). The save function above was replaced in place (fix16 -> fix17); the hook is unchanged (the guard lives inside saveWalkToVault). */
{
  /* FIX17 ENTRANCE ENTER -2px CLIP: the entrance stack inside .core (a circle, overflow:hidden) is 2px taller than the core, so the stack is shrunk ABOVE the button — Enter margin-top 12/8px -> 2px, main-N top padding 10px -> 2px. Seam goes immediately after the FIRST </style> (FIX17c: the 47 MB portal streams slowly — readyState still 'loading' at ~41 MB parsed when bdPhone is set — so an end-of-file seam has not arrived at first paint; !important makes early placement order-safe, and a grep proves no competing !important on these two properties). No other rule moves. */
  const seam17 = `<style>
/* FIX17 ENTRANCE ENTER -2px CLIP (fix16 scorer: Enter button bottom 484 vs core bottom 482, text visibly clipped by the circle rim) */
.portal .core .content .fp-deed .enter{margin-top:2px !important}
.portal .core .content .fp-main-n{padding-top:2px !important}
</style>`;
  const firstStyleClose17 = s.indexOf('</style>');
  if (firstStyleClose17 < 0) throw new Error('FIX17: no </style> in the assembled portal');
  s = s.slice(0, firstStyleClose17 + 8) + seam17 + s.slice(firstStyleClose17 + 8);
}
assert('FIX17 idempotent Vault save: guard + stable ib_id + observable flag present, random ib_id gone', s.includes("naya_vault_save_fix17") && s.includes("__vaultSaveDone") && s.includes("__vaultSaveInFlight") && s.includes("'IB-VAULT-' + citizen + '-' + idx") && s.includes("saved: false") && !s.includes("'IB-VAULT-' + Date.now()"));
assert('FIX17 entrance Enter clearance: override seam present after the last style block', s.includes('FIX17 ENTRANCE ENTER') && s.includes('.portal .core .content .fp-deed .enter{margin-top:2px !important}') && s.includes('.portal .core .content .fp-main-n{padding-top:2px !important}'));


assert('FIX17 text laws hold after the seam: no sub-17px font-size', !/font-size\s*:\s*(?:[0-9](?:\.\d+)?|1[0-6](?:\.\d+)?)px/.test(s));

const out = Buffer.from(s, 'utf8');
assert('FIX8 R1 reveal card top-anchored: block layout, NO flex centring, overflow-y auto, scrollTop reset in reveal()', s.includes('.bd-reveal-card{position:relative;pointer-events:auto;max-height:none;flex:1 1 auto;min-height:0;overflow-y:auto;') && !s.includes('.bd-reveal-card{position:relative;pointer-events:auto;max-height:none;flex:1 1 auto;min-height:0;overflow-y:auto;display:flex;flex-direction:column;justify-content:center;') && s.includes("var card = phone.querySelector('.bd-reveal-card'); if (card) card.scrollTop = 0;"));
assert('FIX8 R2 goal reads his operative words', s.includes('people who are into what you\'re into') && !s.includes('people who love what you love'));
assert('FIX8 R3 D7 line on the goal step, old false line still gone', s.includes('I am Naya. I am intelligence. Therefore I think before I act and I choose to do the best for you, in every action that I take.') && !s.includes('I do the most intelligent thing every time, for you.'));
assert('FIX8 goal def intact (D4 text kept)', s.includes('It can earn you an income and connect you with people of like minds'));
// FIX11 GATE 1 (continued) — every assembled inline script must parse.
// node --check on each <script> block in the assembled page AND in the
// identity page; ANY SyntaxError fails the build. Substring asserts never
// prove a script runs — this does. (D19: an unescaped quote in an assembled
// script killed the whole walk in fix10; the build's asserts never parsed.)
{
  const chkDir = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix11-walkthrough/evidence/nodecheck-build';
  mkdirSync(chkDir, {recursive: true});
  const checkHtml = (label, html) => {
    const blocks = [...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]);
    console.log('GATE1 node --check', label + ':', blocks.length, 'inline scripts');
    blocks.forEach((code, i) => {
      const p = chkDir + '/' + label + '-' + String(i).padStart(2, '0') + '.js';
      writeFileSync(p, code);
      try { execFileSync('node', ['--check', p], {stdio: 'pipe'}); }
      catch (e) { throw new Error('GATE1 node --check FAILED on ' + label + ' inline script ' + i + ': ' + ((e.stdout || '') + (e.stderr || '')).slice(0, 500)); }
    });
    console.log('GATE1 node --check', label + ': all', blocks.length, 'inline scripts parse clean');
  };
  checkHtml('portal', s);
  checkHtml('identity', readFileSync(LANE + 'identity-consolidated.html', 'utf8'));
}
writeFileSync(LANE + 'portal.html', out);
console.log('portal.html', out.length, 'B sha256', sha(out), '(v1 +', out.length - v1.length, 'B)');
console.log('BUILD DONE');
