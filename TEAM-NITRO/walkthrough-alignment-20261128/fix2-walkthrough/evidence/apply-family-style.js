// Apply the Element Family to phone-style3.html (FIX2 family update).
// Each replacement is asserted exactly-once; the script fails loudly otherwise.
// Run: node apply-family-style.js   (from fix2-walkthrough/evidence/)
const fs = require('fs');
const P = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/phone-style3.html';
let s = fs.readFileSync(P, 'utf8');
function rep(name, from, to) {
  const n = s.split(from).length - 1;
  if (n !== 1) throw new Error('REPLACE ' + name + ': expected 1 occurrence, found ' + n);
  s = s.replace(from, to);
  console.log('replaced', name);
}

// 1. I BUTTON — the family info orb (data-orb="info", 36px). The old italic-i
//    disc goes; press lives on the family orb (bindSurge), not :hover/:active.
rep('info-btn',
`.bd-info-btn{position:absolute;top:8px;right:12px;z-index:6;width:36px;height:36px;border-radius:50%;background:radial-gradient(circle at 32% 28%,#3a3a42,#050607 70%);border:1.5px solid rgba(255,255,255,.9);color:#fff;font-family:Georgia,serif;font-style:italic;font-weight:700;font-size:20px;line-height:1;display:flex;align-items:center;justify-content:center;cursor:pointer;box-shadow:0 6px 14px rgba(0,0,0,.65),0 0 14px rgba(255,255,255,.35),inset 0 1px 0 rgba(255,255,255,.4);transition:transform .1s,box-shadow .3s ease}
.bd-info-btn:hover{transform:translateY(-2px);box-shadow:0 8px 16px rgba(0,0,0,.65),0 0 20px rgba(255,255,255,.5),inset 0 1px 0 rgba(255,255,255,.4)}
.bd-info-btn:active{transform:scale(.95)}`,
`/* FIX2 FAMILY — the I button is the family info orb (data-orb="info"):
   the same ball as the N, 36px, carrying the info glyph. The old italic-i
   disc is gone; the press lives on the family orb (bindSurge), never on
   a :hover/:active rule of its own. */
.bd-info-btn{position:absolute;top:8px;right:12px;z-index:6;width:36px;height:36px;border:none;background:none;padding:0;cursor:pointer;display:flex;align-items:center;justify-content:center}
.bd-info-btn .orb{--s:36px}`);

// 2. ARROWS — the family chevR orb (36px). Back flips the glyph (scaleX(-1)):
//    the family carries chevR only; the mirror is the standard back use.
rep('arrows',
`.bd-arrow{flex:0 0 auto;width:48px;height:48px;min-width:0;padding:0;border-radius:50%;background:#050607;border:1.5px solid rgba(255,255,255,.65);color:#fff;font-size:28px;line-height:1;display:flex;align-items:center;justify-content:center;cursor:pointer;box-shadow:0 8px 20px rgba(0,0,0,.6);transition:transform .1s,box-shadow .3s ease,border-color .3s ease}
.bd-arrow:hover{transform:translateY(-2px);box-shadow:0 12px 24px rgba(0,0,0,.6),0 0 22px rgba(142,36,170,.55);border-color:#8e24aa}
.bd-arrow:active{transform:scale(.97)}`,
`/* FIX2 FAMILY — the foot arrows are the family chevR orb (36px): the same
   ball, the chevron glyph. Back mirrors it (scaleX(-1)) — the family
   carries chevR only, and the mirror is the standard back use. The press
   lives on the family orb (bindSurge). */
.bd-arrow{flex:0 0 auto;width:48px;height:48px;min-width:0;padding:0;border:none;background:none;cursor:pointer;display:flex;align-items:center;justify-content:center}
.bd-arrow .orb{--s:36px}
.bd-chev-flip .orb .glyph svg{transform:scaleX(-1)}`);

// 3. BALL — the family orb IS the ball now. The Settings fix13 construction
//    (aluminum conic ring, spin layer, Marcellus N, orbit ring + jewel,
//    bdFloaty/bdSpin/bdOrbit/bdOrbit2/bdGemSpin) is superseded whole: the
//    family's orb carries the same marble (byte-identical stone, see the
//    extraction proof), the one checkered rim, the white flow, the fixed N.
//    The float stays, on the BUTTON (the family's orb owns its own transform).
rep('ball',
`/* FIX4 — THE BALL, Settings .sr-q-n + .sr-gem verbatim: brushed aluminum
   ring, black marble centre, the REAL marble-sphere image spinning slow
   (var(--ball), 24s), white Marcellus N, gloss. The purple arc flowing
   around the edge is the second ring (::before, 240s counter-rotating)
   and the orbit ring with the real mini-diamond jewel — edge energy eased
   a little, inside light kept and slowed, never killed. */
.bd-ball{flex:0 0 auto;width:132px;height:132px;min-width:0;max-width:none;padding:6px;border:none;border-radius:50%;background:conic-gradient(from 210deg,#fdfdfd,#9a9a9a,#e8e8e8,#5a5a5a,#d5d5d5,#8a8a8a,#fdfdfd);box-shadow:0 14px 28px rgba(0,0,0,.75),0 0 26px rgba(142,36,170,.5),inset 0 2px 4px rgba(255,255,255,.9);cursor:pointer;display:inline-flex;align-items:center;justify-content:center;position:relative;transition:transform .1s,box-shadow .3s ease;animation:bdFloaty 5.5s ease-in-out infinite}
@keyframes bdFloaty{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}
.bd-ball::before{content:"";position:absolute;inset:-11px;border-radius:50%;padding:1.5px;background:conic-gradient(from 0deg,transparent 0deg,rgba(142,36,170,.85) 40deg,transparent 90deg,transparent 180deg,rgba(142,36,170,.4) 220deg,transparent 270deg);-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);mask-composite:exclude;animation:bdOrbit2 240s linear infinite reverse;pointer-events:none}
@keyframes bdOrbit2{from{transform:rotate(0)}to{transform:rotate(360deg)}}
.bd-ball:hover{transform:translateY(-2px);box-shadow:0 18px 32px rgba(0,0,0,.75),0 0 36px rgba(142,36,170,.65),inset 0 2px 4px rgba(255,255,255,.9)}
.bd-ball:active{transform:scale(.97)}
/* FIX5 — fix4 D1: the float animation owns the ball's transform, so :active
   on the ball never rendered. The press now lives on the inner jewel,
   which the animation does not own — the ball visibly depresses. */
.bd-ball:active .bd-ball-jewel{transform:scale(.96)}
.bd-ball-jewel{transition:transform .1s ease}
.bd-orbit{position:absolute;inset:-5px;border-radius:50%;border:1.5px solid rgba(142,36,170,.38);animation:bdOrbit 180s linear infinite;pointer-events:none}
.bd-orbit-jewel{position:absolute;top:-7px;left:50%;margin-left:-7px;width:14px;height:14px;filter:drop-shadow(0 0 6px rgba(142,36,170,.9))}
.bd-orbit-jewel svg{display:block;width:14px;height:14px}
@keyframes bdOrbit{from{transform:rotate(0)}to{transform:rotate(360deg)}}
.bd-ball-jewel{width:120px;height:120px;border-radius:50%;position:relative;overflow:hidden;display:block;background:radial-gradient(circle at 32% 26%,#55555f 0%,#232329 30%,#0b0b11 58%,#050607 100%);box-shadow:0 0 0 2px rgba(255,255,255,.25),0 14px 28px rgba(0,0,0,.7)}
.bd-ball-spin{position:absolute;inset:-25%;border-radius:50%;background-color:#050607;background-image:var(--ball);background-size:cover;background-position:center;background-repeat:no-repeat;animation:bdGemSpin 24s linear infinite}
@keyframes bdGemSpin{from{transform:rotate(0)}to{transform:rotate(360deg)}}
.bd-ball-jewel::after{content:"";position:absolute;z-index:3;top:11%;left:15%;width:36%;height:22%;border-radius:50%;pointer-events:none;transform:rotate(-24deg);background:radial-gradient(ellipse at center,rgba(255,255,255,.6),rgba(255,255,255,0) 68%)}
.bd-ball-n{font-family:Marcellus,Georgia,serif;font-weight:700;font-size:62px;line-height:1;color:#fff;position:absolute;inset:0;z-index:2;display:flex;align-items:center;justify-content:center;text-shadow:0 2px 0 rgba(255,255,255,.28),0 5px 12px rgba(0,0,0,.85);cursor:pointer}
.bd-ball.bd-spun .bd-ball-jewel{animation:bdSpin .6s ease}
@keyframes bdSpin{from{transform:rotate(0)}to{transform:rotate(360deg)}}`,
`/* FIX2 FAMILY — THE BALL IS THE FAMILY ORB (family-orb.css, taken
   verbatim from the locked vault). The Settings fix13 construction it
   replaces — brushed aluminum conic ring, spin layer, Marcellus N, orbit
   ring + mini-diamond jewel — is superseded whole: the family's orb
   carries the SAME marble (byte-identical stone, see the extraction
   proof), the one checkered rim flowing counter-clockwise, the white
   flow clockwise, the fixed N glyph. The press lives on the family orb
   (bindSurge: .pressing + ripple), never on a rule of this button's own.
   The gentle float stays, on the BUTTON — the family's orb owns its own
   transform, so the float and the press never fight. */
.bd-ball{flex:0 0 auto;min-width:0;max-width:none;cursor:pointer;position:relative;animation:bdFloaty 5.5s ease-in-out infinite}
.bd-ball .orb{--s:132px}
@keyframes bdFloaty{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}`);

// 4. SHARE — the family plus orb (36px). The old "+" disc goes. NOTE: the
//    share handler's "Shared" feedback must NOT write textContent (that
//    would destroy the orb); it flashes the orb bright instead (see
//    phone-script3.html). The .bd-shared rule lives here.
rep('share',
`.fp-walk-share{flex:0 0 auto;width:44px;height:44px;border-radius:50%;background:#050607;border:1.5px solid rgba(255,255,255,.85);color:#fff;font-family:Marcellus,Georgia,serif;font-size:26px;line-height:1;cursor:pointer;box-shadow:0 8px 18px rgba(0,0,0,.6),0 0 14px rgba(255,255,255,.3),inset 0 1.5px 0 rgba(255,255,255,.25);transition:transform .1s,box-shadow .3s ease}
.fp-walk-share:hover{transform:translateY(-2px);box-shadow:0 12px 22px rgba(0,0,0,.6),0 0 22px rgba(255,255,255,.45),inset 0 1.5px 0 rgba(255,255,255,.25)}
.fp-walk-share:active{transform:scale(.95)}`,
`/* FIX2 FAMILY — the share button is the family plus orb (data-orb="plus",
   36px): the same ball, the plus glyph. The old "+" disc is gone; the
   press lives on the family orb (bindSurge). */
.fp-walk-share{flex:0 0 auto;width:44px;height:44px;border:none;background:none;padding:0;cursor:pointer;display:flex;align-items:center;justify-content:center}
.fp-walk-share .orb{--s:36px}
.fp-walk-share.bd-shared .orb{filter:brightness(1.7)}`);

// 5. END-GRID BUTTONS — the family ONE BUTTON ONLY (.btn-obs, obsidian,
//    white edge light, 32px N orb set into it). SUPERSEDES FIX3's
//    per-button spectrum colours + bdEndPulse: the family ruling is one
//    obsidian button, no colour versions. Labels, order and destinations
//    stay exactly as they were.
rep('endgrid-buttons',
`.fp-walk-endgrid .fp-walk-enter,.fp-walk-endgrid .fp-walk-navbtn{font-family:Marcellus,Georgia,serif;font-size:17px;line-height:1.4;color:#fff;background:#050607;border:1.5px solid var(--ec,rgba(255,255,255,.65));border-radius:999px;padding:6px 8px;cursor:pointer;min-width:0;width:100%;white-space:normal;overflow-wrap:break-word;box-shadow:0 10px 22px rgba(0,0,0,.65),0 0 14px var(--eg,rgba(142,36,170,.35)),inset 0 1.5px 0 rgba(255,255,255,.25),inset 0 -6px 12px rgba(0,0,0,.6);animation:bdEndPulse 8s ease-in-out infinite;transition:transform .1s,box-shadow .3s ease}
@keyframes bdEndPulse{0%,100%{box-shadow:0 10px 22px rgba(0,0,0,.65),0 0 12px var(--eg,rgba(142,36,170,.35)),inset 0 1.5px 0 rgba(255,255,255,.25),inset 0 -6px 12px rgba(0,0,0,.6)}50%{box-shadow:0 10px 22px rgba(0,0,0,.65),0 0 26px var(--eg,rgba(142,36,170,.55)),inset 0 1.5px 0 rgba(255,255,255,.25),inset 0 -6px 12px rgba(0,0,0,.6)}}
#fpWalkWorld{--ec:#8e24aa;--eg:rgba(142,36,170,.5);background:radial-gradient(circle at 50% 0%,#3d1050,#05060a)}
#fpWalkHub{--ec:#07925f;--eg:rgba(7,146,95,.5)}
#fpWalkPricing{--ec:#0f52ba;--eg:rgba(15,82,186,.5)}
#fpWalkDash{--ec:#d4a017;--eg:rgba(212,160,23,.5)}
#fpWalkBiz{--ec:#c2410c;--eg:rgba(194,65,12,.5)}
#fpWalkSpace{--ec:#c62828;--eg:rgba(198,40,40,.5)}
#fpWalkRetry{--ec:#8e24aa;--eg:rgba(142,36,170,.5)}
/* FIX6 D1 — the Info button is a grid button now (beside Dashboard),
   in deep violet so it never repeats a neighbour's colour. */
#fpWalkInfoBtn{--ec:#6d28d9;--eg:rgba(109,40,217,.5)}
.fp-walk-endgrid .fp-walk-enter:hover,.fp-walk-endgrid .fp-walk-navbtn:hover{transform:translateY(-2px);box-shadow:0 14px 26px rgba(0,0,0,.65),0 0 28px var(--eg,rgba(142,36,170,.55)),inset 0 1.5px 0 rgba(255,255,255,.25),inset 0 -6px 12px rgba(0,0,0,.6)}
.fp-walk-endgrid .fp-walk-enter:active,.fp-walk-endgrid .fp-walk-navbtn:active{transform:scale(.97)}`,
`/* FIX2 FAMILY — SUPERSEDES FIX3's per-button spectrum colours + the
   bdEndPulse energy pulse: the family rules ONE BUTTON ONLY, obsidian
   black — no purple version, no green version, no colour versions at
   all. The grid buttons take .btn-obs (family-orb.css, verbatim) with a
   32px N orb set into each. Their LABELS, ORDER and DESTINATIONS stay
   exactly as they were; only the construction changes. (The button label
   renders at the family's 13.5px Manrope — the family's button text —
   while every other walkthrough text keeps the 25/19/17 scale.) */
.fp-walk-endgrid .fp-walk-enter,.fp-walk-endgrid .fp-walk-navbtn{width:100%;min-width:0}`);

// 6. PHONE-WIDTH BALL SIZE — the orb sizes by --s now, not width/height.
rep('ball-phone-size',
`  .bd-ball{width:124px;height:124px}
  .bd-ball-jewel{width:112px;height:112px}
  .bd-ball-n{font-size:58px}`,
`  /* FIX2 FAMILY — the ball sizes by the orb's --s now, not width/height. */
  .bd-ball .orb{--s:124px}`);

fs.writeFileSync(P, s);
console.log('phone-style3.html written,', s.length, 'chars');
// residual checks: no old ball construction may survive
for (const bad of ['bd-ball-jewel', 'bd-ball-spin', 'bd-ball-n', 'bd-orbit', 'bd-spun', 'bdGemSpin', 'bdEndPulse', '--ec:', '--eg:', 'bdOrbit2', '@keyframes bdOrbit', '@keyframes bdSpin']) {
  if (s.includes(bad)) throw new Error('RESIDUAL after edit: ' + bad);
}
console.log('residual check: old ball/grid construction fully gone');
