// Final family wiring: remove the dead --ball/BD_BALL injection, update the
// header comments, and wire family-orb.css/js into build-official.mjs.
// Run: node apply-family-build.js   (from fix2-walkthrough/evidence/)
const fs = require('fs');
const M = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/';
function rep(file, name, from, to) {
  let s = fs.readFileSync(file, 'utf8');
  const n = s.split(from).length - 1;
  if (n === 0) { console.log('already applied, skipping', name); return; }
  if (n !== 1) throw new Error('REPLACE ' + name + ' in ' + file + ': expected 1, found ' + n);
  s = s.replace(from, to);
  fs.writeFileSync(file, s);
  console.log('replaced', name);
}

// ---- phone-script3.html: the ball paragraph + the dead injection ----
rep(M + 'phone-script3.html', 'script-header-ball',
`   The ball: window.BD_BALL is the REAL marble-sphere image harvested
   verbatim from Settings fix13 (--ball webp, 512x512, sha d5890238...),
   set as the --ball CSS var — the Settings N, same setup, same ball.`,
`   The ball is the FAMILY ORB (family-orb.js): the same marble-sphere
   image, byte-identical to the Settings fix13 stone (sha d5890238...),
   carried inside the family's .marble rule — no --ball var any more.`);
rep(M + 'phone-script3.html', 'remove-BD_BALL',
`window.BD_BALL = /*__BD_BALL__*/;
(function(){
  try { document.documentElement.style.setProperty('--ball', 'url(' + window.BD_BALL + ')'); } catch(e){}
`,
`(function(){
`);

// ---- phone-style3.html: the header's ball paragraph ----
rep(M + 'phone-style3.html', 'style-header-ball',
`   - .bd-ball = Settings .sr-q-n + .sr-gem: brushed aluminum conic ring
    (from 210deg,#fdfdfd,#9a9a9a,#e8e8e8,#5a5a5a,#d5d5d5,#8a8a8a,#fdfdfd),
    black marble centre (radial at 32% 26%, #55555f/#232329/#0b0b11/
    #050607), the REAL marble-sphere image as the spin layer
    (var(--ball), harvested webp, 512x512, sha d5890238...), white
    Marcellus N 62px, gloss ellipse, ENTER label 17px .34em, 48px arrows
    (.sr-q-arrow verbatim). Inside light stays, slowed (spin 24s, orbit
    180s, arc 240s counter-rotating, edge energy eased).
   - The diamond in the middle is the real faceted mini-diamond SVG on the
    orbit and on the end jewel divider (the ball's own centre is the real
    marble image now — the Settings N — which supersedes the SVG facets).`,
`  - .bd-ball = THE FAMILY ORB (FIX2, 2026-11-28): the NayaNET Element
    Family ball, taken verbatim from the locked vault — the same marble
    stone (byte-identical to the Settings fix13 webp, sha d5890238...),
    one checkered rim flowing counter-clockwise, white flow clockwise,
    fixed N glyph, cast shadow + white halo. The old Settings ring /
    spin layer / orbit jewel construction is superseded whole.
  - The end-grid buttons are the family's ONE BUTTON (.btn-obs, obsidian,
    32px N orb set in); the I button is the family info orb, the share
    button the family plus orb, the foot arrows the family chevR orb.
    The boards (.bd-card/.bd-reveal-card/.bd-guide-card) carry the
    family's graphite + flowing edge + board-within-a-board.
  - The diamond in the middle is the real faceted mini-diamond SVG on
    the end jewel divider only (the orbit jewel went with the old ball).`);

// ---- build-official.mjs ----
const B = M + 'build-official.mjs';
// Step 2: family CSS rides the phone style block.
rep(B, 'step2-family-css',
`  s = s.slice(0, a) + readFileSync(LANE + 'phone-style3.html', 'utf8') + s.slice(b + '</style>'.length);
  console.log('patched style: phone v1 -> official');`,
`  // FIX2 FAMILY — the family orb/button/board CSS (family-orb.css, taken
  // verbatim from the locked vault) rides the same <style> block, after
  // the phone style, so the family rules win ties over the phone rules.
  const famCss = readFileSync(LANE + 'family-orb.css', 'utf8');
  console.log('family css', famCss.length, 'B sha256', sha(famCss).slice(0, 12), '(Element Family, locked vault, literal)');
  s = s.slice(0, a) + readFileSync(LANE + 'phone-style3.html', 'utf8') + famCss + s.slice(b + '</style>'.length);
  console.log('patched style: phone v1 -> official + family orb/button/boards');`);
// Step 3: the ball injection is dead (the family's .marble carries the
// stone now) — remove the ballBuf block + the webp check.
rep(B, 'remove-ball-injection',
`  // FIX4 — the REAL N: the marble-sphere image harvested verbatim from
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
  console.log('patched script: phone official + 14 harvested pictures + real ball (video served from KV)');`,
`  // FIX2 FAMILY — the ball injection is GONE: the family's .marble rule
  // (family-orb.css) carries the same stone, byte-identical to the
  // Settings fix13 webp (sha d5890238..., proven by the extraction —
  // see evidence/family-diff-proof.txt). No --ball var any more.
  s = s.slice(0, a) + script + s.slice(b + '</script>'.length);
  // The family orb builder goes in as its own <script>, BEFORE the phone
  // script (so window.NayaOrb exists when the phone script runs) and
  // AFTER the walk section (so its init loop finds the static end-phone
  // orbs at parse time). The phone script starts at a now.
  const famJs = readFileSync(LANE + 'family-orb.js', 'utf8');
  const famTag = '\\n<script>\\n/* FAMILY ORB — NayaNET Element Family, literal (see family-orb.js) */\\n' + famJs + '\\n</script>';
  s = s.slice(0, a) + famTag + s.slice(a);
  console.log('inserted family orb script: family-orb.js', famJs.length, 'B sha256', sha(famJs).slice(0, 12));
  console.log('patched script: phone official + 14 harvested pictures + family orb (video served from KV)');`);
// Script count 11 -> 12.
rep(B, 'script-count-12',
`assert('11 script elements (9 R5 + 1 phone + 1 FIX2 image-retry head script)', (s.match(/<script/g) || []).length === 11);`,
`assert('12 script elements (9 R5 + 1 phone + 1 FIX2 image-retry head script + 1 FIX2 family orb script)', (s.match(/<script/g) || []).length === 12);`);
// Supersede the FIX5 ball-press assert (the jewel is gone; the press is
// the family's bindSurge).
rep(B, 'supersede-ball-press',
`assert('FIX5 ball press lives on the inner jewel now (fix4 D1)', s.includes('.bd-ball:active .bd-ball-jewel{transform:scale(.96)}'));`,
`// FIX2 FAMILY SUPERSEDES FIX5's ball press: the inner jewel is gone —
// the press lives on the family orb (bindSurge: .pressing + ripple).
assert('FIX2 FAMILY ball press: family surge, no jewel press rule', !s.includes('.bd-ball:active .bd-ball-jewel') && s.includes('.orb.pressing') && s.includes('bindSurge'));`);
// Update the FIX5 diamond comment (the orbit jewel is gone).
rep(B, 'diamond-comment',
`// The ball's own centre is the real marble image now (see next assert),
// which supersedes fix3's SVG facets: the faceted diamond survives as
// the orbit jewel + the end jewel divider, both real SVG diamonds.`,
`// The ball's own centre is the real marble image now (see next assert),
// which supersedes fix3's SVG facets: the faceted diamond survives as
// the end jewel divider only — the orbit jewel went with the old ball
// (FIX2 FAMILY: no gem, no diamond on top of any ball, per the family).`);
// Supersede the FIX5 ends assert (spectrum buttons + pulse are gone).
rep(B, 'supersede-ends',
`assert('FIX5 ends: raised spectrum buttons, energy pulse, Choose plan BEFORE Smart Hub (Hub UNDER pricing)', s.includes('bdEndPulse') && s.includes('#fpWalkHub{--ec:#07925f') && s.includes('#fpWalkPricing{--ec:#0f52ba') && s.includes('fp-walk-endjewel') && s.indexOf('id="fpWalkPricing"') < s.indexOf('id="fpWalkHub"'));`,
`// FIX2 FAMILY SUPERSEDES FIX5's ends: the spectrum buttons + energy
// pulse are gone — the grid buttons are the family's ONE BUTTON (.btn-obs,
// obsidian, 32px N orb). Order unchanged: Choose plan BEFORE Smart Hub.
assert('FIX2 FAMILY ends: one obsidian button, Choose plan BEFORE Smart Hub (Hub UNDER pricing)', !s.includes('bdEndPulse') && !s.includes('#fpWalkHub{--ec:') && s.includes('.btn-obs{') && s.includes('fp-walk-endjewel') && s.indexOf('id="fpWalkPricing"') < s.indexOf('id="fpWalkHub"'));`);
// Supersede the FIX4 ball assert (Settings ring construction is gone).
rep(B, 'supersede-fix4-ball',
`assert('FIX4 ball: Settings ring + marble centre + real N image, slow flow, purple arc', s.includes('conic-gradient(from 210deg,#fdfdfd,#9a9a9a,#e8e8e8,#5a5a5a,#d5d5d5,#8a8a8a,#fdfdfd)') && s.includes('background-image:var(--ball)') && s.includes('data:image/webp;base64,UklGRriZAABXRUJQVlA4IKyZAABwCQKdASoAAgACPj0ci0QiIaET+l1QIAPEtLd3Q3pf8CvAP0A') && s.includes('bdGemSpin 24s') && s.includes('bdOrbit 180s') && s.includes('bdOrbit2 240s') && s.includes('radial-gradient(circle at 32% 26%,#55555f 0%,#232329 30%,#0b0b11 58%,#050607 100%)'));`,
`// FIX2 FAMILY SUPERSEDES FIX4's ball: the Settings ring / spin layer /
// orbit construction is gone — the ball is the family orb, carrying the
// SAME marble (the webp prefix below is the family's .marble rule now).
assert('FIX2 FAMILY ball: the family orb, same marble stone', !s.includes('conic-gradient(from 210deg,#fdfdfd,#9a9a9a,#e8e8e8,#5a5a5a,#d5d5d5,#8a8a8a,#fdfdfd)') && !s.includes('background-image:var(--ball)') && s.includes('data:image/webp;base64,UklGRriZAABXRUJQVlA4IKyZAABwCQKdASoAAgACPj0ci0QiIaET+l1QIAPEtLd3Q3pf8CvAP0A') && s.includes('.orb .marble{') && s.includes('class="orb" data-orb="n"') && !s.includes('bdGemSpin') && !s.includes('bdOrbit'));`);
// Supersede the FIX4 alive-on-touch assert (arrows press via family now).
rep(B, 'supersede-alive',
`assert('FIX4 alive on touch: phone lifts + presses, card lifts + presses, arrows press', s.includes('.bd-phone:hover{transform:translateY(-4px)') && s.includes('.bd-phone:active{transform:scale(.985)}') && s.includes('.bd-card:hover{transform:translateY(-2px)') && s.includes('.bd-arrow:active{transform:scale(.97)}'));`,
`// FIX2 FAMILY SUPERSEDES FIX4's alive-on-touch for the arrows: the foot
// arrows press via the family orb (.pressing), not a :active rule of
// their own. Phone + card lifts are unchanged.
assert('FIX2 FAMILY alive on touch: phone lifts + presses, card lifts, arrows press via the family orb', s.includes('.bd-phone:hover{transform:translateY(-4px)') && s.includes('.bd-phone:active{transform:scale(.985)}') && s.includes('.bd-card:hover{transform:translateY(-2px)') && !s.includes('.bd-arrow:active{transform:scale(.97)}') && s.includes('.orb.pressing'));`);
// New FIX2-family asserts, after the FIX2 image-retry assert.
rep(B, 'family-asserts',
`assert('FIX2 every image gets one retry (error listener + pageshow + load sweeps)', s.includes('fx2=1') && s.includes('pageshow') && s.includes("tagName==='IMG'"));`,
`assert('FIX2 every image gets one retry (error listener + pageshow + load sweeps)', s.includes('fx2=1') && s.includes('pageshow') && s.includes("tagName==='IMG'"));
assert('FIX2 FAMILY orb builder present: GLYPHS + makeOrb + buildOrbs + NayaOrb', s.includes('function makeOrb') && s.includes('var GLYPHS = {') && s.includes('function buildOrbs') && s.includes('window.NayaOrb = {') && s.includes('buildOrbs(document)'));
assert('FIX2 FAMILY orbs in the walk: ball + info + plus + chevR + 6 grid N orbs', (s.match(/data-orb="n"/g) || []).length >= 7 && s.includes('data-orb="info"') && s.includes('data-orb="plus"') && (s.match(/data-orb="chevR"/g) || []).length === 2 && (s.match(/btn-obs/g) || []).length >= 6);
assert('FIX2 FAMILY no old ball/icon construction anywhere', !s.includes('bd-ball-jewel') && !s.includes('bd-ball-spin') && !s.includes('bd-ball-n') && !s.includes('bd-orbit') && !s.includes('bd-spun') && !s.includes('ORBIT_JEWEL') && !s.includes('--ball') && !s.includes('BD_BALL'));
assert('FIX2 FAMILY boards: graphite + flowing edge + inner board on all three cards', s.includes('.bd-card, .bd-reveal-card, .bd-guide-card{') && s.includes('var(--graphite)') && s.includes('animation:edgeFlow 16s linear infinite') && s.includes('inset:9px; border-radius:18px'));`);
console.log('all build edits applied');
