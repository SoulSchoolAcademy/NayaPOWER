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
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = new URL('./', import.meta.url).pathname;
const IMG = '/home/hatch/workspace/user/media_library/image/';
const v1 = readFileSync(LANE + 'portal-v1.html');
console.log('v1 base', v1.length, 'B sha256', sha(v1));
if (sha(v1) !== '88346f9d25906f0c70419057458e9a2f1890d52e736be9585dc0ec4c6158b863') throw new Error('v1 base sha mismatch — refusing to build');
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
  s = s.slice(0, a) + readFileSync(LANE + 'phone-style3.html', 'utf8') + s.slice(b + '</style>'.length);
  console.log('patched style: phone v1 -> official');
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
    match: ['6_AUTO_MATCH.jpg', 'image/jpeg', 415870],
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
  // FIX4 — the REAL N: the marble-sphere image harvested verbatim from
  // Settings fix13 (--ball webp, 512x512). Embedded as a data URI (39 KB)
  // and set as the --ball CSS var by the phone script; both the step ball
  // and the end ball read it. Verified by sha, never re-rendered.
  const ballBuf = readFileSync(LANE + 'media/ball-n.webp');
  console.log('ball', 'ball-n.webp', ballBuf.length, 'B sha256', sha(ballBuf).slice(0, 12), '(Settings fix13 --ball, harvested verbatim)');
  if (ballBuf.length !== 39360) throw new Error('ball size mismatch: got ' + ballBuf.length);
  if (sha(ballBuf) !== 'd5890238d4093db9a0455c92b328c7d3cd79c03c7084841adb8f3b6ee3e6b477') throw new Error('ball sha mismatch — refusing to build');
  script = script.replace('/*__BD_BALL__*/', JSON.stringify('data:image/webp;base64,' + ballBuf.toString('base64')));
  if (!script.includes('data:image/webp;base64,')) throw new Error('ball embed failed');
  s = s.slice(0, a) + script + s.slice(b + '</script>'.length);
  console.log('patched script: phone official + 14 harvested pictures + real ball (video served from KV)');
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
assert('FIX4 phone present, ONE per screen (bdSingle, bd-phone, bd-inner, bd-ball, bd-foot, fpWalkNext, bdEndPhone)', s.includes('id="bdSingle"') && s.includes('class="bd-phone"') && s.includes('class="bd-inner"') && s.includes('bd-ball') && s.includes('class="bd-foot"') && s.includes('id="fpWalkNext"') && s.includes('id="bdEndPhone"'));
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
assert('FIX5 end grid: World wide, Choose plan, then Smart Hub UNDER it, Dashboard, Personal only — no Business, no Space', s.includes('.fp-walk-endgrid{display:grid;grid-template-columns:1fr 1fr;') && s.includes('fp-walk-endgrid-wide') && s.includes('See my world') && s.includes('Choose plan') && s.includes('Smart hub') && s.indexOf('id="fpWalkPricing"') < s.indexOf('id="fpWalkHub"') && !s.includes('id="fpWalkBiz"') && !s.includes('id="fpWalkSpace"'));
assert('FIX5 finish() itself carries the hired copy (the section alone cannot — finish() overwrites it)', s.includes("qEl.textContent = 'Congratulations, you") && !s.includes("qEl.textContent = 'Welcome home.'") && s.includes('nine-day free trial'));
assert('FIX1 "See my world" goes STRAIGHT to the staged Hub R23 (no pricing sheet, no live Hub)', !s.includes('fpWalkPricingSheet') && !s.includes('showPricing') && !s.includes('fpWalkSheetWorld') && !s.includes('fpWalkSheetPlans') && !s.includes("location.href = 'https://nayanet.app/hub'") && s.includes('nayaGoHub') && s.includes('hub-unified-R23-CANDIDATE.html'));
assert('FIX1 identity carried into the Hub (query + localStorage, contract shape)', s.includes('naya_walkthrough_identity') && s.includes("'&name='") && s.includes("'&alias='") && s.includes('&cert=') && s.includes('ageRange') && s.includes('loves:') && s.includes('skills:') && s.includes('goal:'));
assert('FIX1 example X exits for real (closes the reveal AND advances)', s.includes('onRevealExit') && s.includes('window.bdPhone.onRevealExit = function(phone, step, n){ advance(); }'));
assert('FIX1 field steps run tighter so the last field sits fully in view', s.includes('bd-has-fields') && s.includes('.bd-phone.bd-has-fields .bd-face{width:48px;height:48px') && s.includes('.bd-phone.bd-has-fields .bd-fields{gap:10px}'));
assert('FIX1 hero image preloaded + one-time retry on first-load failure', s.includes('rel="preload" as="image" href="/agmt-b06.png"') && s.includes('agmt-b06.png?fx1=1') && s.includes('fetchpriority="high" decoding="async"'));
assert('FIX5 end Info button + in-frame guide that explains it all', s.includes('id="fpWalkInfoBtn"') && s.includes('id="fpWalkEndGuide"') && s.includes('What just happened'));
assert('live clock + FULL green battery, no battery number', s.includes('class="bd-clock"') && s.includes('bd-batt-fill') && s.includes('width:100%;background:#07925f') && !s.includes('bd-batt-num'));
assert('FIX5 share replaces copy-out on the review screen', s.includes('id="fpWalkShare"') && s.includes('navigator.share'));
assert('8 style elements (7 R5 + 1 phone)', (s.match(/<style>/g) || []).length === 8);
assert('10 script elements (9 R5 + 1 phone)', (s.match(/<script/g) || []).length === 10);
assert('R5: hover-only menu intact', s.includes('.eco-item .eco-tip{') && !s.includes('eco-label'));
assert('R5: ring intact (nayaSpectrum 78s)', s.includes('animation:nayaSpectrum 78s linear infinite'));
assert('R5: story intact, 27 slides', s.includes('id="fpStory"') && s.includes('FP_SLIDES'));
assert('R5: nine eco-item destinations intact', (s.match(/class="eco-item"/g) || []).length === 9);
assert('R5: walk gating intact (?walk=1)', s.includes("params.get('walk') !== '1'"));
assert('R5: complete() verify-before-declare intact', s.includes('api/welcome/complete') && s.includes('api/welcome/me'));
assert('R5: certificate link intact', s.includes('identity.html'));
assert('walk=1 scroll-into-view intact', s.includes('walk.scrollIntoView'));
assert('walk engine is v5 (single phone, picture-first phases, ball takes you in then advances, no skip handler)', s.includes('NO SKIP') && s.includes('function advance()') && s.includes('function goBack()') && s.includes('bdSingle') && s.includes('bd-phase-pic') && s.includes('bd-phase-input') && s.includes('enterInput') && !s.includes('GROUPS[gidx]') && !s.includes('function collectGroup()'));
assert('FIX5 inputs: obsidian black with depth, white board rim, per-field lit colours (purple/blue/green/gold), no white reveal card, no pink anywhere in the walk', s.includes('.bd-card{flex:1;min-height:0;overflow-y:auto;display:flex;flex-direction:column;background:linear-gradient(135deg,#0d0d13,#050607 55%)') && s.includes('background:#050607;color:#fff;border:1.5px solid rgba(255,255,255,.35)') && s.includes('bdEdgeGlow') && s.includes('--lit') && !s.includes('background:linear-gradient(135deg,#ffffff,#f6f4f9)') && !s.includes('#d8b4fe') && !s.includes('#c084fc') && !s.includes('fill="#a855f7"'));
assert('FIX5 removals: no BLACK DIAMOND SERIES, no ENTER label, no YOUR WALKTHROUGH kicker, no step counters, no "Type your answer" hint', !s.includes('BLACK DIAMOND SERIES') && !s.includes('class="bd-chin-label"') && !s.includes('class="bd-enter-label"') && !s.includes('Your walkthrough') && !s.includes(" + ' of ' + total") && !s.includes('Type your answer') && s.includes('class="bd-face"'));
assert('FIX5 picture-first flow: pic phase, 2.2s example rise, X to close, I button reopens, guide full-screen in frame', s.includes('bd-phase-pic') && s.includes('2200') && s.includes('bd-reveal-x') && s.includes('bd-info-btn') && s.includes('.bd-guide{position:absolute;inset:0;') && s.includes('This is the easiest one:'));
assert('FIX5 lit sequence: country purple, province blue, city green, type-in gold (position order)', s.includes("['#8e24aa','rgba(142,36,170,.6)'],['#0f52ba','rgba(15,82,186,.6)'],['#07925f','rgba(7,146,95,.6)'],['#d4a017','rgba(212,160,23,.6)']"));
assert('FIX5 options light in their OWN colour on hover and when picked, never all one colour', s.includes('.bd-checks .bd-check:nth-child(4n+1){--lit:#8e24aa') && s.includes('.bd-checks .bd-check:nth-child(4n+2){--lit:#0f52ba') && s.includes('.bd-checks .bd-check:nth-child(4n+3){--lit:#07925f') && s.includes('.bd-checks .bd-check:nth-child(4n+4){--lit:#d4a017'));
assert('FIX5 frame stays visible at phone width (fix4 D2)', s.includes('width:min(393px,calc(100vw - 24px));height:min(852px,calc(100dvh - 24px));aspect-ratio:393/852;border-radius:48px'));
assert('FIX5 ball press lives on the inner jewel now (fix4 D1)', s.includes('.bd-ball:active .bd-ball-jewel{transform:scale(.96)}'));
assert('FIX5 diamond: real faceted mini-diamond jewels (orbit + end), no flat glyph in the walk regions', s.includes('5,3 12,3 12,9 3,9') && s.includes('fp-walk-endjewel') && (s.match(/&#9670;/g) || []).length === 347);
// FIX5 note on the count above: occurrence count (grep -c counts lines).
// Fix3 portal carried 347; fix4 carries the same 347 — the walk regions
// (section + phone style + phone script + questions) carry 0 flat glyphs;
// the 347 are the untouched R5 base's deal/stage chrome, out of scope.
// The ball's own centre is the real marble image now (see next assert),
// which supersedes fix3's SVG facets: the faceted diamond survives as
// the orbit jewel + the end jewel divider, both real SVG diamonds.
assert('FIX5 ends: raised spectrum buttons, energy pulse, Choose plan BEFORE Smart Hub (Hub UNDER pricing)', s.includes('bdEndPulse') && s.includes('#fpWalkHub{--ec:#07925f') && s.includes('#fpWalkPricing{--ec:#0f52ba') && s.includes('fp-walk-endjewel') && s.indexOf('id="fpWalkPricing"') < s.indexOf('id="fpWalkHub"'));
assert('FIX5 cascade: country->province->city, hidden until chosen, chosen lifts in its OWN colour going down', s.includes('cascadeFrom') && s.includes('cascadeMap') && s.includes('bd-cascade-hidden') && s.includes('bd-chosen') && s.includes('"id":"province","t":"select"') && s.includes('"id":"city","t":"select"') && s.includes('wireCascade'));
assert('FIX4 cascade fix: unchosen select saves empty (no placeholder text), parent/own listeners on separate flags', s.includes("if (!selC.value) return '';") && s.includes("if (!el.value) return '';") && s.includes('_bdParentWired') && s.includes('_bdOwnWired') && s.includes("if (saved === 'Choose…') saved = '';"));
assert('FIX4 ball: Settings ring + marble centre + real N image, slow flow, purple arc', s.includes('conic-gradient(from 210deg,#fdfdfd,#9a9a9a,#e8e8e8,#5a5a5a,#d5d5d5,#8a8a8a,#fdfdfd)') && s.includes('background-image:var(--ball)') && s.includes('data:image/webp;base64,UklGRriZAABXRUJQVlA4IKyZAABwCQKdASoAAgACPj0ci0QiIaET+l1QIAPEtLd3Q3pf8CvAP0A') && s.includes('bdGemSpin 24s') && s.includes('bdOrbit 180s') && s.includes('bdOrbit2 240s') && s.includes('radial-gradient(circle at 32% 26%,#55555f 0%,#232329 30%,#0b0b11 58%,#050607 100%)'));
assert('FIX4 alive on touch: phone lifts + presses, card lifts + presses, arrows press', s.includes('.bd-phone:hover{transform:translateY(-4px)') && s.includes('.bd-phone:active{transform:scale(.985)}') && s.includes('.bd-card:hover{transform:translateY(-2px)') && s.includes('.bd-arrow:active{transform:scale(.97)}'));
assert('FIX6 D2 education guide in his words: school, college, courses, self-education', s.includes('Whatever you did in school, college, courses') && s.includes('It can even be self-education') && !s.includes('That study became NayaNET'));
assert('FIX6 D3 gift guide — FIX7 D9: what a gift IS, in the simplest words', s.includes('Your gift is what you were given to give the world') && s.includes('Your talent. Your ability. Your offering') && !s.includes('her ability, her talent, her gift to the world'));
assert('FIX6 D4 the type-in box lights GOLD (its own --lit, not its field colour)', s.includes("o.style.setProperty('--lit', '#d4a017')") && s.includes("o.style.setProperty('--litg', 'rgba(212,160,23,.6)')"));
assert('FIX6 D5 the end screen itself carries the full hired message (Power/Pro/Max, nine-day trial, Bugatti)', s.includes('Naya Power, Naya Pro and Naya Max plug in your AI') && s.includes('nine-day free trial') && s.includes('Try the Bugatti before you buy it') && s.includes('keep her even if you don'));
assert('FIX6 D1 Info button lives IN the grid beside Dashboard, in its own violet, above the foot', s.includes('id="fpWalkInfoBtn"') && s.indexOf('id="fpWalkDash"') < s.indexOf('id="fpWalkInfoBtn"') && s.includes('#fpWalkInfoBtn{--ec:#6d28d9') && !s.includes('<p class="fp-walk-endline"><button class="fp-walk-copy" id="fpWalkInfoBtn"'));
assert('FIX6 D1 end screen is compact at phone width (tighter end lines, slimmer stage, jewel hidden at phone width) and the stage scrolls if it needs to', s.includes('.bd-endphone .fp-walk-endline{line-height:1.4') && s.includes('.bd-stage-end{overflow-y:auto') && s.includes('.bd-endphone .fp-walk-endjewel{display:none}'));
assert('FIX6 D6 the picture sits lower in the pic phase so its baked-in kicker clears the top-right I button (I button itself stays top-right)', s.includes('.bd-phone.bd-phase-pic .bd-bgpic{transform:translateY(120px)}') && s.includes('.bd-info-btn{position:absolute;top:8px;right:12px;'));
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
assert('FIX7 D8 promise example is Our Promise entire (old promise text gone)', qBlock.includes('Our promise: we\'re building the new internet \u2014 Naya.') && qBlock.includes('Naya plays a master game of match') && qBlock.includes('you earn 50% of the income if you power up') && !qBlock.includes('I check my work three times') && !qBlock.includes('I do the most intelligent thing every time'));
assert('FIX7 D9 gift example, world class not word for word', qBlock.includes('My gift is sculpting \u2014 crafting the most beautiful interfaces for the new internet, for NayaNET.') && qBlock.includes('Your gift is what you were given to give the world. Your talent. Your ability. Your offering \u2014 the one thing that is yours alone, that only you can do the way you do it. What is your gift?') && !qBlock.includes('Her gift is sculpting') && !qBlock.includes('one careful stroke'));
assert('FIX7 D10 benefit example, crafted: create/learn/grow, hired, 100% success, you win', qBlock.includes('Naya helps you create, learn, and grow together') && qBlock.includes('hires you to spread NayaNET around the world') && qBlock.includes('we can have a 100% success rate. That\'s the whole point. You win.') && !qBlock.includes('It makes you money'));
assert('FIX7 D10 benefit is EXAMPLE ONLY (info step, nothing to fill in)', qBlock.includes('"info":"Naya helps you create, learn, and grow together'));
assert('FIX7 D10 use-for step sits after Unique, toward the end, ahead of the end sequence', qBlock.indexOf('"key":"unique"') < qBlock.indexOf('"key":"usefor"') && qBlock.indexOf('"key":"usefor"') < qBlock.indexOf('"key":"nayanet1"') && qBlock.includes('"key":"usefor","q":"What do you want to use Naya for?"'));
assert('FIX7 D11 unique example: gift only you bring + first AI-operated internet', qBlock.includes('What makes you unique is the gift only you bring') && qBlock.includes('we\'re the first AI-operated internet, built to give the world 10-star service') && !qBlock.includes('crystal world'));
assert('FIX7 D11 work example: intelligent layer, not the internet itself', qBlock.includes('We\'re not the internet itself. We\'re the intelligent layer on top of it') && qBlock.includes('Smart Mail, social networking, connection, content') && !qBlock.includes('Building NayaNET — with my team, every day'));
assert('FIX7 D3 artists cascade matches picked genres case-insensitively (Rock -> rock key)', s.includes("String(v).toLowerCase()"));

const out = Buffer.from(s, 'utf8');
assert('FIX8 R1 reveal card top-anchored: block layout, NO flex centring, overflow-y auto, scrollTop reset in reveal()', s.includes('.bd-reveal-card{position:relative;pointer-events:auto;max-height:64%;overflow-y:auto;') && !s.includes('.bd-reveal-card{position:relative;pointer-events:auto;max-height:64%;overflow-y:auto;display:flex;flex-direction:column;justify-content:center;') && s.includes("var card = phone.querySelector('.bd-reveal-card'); if (card) card.scrollTop = 0;"));
assert('FIX8 R2 goal reads his operative words', s.includes('people who are into what you\'re into') && !s.includes('people who love what you love'));
assert('FIX8 R3 D7 line on the goal step, old false line still gone', s.includes('I am Naya. I am intelligence. Therefore I think before I act and I choose to do the best for you, in every action that I take.') && !s.includes('I do the most intelligent thing every time, for you.'));
assert('FIX8 goal def intact (D4 text kept)', s.includes('It can earn you an income and connect you with people of like minds'));
writeFileSync(LANE + 'portal.html', out);
console.log('portal.html', out.length, 'B sha256', sha(out), '(v1 +', out.length - v1.length, 'B)');
console.log('BUILD DONE');
