// Apply the Element Family to phone-script3.html (FIX2 family update).
// Each replacement is asserted exactly-once; fails loudly otherwise.
// Run: node apply-family-script.js   (from fix2-walkthrough/evidence/)
const fs = require('fs');
const P = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/phone-script3.html';
let s = fs.readFileSync(P, 'utf8');
function rep(name, from, to) {
  const n = s.split(from).length - 1;
  if (n !== 1) throw new Error('REPLACE ' + name + ': expected 1 occurrence, found ' + n);
  s = s.replace(from, to);
  console.log('replaced', name);
}

// 1. ORBIT_JEWEL goes: the ball is the family orb now, no orbit jewel.
//    The end jewel divider is a separate inline SVG in the section markup
//    and stays untouched. Remove the var line + its comment.
rep('orbit-jewel-comment',
`  /* FIX3/FIX4 — the orbit jewel and the end jewel are real faceted mini
     diamonds (SVG), never a flat glyph. FIX5: deep purples only — the
     light-lavender facet that read pink is gone. */
`,
`  /* FIX2 FAMILY — the orbit jewel is gone with the old ball: the ball is
     the family orb now (no gem, no diamond on top of any ball, per the
     family law). The END jewel divider is a separate inline SVG in the
     section markup and stays untouched. */
`);
{
  const lines = s.split('\n');
  const idx = lines.findIndex(l => l.startsWith('  var ORBIT_JEWEL = '));
  if (idx < 0) throw new Error('ORBIT_JEWEL var line not found');
  lines.splice(idx, 1);
  s = lines.join('\n');
  console.log('removed ORBIT_JEWEL var line');
}

// 2. ballHTML — the family N orb, nothing else. The button keeps its
//    classes (fp-walk-enter for the engine, bd-ball for the sizing hook)
//    and gains orb-btn (the family's button reset).
rep('ballHTML',
`  function ballHTML(){
    return '<button class="fp-walk-enter bd-ball" type="button" aria-label="Enter"><span class="bd-orbit" aria-hidden="true"><span class="bd-orbit-jewel">' + ORBIT_JEWEL + '</span></span><span class="bd-ball-jewel"><span class="bd-ball-spin" aria-hidden="true"></span><span class="bd-ball-n">N</span></span></button>';
  }`,
`  /* FIX2 FAMILY — the ball IS the family orb: <span class="orb"
     data-orb="n">, filled by the family builder (family-orb.js) with the
     cast shadow, white flow, one checkered rim, spinning marble (the same
     stone, byte-identical) and the fixed N glyph. */
  function ballHTML(){
    return '<button class="fp-walk-enter bd-ball orb-btn" type="button" aria-label="Enter"><span class="orb" data-orb="n"></span></button>';
  }`);

// 3. I button markup — the family info orb.
rep('info-btn-markup',
`<button class="bd-info-btn" type="button" aria-label="How this works">i</button>`,
`<button class="bd-info-btn orb-btn" type="button" aria-label="How this works"><span class="orb" data-orb="info"></span></button>`);

// 4. Foot arrows — the family chevR orb; Back mirrors it.
rep('arrows-markup',
`<button class="fp-walk-navbtn bd-arrow" id="fpWalkBack" type="button" aria-label="Back">&lsaquo;</button><button class="bd-arrow bd-next" id="fpWalkNext" type="button" aria-label="Next">&rsaquo;</button>`,
`<button class="fp-walk-navbtn bd-arrow bd-chev-flip orb-btn" id="fpWalkBack" type="button" aria-label="Back"><span class="orb" data-orb="chevR"></span></button><button class="bd-arrow bd-next orb-btn" id="fpWalkNext" type="button" aria-label="Next"><span class="orb" data-orb="chevR"></span></button>`);

// 5. Peek + ball click — the peek target is the orb now; the spin class is
//    gone (the press is the family's bindSurge surge + ripple).
rep('peek-and-ball-click',
`    var ball = d.querySelector('.bd-ball');
    var nEl = d.querySelector('.bd-ball-n');
    /* Tap the N peeks the picture (hold to peek); tap the ball enters. */
    if (nEl) {
      nEl.addEventListener('pointerdown', function(e){ e.stopPropagation(); d.classList.add('bd-peeking'); });
      ['pointerup','pointerleave','pointercancel'].forEach(function(ev){ nEl.addEventListener(ev, function(){ d.classList.remove('bd-peeking'); }); });
    }
    if (ball) ball.addEventListener('click', function(){
      d.classList.remove('bd-peeking');
      if (window.bdPhone && window.bdPhone.onBall) window.bdPhone.onBall(d, step, n);
      ball.classList.remove('bd-spun'); void ball.offsetWidth; ball.classList.add('bd-spun');
    });`,
`    var ball = d.querySelector('.bd-ball');
    var nEl = d.querySelector('.bd-ball .orb');
    /* FIX2 FAMILY — hold the ball peeks the picture; tap the ball enters.
       The press itself is the family's (bindSurge: surge + ripple). */
    if (nEl) {
      nEl.addEventListener('pointerdown', function(e){ e.stopPropagation(); d.classList.add('bd-peeking'); });
      ['pointerup','pointerleave','pointercancel'].forEach(function(ev){ nEl.addEventListener(ev, function(){ d.classList.remove('bd-peeking'); }); });
    }
    if (ball) ball.addEventListener('click', function(){
      d.classList.remove('bd-peeking');
      if (window.bdPhone && window.bdPhone.onBall) window.bdPhone.onBall(d, step, n);
    });`);

// 6. Fill this phone's family orbs + bind the ball's tilt (the family's
//    hero pattern), right before buildPhone returns the phone.
rep('buildorbs-in-buildphone',
`    var revX = d.querySelector('.bd-reveal-x');
    if (revX) revX.addEventListener('click', function(){
      d.classList.remove('bd-revealed');
    });
    return d;`,
`    var revX = d.querySelector('.bd-reveal-x');
    if (revX) revX.addEventListener('click', function(){
      d.classList.remove('bd-revealed');
    });
    /* FIX2 FAMILY — fill this phone's family orbs (ball, info, arrows)
       and let the ball's specular follow the pointer (bindTilt — the
       family's hero pattern). The family script runs before this one, so
       window.NayaOrb exists by now. */
    if (window.NayaOrb) {
      window.NayaOrb.buildOrbs(d);
      var _orb = d.querySelector('.bd-ball .orb');
      if (_orb && ball) window.NayaOrb.bindTilt(ball, _orb);
    }
    return d;`);

// 7. End ball — no spin class any more; its press is the family's
//    bindSurge (wired by the family init loop at load), its specular
//    follows the pointer (bindTilt, the family's hero pattern).
rep('endball',
`  var endBall = $('fpWalkEnter');
  if (endBall) endBall.addEventListener('click', function(){
    endBall.classList.remove('bd-spun'); void endBall.offsetWidth; endBall.classList.add('bd-spun');
  });`,
`  /* FIX2 FAMILY — the end ball is the family orb: its press is bindSurge
     (wired by the family init loop at load) and its specular follows the
     pointer (bindTilt, the family's hero pattern). No spin class any more. */
  var endBall = $('fpWalkEnter');
  if (endBall && window.NayaOrb) {
    var endOrb = endBall.querySelector('.orb');
    if (endOrb) window.NayaOrb.bindTilt(endBall, endOrb);
  }`);

// 8. Share feedback — NEVER write textContent (that would destroy the orb);
//    flash the orb bright instead.
rep('share-done',
`    function done(){ var t = shareBtn.textContent; shareBtn.textContent = 'Shared'; setTimeout(function(){ shareBtn.textContent = t; }, 1200); }`,
`    /* FIX2 FAMILY — the button is the family plus orb now: NEVER write
       textContent here (that would destroy the orb). Flash it bright. */
    function done(){ shareBtn.classList.add('bd-shared'); shareBtn.setAttribute('aria-label', 'Shared!'); setTimeout(function(){ shareBtn.classList.remove('bd-shared'); shareBtn.setAttribute('aria-label', 'Share your link'); }, 1200); }`);

fs.writeFileSync(P, s);
console.log('phone-script3.html written,', s.length, 'chars');
for (const bad of ['ORBIT_JEWEL', 'bd-ball-n', 'bd-spun', 'bd-orbit', 'bd-ball-jewel', 'bd-ball-spin', '&lsaquo;', '&rsaquo;']) {
  if (s.includes(bad)) throw new Error('RESIDUAL after edit: ' + bad);
}
console.log('residual check: old ball/icon construction fully gone');
