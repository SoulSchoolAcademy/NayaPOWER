// Walkthrough-alignment FIX2b — Element Family application (Portal +
// Certificate lane) + the Portal "Read the agreement" bottom link.
// Base: portal-fix2.html (sha 3ad4ef89...) and identity-fix2.html
// (sha 924fa4a2...) as built by build-fix2.mjs — all FIX2 defect fixes
// already in. This pass ADDS, on top of them:
//   FAMILY (Shawn's scope expansion, voice call 2026-11-28 ~15:55 MST):
//   work ONLY from the locked vault file; every family piece is a
//   byte-exact slice of it (see harvest-family.mjs + proof file).
//   - vault fonts link (Cinzel/Manrope/Marcellus) + vault :root vars
//     (orb material) injected BEFORE the page's own styles, so the
//     page's own values win any duplicate var.
//   - vault component rules (.orb anatomy + .n-letter + keyframes,
//     .btn-obs + hover/active, .enter-btn) injected AFTER the page's
//     last </style>, so the family pieces render as the family renders
//     them.
//   - vault factory JS (GLYPHS, svgFor, orbHTML, fillOrb, makeOrb,
//     bindTilt, surge, bindSurge, hexA, paintOrb, COLOR_FOR, data-orb
//     fill loop) injected as the last script in <body>.
//   - Portal: red N becomes the family orb (Crimson, 56px, N-letter,
//     surge + tilt) built by makeOrb; the old <img> stays in the DOM
//     (hidden) so the page's src-copy code still runs. Both .enter
//     buttons become family obsidian buttons (btn-obs + leading
//     data-orb="enter" orb).
//   - Certificate: ENTER becomes the family enter-btn (enter-btn +
//     leading data-orb="enter" orb).
//   - DELIBERATE NON-APPLICATIONS (sense-checked, recorded):
//     * cert clock digits (.dtile, 26px) are NOT converted to family
//       .tile (52x64) — that would double the clock row and break the
//       live-time line. The cert's digit tiles are its own settled law.
//     * cert plaque / .cert-line rows are NOT re-skinned as family
//       .board/.panel — the plaque is an already-established page
//       piece (FIX1 passed it); the literal-use law keeps it.
//   GLUE (mine, minimal, only to compose family pieces into the pages'
//   established layout — not family pieces themselves):
//   - #entryForm .enter.btn-obs stays block-centered in the form
//     (the family button is inline-flex; margin:auto needs a block
//     box to centre it).
//   - #enterBtn.enter-btn centres its orb+ENTER group in the
//     full-width door, and its .ab-face follows the pill radius.
//   READ-AGREEMENT LINK (Shawn, voice call 2026-11-28 ~16:10-16:11 MST,
//   screenshot 4efcfd40... received, hold lifted): the bottom link
//   "Read the agreement ✦" was REMOVED from the staged Portal in an
//   earlier round (B2 — "the bottom agreement button is gone") while
//   it still shows on the live Portal. It is RESTORED in the botbar,
//   under "Create. Connect. Grow with us.", as a plain link to staged
//   /agreement (the video page) — link only, nothing embedded.
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
const sha = b => createHash('sha256').update(b).digest('hex');
const DIR = new URL('./', import.meta.url).pathname;

const varsCss = readFileSync(DIR + 'family-vars.css', 'utf8');
const compCss = readFileSync(DIR + 'family-components.css', 'utf8');
const factoryJs = readFileSync(DIR + 'family-harvest.js', 'utf8');
// Fonts link block: the exact 3 tags, re-sliced from the proof-verified
// harvest (stored alongside the harvest outputs for the build to use).
const fontsBlock = '<link rel="preconnect" href="https://fonts.googleapis.com" />\n    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />\n    <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700&family=Manrope:wght@400;500;600;700;800&family=Marcellus&display=swap" rel="stylesheet" />';

const GLUE_PORTAL = `/* FIX2b GLUE (not a family piece — composition only): the family
   button is inline-flex, so margin:auto cannot centre it in the plain
   block form; a block flex box with auto margins keeps the page's
   established centring. The Jump button needs none: its parent
   .returning is flex-column align-items:center. */
#entryForm .enter.btn-obs{display:flex;margin-left:auto;margin-right:auto;}`;
const GLUE_IDENTITY = `/* FIX2b GLUE (not a family piece — composition only): the family
   ENTER is orb-led and left-flowing, but the certificate door is
   full-width, so its orb+ENTER group is centred in the door; the
   .ab-face gloss follows the pill radius instead of its old 11px. */
#enterBtn.enter-btn{justify-content:center;}
#enterBtn.enter-btn .ab-face{border-radius:999px;}`;

const WIRING_PORTAL = `
/* FIX2b WIRING (glue): the red N becomes the family orb, built by the
   harvested makeOrb — Crimson, 56px, Marcellus N-letter, surge + tilt.
   The old <img> stays in the DOM (hidden) so the page's src-copy code
   (last script: ball.src -> fpCircleNImg.src) still runs untouched. */
(function(){
  var nBtn = document.getElementById('fpCircleN');
  var img = document.getElementById('fpCircleNImg');
  if (nBtn && img && !nBtn.querySelector('.orb')) {
    img.style.display = 'none';
    var orb = makeOrb('<span class="n-letter">N</span>', 56);
    orb.setAttribute('data-theme', 'crimson');
    paintOrb(orb, '#fb4d5e');
    orb.style.setProperty('--accent-deep', '#991b2e');
    orb.style.setProperty('--under', 'rgba(251,77,94,.45)');
    nBtn.insertBefore(orb, img);
    bindSurge(nBtn, orb);
    bindTilt(nBtn, orb);
  }
})();`;

function compileAll(html, label) {
  const blocks = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  let bad = [];
  blocks.forEach((code, i) => { try { new vm.Script(code); } catch (e) { bad.push(i + ': ' + e.message); } });
  return {n: blocks.length, bad};
}

// ============================== PORTAL ==============================
const pBase = readFileSync(DIR + 'portal-fix2.html');
const pBaseSha = sha(pBase);
if (pBaseSha !== '3ad4ef89af7fc31f03e0a9c65007afe3811b7560d37f367ee09d0005dc3ae72e')
  throw new Error('portal-fix2 sha mismatch (base moved?): ' + pBaseSha);
let p = pBase.toString('utf8');
const pcount = (sub) => p.split(sub).length - 1;
const prep = (oldS, newS, n, label) => {
  const c = p.split(oldS).length - 1;
  if (c !== n) throw new Error(label + ': expected ' + n + ' occurrence(s), found ' + c + ' :: ' + oldS.slice(0, 90));
  p = p.split(oldS).join(newS);
};

// Fonts + vars BEFORE the page's first <style> (page values win duplicates).
{
  const i = p.indexOf('<style>');
  if (i < 0) throw new Error('portal: no <style>');
  p = p.slice(0, i) + fontsBlock + '\n    <style>/* FAMILY VARS — vault :root verbatim (harvest-family.mjs proof) */\n' + varsCss + '</style>\n    ' + p.slice(i);
}
// Family component rules AFTER the page's last </style>.
{
  const i = p.lastIndexOf('</style>');
  if (i < 0) throw new Error('portal: no </style>');
  const j = i + '</style>'.length;
  p = p.slice(0, j) + '\n<style>/* FAMILY COMPONENTS — vault rules verbatim (harvest-family.mjs proof) */\n' + compCss + '</style>\n<style>' + GLUE_PORTAL + '</style>' + p.slice(j);
}
// Family factory + red-N wiring as the last script before </body>.
{
  const i = p.lastIndexOf('</body>');
  if (i < 0) throw new Error('portal: no </body>');
  p = p.slice(0, i) + '<script>/* FAMILY FACTORY — vault JS verbatim (harvest-family.mjs proof) */\n' + factoryJs + WIRING_PORTAL + '\n</script>\n' + p.slice(i);
}
// Enter buttons -> family obsidian buttons with leading enter orbs.
prep('<button class="enter" type="submit">Enter NayaNET →</button>',
  '<button class="enter btn-obs" type="submit"><span class="orb" data-orb="enter"></span>Enter NayaNET →</button>',
  1, 'P-enter-submit');
prep('<button class="enter" type="button" id="jumpBackIn">Jump back in &rarr;</button>',
  '<button class="enter btn-obs" type="button" id="jumpBackIn"><span class="orb" data-orb="enter"></span>Jump back in &rarr;</button>',
  1, 'P-enter-jump');
// "Read the agreement ✦" bottom link, restored in the botbar -> staged /agreement.
prep('<footer class="botbar">Create. Connect. Grow with us.<a class="ncorner ncorner-left"',
  '<footer class="botbar">Create. Connect. Grow with us.<a class="fp-read-agreement" href="/agreement" style="display:block;text-align:center;color:#fff;font-weight:700;font-size:14px;line-height:1.5;text-decoration:none;padding-top:2px">Read the agreement &#10022;</a><a class="ncorner ncorner-left"',
  1, 'P-read-agreement');

const passert = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) process.exitCode = 1; };
passert('base is the FIX2 portal (3ad4ef89...)', pBaseSha.startsWith('3ad4ef89'));
passert('FAMILY: vault fonts link present once', pcount('family=Cinzel') === 1);
passert('FAMILY: vault :root vars present (core-hi)', pcount('--core-hi:#3a3548') === 1);
passert('FAMILY: orb CSS present (.orb .marble webp)', pcount('.orb .marble{') === 1 && p.includes('data:image/webp;base64,UklGRriZAABXRUJQVlA4IKyZAABwCQKdASo'));
passert('FAMILY: .btn-obs + hover/active present', pcount('.btn-obs{\n') === 1 && pcount('.btn-obs:hover{') === 1 && pcount('.btn-obs:active{') === 1);
passert('FAMILY: factory JS present (GLYPHS + fill loop)', pcount('var GLYPHS = {') === 1 && pcount("document.querySelectorAll('[data-orb]')") === 1);
passert('FAMILY: red-N wiring present (makeOrb 56 crimson)', p.includes("makeOrb('<span class=\"n-letter\">N</span>', 56)") && p.includes("orb.setAttribute('data-theme', 'crimson')"));
passert('FAMILY: two enter buttons are btn-obs with enter orbs', pcount('class="enter btn-obs"') === 2 && pcount('data-orb="enter"') === 2);
passert('FAMILY: glue keeps the form button centred', p.includes('#entryForm .enter.btn-obs{display:flex;margin-left:auto;margin-right:auto;}'));
passert('READ-AGREEMENT: link restored once, href /agreement', pcount('class="fp-read-agreement" href="/agreement"') === 1 && pcount('Read the agreement &#10022;') === 1);
passert('READ-AGREEMENT: link sits in the botbar under the motto', p.includes('<footer class="botbar">Create. Connect. Grow with us.<a class="fp-read-agreement"'));
passert('kept: FIX2 D1 staged Hub R23', p.includes('function fpStagedHubUrl(name, alias, cert)') && pcount("window.location.href = 'https://nayanet.app/hub'") === 0);
passert('kept: caption OFF (aria-label only)', pcount('class="fp-circle-n-label"') === 0 && pcount('The Collective Agreement — the red N') === 1);
passert('kept: greeting names the person', p.includes('var _who=name||alias;'));
passert('kept: corners bottom-anchored', p.includes('bottom:8px;'));
passert('kept: red-N button + img in DOM (img hidden at runtime)', p.includes('id="fpCircleN"') && p.includes('id="fpCircleNImg"'));
{
  const c = compileAll(p, 'portal');
  passert('all ' + c.n + ' portal inline scripts compile (vm.Script)', c.bad.length === 0);
  if (c.bad.length) console.log('  COMPILE FAILURES: ' + c.bad.join(' | '));
}
const pOut = Buffer.from(p, 'utf8');
writeFileSync(DIR + 'portal-fix2.html', pOut);
console.log('portal-fix2.html', pOut.length, 'B sha256', sha(pOut));

// ============================ CERTIFICATE ============================
const iBase = readFileSync(DIR + 'identity-fix2.html');
const iBaseSha = sha(iBase);
if (iBaseSha !== '924fa4a2315a705d30348253ee07ec6d07c313b695d04f9c038465d5342f09b6')
  throw new Error('identity-fix2 sha mismatch (base moved?): ' + iBaseSha);
let s = iBase.toString('utf8');
const icount = (sub) => s.split(sub).length - 1;
const irep = (oldS, newS, n, label) => {
  const c = s.split(oldS).length - 1;
  if (c !== n) throw new Error(label + ': expected ' + n + ' occurrence(s), found ' + c + ' :: ' + oldS.slice(0, 90));
  s = s.split(oldS).join(newS);
};
{
  const i = s.indexOf('<style>');
  if (i < 0) throw new Error('identity: no <style>');
  s = s.slice(0, i) + fontsBlock + '\n    <style>/* FAMILY VARS — vault :root verbatim (harvest-family.mjs proof) */\n' + varsCss + '</style>\n    ' + s.slice(i);
}
{
  const i = s.lastIndexOf('</style>');
  if (i < 0) throw new Error('identity: no </style>');
  const j = i + '</style>'.length;
  s = s.slice(0, j) + '\n<style>/* FAMILY COMPONENTS — vault rules verbatim (harvest-family.mjs proof) */\n' + compCss + '</style>\n<style>' + GLUE_IDENTITY + '</style>' + s.slice(j);
}
{
  const i = s.lastIndexOf('</body>');
  if (i < 0) throw new Error('identity: no </body>');
  s = s.slice(0, i) + '<script>/* FAMILY FACTORY — vault JS verbatim (harvest-family.mjs proof) */\n' + factoryJs + '\n</script>\n' + s.slice(i);
}
// ENTER door -> family enter-btn with leading enter orb (orb is a direct
// child of the button, before .ab-content, so the row is orb + ENTER;
// .ab-face is absolute, out of the flex flow).
irep('<button type="button" class="activate-btn" id="enterBtn" onclick="activateAndRedirect()">',
  '<button type="button" class="activate-btn enter-btn" id="enterBtn" onclick="activateAndRedirect()">',
  1, 'I-enter-class');
irep('<span class="ab-face" aria-hidden="true"></span>\n          <span class="ab-content">',
  '<span class="ab-face" aria-hidden="true"></span><span class="orb" data-orb="enter"></span>\n          <span class="ab-content">',
  1, 'I-enter-orb');

const iassert = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) process.exitCode = 1; };
iassert('base is the FIX2 identity (924fa4a2...)', iBaseSha.startsWith('924fa4a2'));
iassert('FAMILY: vault fonts link present once', icount('family=Cinzel') === 1);
iassert('FAMILY: vault :root vars present (core-hi)', icount('--core-hi:#3a3548') === 1);
iassert('FAMILY: orb CSS present (.orb .marble webp)', icount('.orb .marble{') === 1);
iassert('FAMILY: .enter-btn present', icount('.enter-btn{\n') === 1);
iassert('FAMILY: factory JS present (GLYPHS + fill loop)', icount('var GLYPHS = {') === 1 && icount("document.querySelectorAll('[data-orb]')") === 1);
iassert('FAMILY: ENTER is enter-btn with one enter orb', icount('class="activate-btn enter-btn"') === 1 && icount('data-orb="enter"') === 1);
iassert('FAMILY: glue centres the door group + pill face', s.includes('#enterBtn.enter-btn{justify-content:center;}') && s.includes('#enterBtn.enter-btn .ab-face{border-radius:999px;}'));
iassert('kept: 7a walkthroughEntryUrl carries &cert=', s.includes("if (cert) url += '&cert=' + encodeURIComponent(cert);"));
iassert('kept: storeCertNo writes nayanet_smart_cert', s.includes("localStorage.setItem('nayanet_smart_cert', s);"));
iassert('kept: clock digit tiles untouched (26px dtile, no .tile)', icount('class="dtile tile"') === 0 && s.includes('.cert-live-date .dtile { display: inline-flex'));
iassert('kept: no Jump back in / INSTALL APP', !s.includes('Jump back in') && !s.includes('INSTALL APP'));
{
  const c = compileAll(s, 'identity');
  iassert('all ' + c.n + ' certificate inline scripts compile (vm.Script)', c.bad.length === 0);
  if (c.bad.length) console.log('  COMPILE FAILURES: ' + c.bad.join(' | '));
}
const iOut = Buffer.from(s, 'utf8');
writeFileSync(DIR + 'identity-fix2.html', iOut);
console.log('identity-fix2.html', iOut.length, 'B sha256', sha(iOut));
