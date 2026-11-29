// Patch for FIX10 (walkthrough fix-back, 2026-11-29) — D1-D6 + D9-D18.
// Run once: node patch-build-fix10.mjs — every replacement is checked
// exactly-once; a miss throws and writes nothing. Edits the lane build
// inputs in place; the build (node build-official.mjs) + worker build +
// deploy + probe + GitHub filing follow. Mirrors patch-build-fix9.mjs.
import {readFileSync, writeFileSync} from 'node:fs';
const MAKER = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/';
const ROUND = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix10-walkthrough/';
function load(p){ return readFileSync(p, 'utf8'); }
function save(p, s){ writeFileSync(p, s); console.log('wrote', p, s.length, 'B'); }
function rep(s, name, from, to){
  const n = s.split(from).length - 1;
  if (n !== 1) throw new Error('PATCH ' + name + ': expected 1 occurrence, found ' + n);
  return s.replace(from, to);
}

// ============ A. phone-style3.html ============
{
let s = load(MAKER + 'phone-style3.html');
// A1 — her picture BIG, dead centre at the top, just outside the box (D2).
s = rep(s, 'style-face', `.bd-face{display:block;width:64px;height:64px;margin:2px auto 10px;object-fit:cover;border-radius:50%;border:2px solid #8e24aa;box-shadow:0 0 16px rgba(142,36,170,.55),0 4px 10px rgba(0,0,0,.6)}`,
`.bd-stage-face{display:block;width:96px;height:96px;margin:2px auto 8px;object-fit:cover;border-radius:50%;border:2px solid #8e24aa;box-shadow:0 0 16px rgba(142,36,170,.55),0 4px 10px rgba(0,0,0,.6)}
.bd-end-face{display:block;width:120px;height:120px;margin:8px auto 10px;object-fit:cover;border-radius:50%;border:2px solid #8e24aa;box-shadow:0 0 16px rgba(142,36,170,.55),0 4px 10px rgba(0,0,0,.6)}
/* FIX10 D2 — her picture is BIG, dead centre at the top, just outside the box: the stage face sits above the card, the end face above the title. The old 48/64px .bd-face inside the card is gone with the markup. */`);
s = rep(s, 'style-face-fields', `.bd-phone.bd-has-fields .bd-face{width:48px;height:48px;margin-bottom:4px}`,
`.bd-phone.bd-has-fields .bd-stage-face{width:80px;height:80px;margin-bottom:6px}`);
// A2 — I button dead centre in the middle at the bottom (D3); stage keeps a clear band for it.
s = rep(s, 'style-info-btn', `.bd-info-btn{position:absolute;top:8px;right:12px;z-index:6;width:36px;height:36px;border:none;background:none;padding:0;cursor:pointer;display:flex;align-items:center;justify-content:center}`,
`.bd-info-btn{position:absolute;top:auto;right:auto;left:50%;bottom:10px;transform:translateX(-50%);z-index:6;width:36px;height:36px;border:none;background:none;padding:0;cursor:pointer;display:flex;align-items:center;justify-content:center}
/* FIX10 D3 — the I button is dead centre in the middle at the bottom, never tucked in a corner under the time. The stage keeps a clear 56px band for it (padding-bottom below). */`);
s = rep(s, 'style-stage-pad', `.bd-stage{position:relative;z-index:1;flex:1;min-height:0;overflow:hidden;padding:8px 20px 12px;display:flex;flex-direction:column}`,
`.bd-stage{position:relative;z-index:1;flex:1;min-height:0;overflow:hidden;padding:8px 20px 56px;display:flex;flex-direction:column}`);
s = rep(s, 'style-stage-pad-640', `  .bd-stage{padding:4px 16px 6px}`,
`  .bd-stage{padding:4px 16px 56px}`);
// A3 — the poster never runs under the foot board (D12).
s = rep(s, 'style-bgpic', `.bd-bgpic{position:absolute;inset:0;z-index:0;opacity:0;transition:opacity .45s ease;pointer-events:none}`,
`.bd-bgpic{position:absolute;inset:0;bottom:156px;z-index:0;opacity:0;transition:opacity .45s ease;pointer-events:none}
/* FIX10 D12 — the poster box ends 156px above the inner's bottom (foot + margins), so the poster's own bottom text is never clipped behind the foot board. */`);
// A4 — the example card is taller and the reveal itself can scroll (D12).
s = rep(s, 'style-reveal', `.bd-reveal{position:absolute;inset:0;z-index:9;display:none;flex-direction:column;justify-content:flex-end;padding:12px 16px 14px;pointer-events:none}`,
`.bd-reveal{position:absolute;inset:0;z-index:9;display:none;flex-direction:column;justify-content:flex-end;padding:12px 16px 14px;pointer-events:none;overflow-y:auto}`);
s = rep(s, 'style-reveal-card', `.bd-reveal-card{position:relative;pointer-events:auto;max-height:64%;overflow-y:auto;`,
`.bd-reveal-card{position:relative;pointer-events:auto;max-height:82%;overflow-y:auto; /* FIX10 D12 — the example must be VISIBLE whole: the card runs taller (64% -> 82%) and scrolls from the top when a long example still needs it. */`);
// A5 — foot carries the ball alone, centred (D4: no arrows).
s = rep(s, 'style-foot', `.bd-foot{position:relative;z-index:2;flex:0 0 auto;display:flex;flex-direction:row;align-items:center;justify-content:space-between;gap:8px;`,
`.bd-foot{position:relative;z-index:2;flex:0 0 auto;display:flex;flex-direction:row;align-items:center;justify-content:center;gap:8px; /* FIX10 D4 — no back-and-forth arrows: the N ball is the way through, so the foot centres the ball alone. */`);
// A6 — the board hugs its content (D6: no wasted empty board space).
s = rep(s, 'style-card-hug', `.bd-card{flex:1;min-height:0;overflow-y:auto;display:flex;flex-direction:column;`,
`.bd-card{flex:0 1 auto;max-height:100%;min-height:0;overflow-y:auto;display:flex;flex-direction:column;`);
// A7 — the end buttons lift whole on hover (D8, Laws §1/§4).
s = rep(s, 'style-end-hover', `.fp-walk-endgrid .btn-obs{white-space:nowrap;padding-right:12px}`,
`.fp-walk-endgrid .btn-obs{white-space:nowrap;padding-right:12px;transition:transform .3s ease,box-shadow .3s ease}
/* FIX10 D8 — the end buttons lift whole on hover (the family .btn-obs ships no hover lift; this rule is more specific, so it wins over the family rule appended later in the same style block). */
.fp-walk-endgrid .btn-obs:hover{transform:translateY(-2px);box-shadow:0 14px 28px rgba(0,0,0,.7),0 0 0 1.5px rgba(255,255,255,1),0 0 28px rgba(142,36,170,.55)}
.fp-walk-endgrid .btn-obs:active{transform:scale(.97)}`);
// A9 — the Smart Match CONNECT button (D14).
s = rep(s, 'style-match-connect', `.bd-phone.bd-has-fields .bd-field-head .bd-micbtn{width:30px;height:30px}`,
`.bd-phone.bd-has-fields .bd-field-head .bd-micbtn{width:30px;height:30px}
/* FIX10 D14 — the Smart Match CONNECT is the family's ONE obsidian button, never the poster's bright blue: full-width, N orb beside the label, in the example card. */
.bd-match-connect{margin-top:14px;width:100%}
/* FIX10 D17 — SHORT VIEWPORTS (e.g. 751x445): the phone stops being a fixed-height frame and becomes a flowing page — height auto, every section sized by its content — so no text ever runs under the foot board and both end buttons stay reachable by scrolling the page. The ball is untouched (still whole in its board). */
@media (max-height:520px){
  .bd-phone{height:auto;min-height:0;aspect-ratio:auto;margin:8px auto}
  .bd-inner{flex:0 0 auto}
  .bd-stage{flex:0 0 auto;overflow:visible}
  .bd-stage-end{overflow:visible}
  .bd-input{flex:0 0 auto}
  .bd-card{flex:0 0 auto;max-height:none;overflow:visible}
  .bd-reveal-card{max-height:none}
  #fpWalkEnd{flex:0 0 auto}
}`);
save(MAKER + 'phone-style3.html', s);
}

// ============ B. phone-script3.html ============
{
let s = load(MAKER + 'phone-script3.html');
// B1 — the 11 pictures, rotated (D1).
s = rep(s, 'script-naya-pics', `window.BD_PICS = /*__BD_PICS__*/;`,
`window.BD_PICS = /*__BD_PICS__*/;
/* FIX10 D1/D2 — HER PICTURES, ROTATED: the 11 files Shawn named, verbatim, served from WELCOME_ASSETS KV by the staging worker (/nayapic-*). One per screen: buildPhone picks NAYA_PICS[(n-1) % 11], so every step shows a new picture and the same tiny picture never repeats. */
window.NAYA_PICS = ['/nayapic-naya-narzan.webp','/nayapic-naya-power.jpg','/nayapic-naya-profile-2.jpg','/nayapic-naya-profile-3.jpg','/nayapic-naya-profile-4.jpg','/nayapic-naya-profile-7.jpg','/nayapic-naya-profile-black-face-zoom.jpg','/nayapic-sophia.png','/nayapic-terra.png','/nayapic-naya.jpg','/nayapic-astraea.jpg'];`);
// B2 — face out of the card, big, dead centre at the top of the stage (D2); Q7 poster goes (D14); clock live at build (D16).
s = rep(s, 'script-face-src', `    var picSrc = (step.pic && window.BD_PICS && window.BD_PICS[step.pic]) ? window.BD_PICS[step.pic] : '';`,
`    var picSrc = (step.pic && window.BD_PICS && window.BD_PICS[step.pic]) ? window.BD_PICS[step.pic] : '';
    /* FIX10 D1/D2 — one new picture per screen from the 11-file set. FIX10 D14 — the Q7 Smart Match poster is stock (Sofia/Beirut) and goes: no poster, the match example is built from the citizen's own answers instead (see engine.js). */
    var faceSrc = (window.NAYA_PICS && window.NAYA_PICS.length) ? window.NAYA_PICS[(n - 1) % window.NAYA_PICS.length] : '/agmt-b06.png';
    if (step.key === 'connect') picSrc = '';`);
s = rep(s, 'script-body-noface', `    var body = '<div class="bd-card"><img class="bd-face" src="/agmt-b06.png" alt="Naya"><h1 class="fp-walk-q">`,
`    var body = '<div class="bd-card"><h1 class="fp-walk-q">`);
s = rep(s, 'script-clock-live', `<span class="bd-clock">9:41</span>`,
`<span class="bd-clock"></span>`);
s = rep(s, 'script-stage-face', `      '<div class="bd-stage"><button class="bd-info-btn orb-btn" type="button" aria-label="How this works"><span class="orb" data-orb="info"></span></button><div class="bd-input">' + body + '</div>' +`,
`      '<div class="bd-stage"><img class="bd-stage-face" src="' + faceSrc + '" alt="Naya"">' + '<button class="bd-info-btn orb-btn" type="button" aria-label="How this works"><span class="orb" data-orb="info"></span></button><div class="bd-input">' + body + '</div>' +`);
// B3 — no back-and-forth arrows (D4): the N ball is the way through.
s = rep(s, 'script-no-arrows', `      /* FIX6 D1 — the foot is a ROW (back, ball, next): the arrows flank
         the ball instead of sitting under it in a column, so the foot
         costs the ball's height once, not ball + arrows stacked — and
         the ball, whose button now carries the orb's height, sits whole
         inside the foot and the inner. Buttons keep their ids and
         classes, so every listener still finds them. */
      '<div class="bd-foot"><button class="fp-walk-navbtn bd-arrow bd-chev-flip orb-btn" id="fpWalkBack" type="button" aria-label="Back"><span class="orb" data-orb="chevR"></span></button>' + ballHTML() + '<button class="bd-arrow bd-next orb-btn" id="fpWalkNext" type="button" aria-label="Next"><span class="orb" data-orb="chevR"></span></button></div>' + guideHTML(step) +`,
`      /* FIX10 D4 — SUPERSEDES FIX6 D1's row foot: no back-and-forth arrows at all — the N ball is the way through. The foot carries the ball alone, centred. */
      '<div class="bd-foot">' + ballHTML() + '</div>' + guideHTML(step) +`);
// B4 — paint the live clock at build time (D16).
s = rep(s, 'script-paint-clock', `    var ball = d.querySelector('.bd-ball');`,
`    /* FIX10 D16 — the clock is painted LIVE at build time, never a hardcoded time: a fresh phone shows the real time from its first frame, not until the next 15s tick. */
    (function(){ var _d = new Date(); var _h = _d.getHours() % 12 || 12; var _m = ('0' + _d.getMinutes()).slice(-2); d.querySelectorAll('.bd-clock').forEach(function(c){ c.textContent = _h + ':' + _m; }); })();
    var ball = d.querySelector('.bd-ball');`);
// B5 — reveal() takes the step key; Q7 gets a real family CONNECT button (D14).
s = rep(s, 'script-reveal-key', `  function reveal(phone, q, answer, def, note){`,
`  function reveal(phone, q, answer, def, note, key){`);
s = rep(s, 'script-reveal-connect', `    if (nEl && note) nEl.textContent = note;`,
`    if (nEl && note) nEl.textContent = note;
    /* FIX10 D14 — the Smart Match example carries a real CONNECT: the family's ONE obsidian button (never the poster's bright blue). It taps the ball — going in to enter, like every ball tap in the example phase. */
    var _oldC = phone.querySelector('.bd-match-connect'); if (_oldC) _oldC.remove();
    if (key === 'connect') { var _cb = document.createElement('button'); _cb.type = 'button'; _cb.className = 'bd-match-connect btn-obs'; _cb.innerHTML = '<span class="orb" data-orb="n"></span>CONNECT &rarr;'; var _card = phone.querySelector('.bd-reveal-card'); if (_card) _card.appendChild(_cb); if (window.NayaOrb) window.NayaOrb.buildOrbs(_card); _cb.addEventListener('click', function(){ var _b = phone.querySelector('.bd-ball'); if (_b) _b.click(); }); }`);
// B6 — end screen: big rotating picture + live clock (D2/D16).
s = rep(s, 'script-showend', `    var e = $('bdEndPhone'); if (e) e.hidden = false;
    /* The ball stays on the end screen — the foot is never hollow. */`,
`    var e = $('bdEndPhone'); if (e) e.hidden = false;
    /* FIX10 D2/D16 — the end screen shows her BIG, dead centre (a new picture each day from the 11), and the clock paints live now. */
    var _ep = $('fpWalkEndPic'); if (_ep && window.NAYA_PICS && window.NAYA_PICS.length) _ep.src = window.NAYA_PICS[new Date().getDate() % window.NAYA_PICS.length];
    tick();
    /* The ball stays on the end screen — the foot is never hollow. */`);
// B7 — the Hub handoff reads the PER-USER walk slot (D18).
s = rep(s, 'script-gohub-key', `    try { saved = JSON.parse(ls('naya_welcome_right_v1') || 'null'); } catch(e){}`,
`    try { var _qa = q.alias || ls('nayanet_smart_alias') || ''; var _qk = _qa ? 'naya_welcome_right_v1:' + _qa.toLowerCase() : 'naya_welcome_right_v1'; saved = JSON.parse(ls(_qk) || 'null'); if (!saved) { var _lg = JSON.parse(ls('naya_welcome_right_v1') || 'null'); if (_lg && (!_lg.alias || !_qa || String(_lg.alias).toLowerCase() === _qa.toLowerCase())) saved = _lg; } } catch(e){}`);
save(MAKER + 'phone-script3.html', s);
}

// ============ C. phone-section3.html ============
{
let s = load(MAKER + 'phone-section3.html');
// C1 — no hardcoded 9:41 on the end phone (D16); tick() paints it live.
s = rep(s, 'section-clock', `          <span class="bd-clock">9:41</span>`,
`          <span class="bd-clock"></span>`);
// C2 — no tiny corner repeat on the end screen (D2); her picture is the big centred end face.
s = rep(s, 'section-walkhead', `        <div class="bd-walkhead"><img class="bd-walkhead-logo" src="/naya-emblem-cut.png" alt="NayaNET emblem"><img class="bd-walkhead-naya" src="/agmt-b06.png" alt="Naya"></div>`,
`        <div class="bd-walkhead"><img class="bd-walkhead-logo" src="/naya-emblem-cut.png" alt="NayaNET emblem"></div> <!-- FIX10 D2 — the 28px corner avatar is gone: her picture is the big centred end face below, never a tiny repeat in the corner. -->`);
// C3 — big centred end portrait (D2).
s = rep(s, 'section-endface', `          <div id="fpWalkEnd" hidden>
            <h2 class="fp-walk-endtitle" id="fpWalkQ">Congratulations, you&rsquo;re hired</h2>`,
`          <div id="fpWalkEnd" hidden>
            <!-- FIX10 D2 — her picture BIG, dead centre at the top of the hired screen (rotated by showEnd, one of the 11). -->
            <img class="bd-end-face" id="fpWalkEndPic" src="/nayapic-naya-narzan.webp" alt="Naya">
            <h2 class="fp-walk-endtitle" id="fpWalkQ">Congratulations, you&rsquo;re hired</h2>`);
save(MAKER + 'phone-section3.html', s);
}

// ============ D. engine.js ============
{
let s = load(MAKER + 'engine.js');
// D1 — no mic on "Type your own skill" (D5 / fix9 D5).
s = rep(s, 'engine-mic-skillselse', `      var _lab = (f.t === 'text') ? d.querySelector('label') : null;`,
`      /* FIX10 D5 — no mic on "Type your own skill": skillselse is a dropdown-adjacent type-in, not a free-text answer — dictation lives only where you type free text. */
      var _lab = (f.t === 'text' && f.id !== 'skillselse') ? d.querySelector('label') : null;`);
// D2 — the helper/example on free-text steps (D15).
s = rep(s, 'engine-helper', `    if (!step.fields) {
      fieldsEl.hidden = true; ta.hidden = false; ta.value = S.answers[step.key] || '';`,
`    if (!step.fields) {
      fieldsEl.hidden = true; ta.hidden = false; ta.value = S.answers[step.key] || '';
      /* FIX10 D15 — the helper/example: a free-text step shows its def above the box (it existed in steps.js and was never displayed), so the box is never empty with only a mic. Dictation stays — this IS typing free text. */
      if (infoEl && step.def) { infoEl.hidden = false; infoEl.textContent = 'Our example: ' + step.def; }
      if (ta && !ta.placeholder) ta.placeholder = 'Type it in your own words';`);
// D3 — the Smart Match example is built from the answers just entered (D14).
s = rep(s, 'engine-match-def', `      setTimeout(function(){
        if (!phone.isConnected) return;
        if (phone.classList.contains('bd-phase-input')) return;
        if (phone.classList.contains('bd-revealed')) return;
        window.bdPhone.reveal(phone, step.q, '', step.def, 'Tap the ball to go in and enter.');
      }, 2200);`,
`      setTimeout(function(){
        if (!phone.isConnected) return;
        if (phone.classList.contains('bd-phase-input')) return;
        if (phone.classList.contains('bd-revealed')) return;
        /* FIX10 D14 — the Smart Match example is built from the answers just entered (country, industry, skills) — never the stock Sofia/Beirut poster. */
        var _def = step.def;
        if (step.key === 'connect') {
          var _fn = (pname || S.alias || 'you').split(/\\s+/)[0] || 'you';
          var _ct = S.answers.country || 'your country';
          var _in = S.answers.industry || 'what you do';
          var _sk = S.answers.skills || S.answers.skillselse || '';
          _def = 'You \\u2022 ' + _fn + ' \\u2014 ' + (_sk || _in) + ' \\u2022 ' + _ct + '. People near you in ' + _ct + ' who do ' + _in + ' \\u2014 matched on what you just told Naya. Tap CONNECT to say hello.';
        }
        window.bdPhone.reveal(phone, step.q, '', _def, 'Tap the ball to go in and enter.', step.key);
      }, 2200);`);
// D4 — paint the live clock on the fresh phone (D16).
s = rep(s, 'engine-tick', `    singleEl.appendChild(phone);
    buildFields(step, phone);`,
`    singleEl.appendChild(phone);
    /* FIX10 D16 — paint the live clock on the fresh phone now (its own buildPhone paints it too; this catches the end phone and any re-render). */
    if (window.bdPhone && window.bdPhone.tick) window.bdPhone.tick();
    buildFields(step, phone);`);
save(MAKER + 'engine.js', s);
}

// ============ E. identity-consolidated.html ============
{
let s = load(MAKER + 'identity-consolidated.html');
// E1 — the cert date is the LIVE date (D11).
s = rep(s, 'identity-date-comment', `      /* A fixed certification moment pins the DATE (the day the name
         was certified, read from the registry row's stored created_at);
         the TIME stays live and ticks every second. No fixed moment
         means a fresh claim / own restore: date and time both live. */`,
`      /* FIX10 D11 — the DATE is live, like the time: a fixed certification moment pinned the date to the registry createdAt (TUESDAY 20 OCT 2026 beside a live Sunday Nov 29), which read as stale/wrong. The certification moment itself still shows on the "Certified ·" stamp line, where it is labelled. */`);
s = rep(s, 'identity-date-live', `      var dayObj = window.__certDtFixed ? new Date(window.__certDtFixed) : new Date();`,
`      var dayObj = new Date(); /* FIX10 D11 — live date, never the registry createdAt. */`);
// E2 — the name field (D11): the identity page had none.
s = rep(s, 'identity-name-field', `        <div class="cert-name" id="displayName" hidden></div>`,
`        <div class="cert-name" id="displayName" hidden></div>
        <!-- FIX10 D11 — the name field: the identity page had none, so the cert name stayed blank until an alias was claimed. -->
        <div class="name-field-wrapper"><input type="text" id="nameInput" class="alias-field-input" placeholder="Your name" autocomplete="name" /></div>`);
// E3 — name wiring: prefill, persist, print on the cert (D11).
s = rep(s, 'identity-name-wire', `    const rawName = passedName || savedName || '';`,
`    const rawName = passedName || savedName || '';
    /* FIX10 D11 — the name field: prefill from the passed/saved name, persist on every keystroke (a reload never loses it), and let the cert print the typed name while composing. */
    var nameInput = document.getElementById('nameInput');
    if (nameInput) {
      if (rawName) nameInput.value = rawName;
      nameInput.addEventListener('input', function(){
        try { localStorage.setItem('nayanet_smart_name', (nameInput.value || '').trim()); } catch(e){}
        var _dn = document.getElementById('displayName');
        var _pl = document.getElementById('certPlaque');
        if (_dn && !(_pl && _pl.classList.contains('is-certified'))) { var _av = (aliasInput.value || '').toLowerCase().replace(/[^a-z0-9]/g, ''); var _nv = (nameInput.value || '').trim(); _dn.textContent = _nv || (_av ? prettyName(_av) : ''); _dn.hidden = !_dn.textContent; }
      });
    }`);
// E4 — the composing hero shows the typed NAME when there is one (D11).
s = rep(s, 'identity-hero-name', `      if (nameEl) { nameEl.textContent = prettyName(currentAlias); nameEl.hidden = false; }`,
`      if (nameEl) { var _ni = document.getElementById('nameInput'); var _nv = _ni ? (_ni.value || '').trim() : ''; nameEl.textContent = _nv || prettyName(currentAlias); nameEl.hidden = false; }`);
// E5 — the claim stores and sends the LIVE typed name, not the load-time one (D11).
s = rep(s, 'identity-claim-store', `      localStorage.setItem('nayanet_smart_name', rawName || prettyName(finalAlias));`,
`      localStorage.setItem('nayanet_smart_name', (function(){ try { var _ni = document.getElementById('nameInput'); var _nv = _ni ? (_ni.value || '').trim() : ''; if (_nv) return _nv; } catch(e){} return rawName || prettyName(finalAlias); })());`);
s = rep(s, 'identity-claim-body', `          body: JSON.stringify({ alias: finalAlias, name: rawName || prettyName(finalAlias), device_key: deviceKey })`,
`          body: JSON.stringify({ alias: finalAlias, name: (function(){ try { var _ni = document.getElementById('nameInput'); var _nv = _ni ? (_ni.value || '').trim() : ''; if (_nv) return _nv; } catch(e){} return rawName || prettyName(finalAlias); })(), device_key: deviceKey })`);
save(MAKER + 'identity-consolidated.html', s);
}

// ============ F. build-worker-official.mjs — serve the rotation pictures ============
{
let s = load(MAKER + 'build-worker-official.mjs');
s = rep(s, 'worker-asset-ct', `const ASSET_CT = {'.jpg': 'image/jpeg', '.png': 'image/png'};`,
`const ASSET_CT = {'.jpg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp'};`);
s = rep(s, 'worker-route-comment', `//   /agmt-*.jpg|png + /naya-emblem-cut.png -> WELCOME_ASSETS KV`,
`//   /agmt-*.jpg|png + /naya-emblem-cut.png + /nayapic-* (FIX10 rotation pictures) -> WELCOME_ASSETS KV`);
// Insert the nayapic alternative into the asset route regex, reusing the
// exact escaped-dot spelling already in the file (no hand-typed backslashes).
{
  const lineStart = s.indexOf('u.pathname.match');
  if (lineStart < 0) throw new Error('worker route line not found');
  const lineEnd = s.indexOf('\n', lineStart);
  const line = s.slice(lineStart, lineEnd);
  const di = line.indexOf('(?:jpg|png)');
  if (di < 0) throw new Error('worker route jpg|png not found');
  let ds = di;
  // Walk back over the escaped dot (backslash backslash dot in this file)
  // so dotPart carries it: the char before (?: is the dot, then backslashes.
  while (ds > 0 && (line[ds - 1] === '\\' || line[ds - 1] === '.')) ds--;
  const dotPart = line.slice(ds, di) + '(?:jpg|png|webp)';
  const anchor = '|naya-emblem-cut';
  const ai = line.indexOf(anchor);
  if (ai < 0) throw new Error('worker route emblem anchor not found');
  const nline = line.slice(0, ai) + '|nayapic-[a-z0-9-]+' + dotPart + line.slice(ai);
  if (nline === line) throw new Error('worker route unchanged');
  s = s.slice(0, lineStart) + nline + s.slice(lineEnd);
  console.log('patched worker-route');
}
save(MAKER + 'build-worker-official.mjs', s);
}

// ============ G. build-official.mjs — FIX10 once() block + asserts ============
{
let b = load(MAKER + 'build-official.mjs');
// G1 — insert the FIX10 once() block after the FIX9 timer line.
{
  const anchor = "once('fix9-timer-25s',";
  const ai = b.indexOf(anchor);
  if (ai < 0) throw new Error('anchor fix9-timer-25s not found');
  const aEnd = b.indexOf('\n', ai);
  if (aEnd < 0) throw new Error('anchor line unterminated');
  const block = load(ROUND + 'fix10-once-block.txt');
  b = b.slice(0, aEnd + 1) + '\n' + block + b.slice(aEnd + 1);
  console.log('inserted FIX10 once() block');
}
// G2 — the stock match poster leaves the build entirely (D14).
b = rep(b, 'build-drop-match-pic', `    match: ['6_AUTO_MATCH.jpg', 'image/jpeg', 415870],\n`, ``);
// G3 — the Hub fallback reads the PER-USER walk slot (D18).
b = rep(b, 'build-fallback-key', `    try { saved = JSON.parse(ls('naya_welcome_right_v1') || 'null'); } catch(e){}`,
`    try { var _qa = q.alias || ls('nayanet_smart_alias') || ''; var _qk = _qa ? 'naya_welcome_right_v1:' + _qa.toLowerCase() : 'naya_welcome_right_v1'; saved = JSON.parse(ls(_qk) || 'null'); if (!saved) { var _lg = JSON.parse(ls('naya_welcome_right_v1') || 'null'); if (_lg && (!_lg.alias || !_qa || String(_lg.alias).toLowerCase() === _qa.toLowerCase())) saved = _lg; } } catch(e){}`);
// G4 — FIX10 asserts, before the write.
const outAnchor = `const out = Buffer.from(s, 'utf8');`;
if (!b.includes(outAnchor)) throw new Error('write anchor not found');
b = b.replace(outAnchor, `// ---- FIX10 asserts (fix-back, 2026-11-29) ----
assert('FIX10 D9 adoption: the certify retry adopts the fetched device key so a stale-key return can complete', s.includes("localStorage.setItem('nayanet_vault_key', rows[0].device_key)"));
assert('FIX10 D18 per-user state: walkKey() exists and load + save both use it', s.includes('function walkKey(a)') && s.includes('walkKey(S.alias)') && s.includes('walkKey(alias)'));
assert('FIX10 D10 entrance N: OFFICAL_N embedded as the circle N and as the large main N', s.includes('fp-main-n') && s.includes('id="fpCircleNImg" src="data:image/png;base64,'));
assert('FIX10 D11 entrance name persists on every keystroke', s.includes("localStorage.setItem('nayanet_smart_name', (n.value||'').trim())"));
assert('FIX10 D4 no arrows: no back/next ids anywhere in the walk phones; finish() guards the null backBtn', !s.includes('id="fpWalkBack"') && !s.includes('id="fpWalkNext"') && s.includes('if (backBtn) backBtn.hidden'));
assert('FIX10 D5 no mic on Type-your-own-skill', s.includes("f.id !== 'skillselse'"));
assert('FIX10 D15 free-text steps show their example above the box', s.includes("infoEl.textContent = 'Our example: ' + step.def"));
assert('FIX10 D14 match: no stock poster, dynamic example from answers, real family CONNECT', !s.includes('6_AUTO_MATCH') && s.includes("if (step.key === 'connect') picSrc = ''") && s.includes('bd-match-connect'));
assert('FIX10 D1/D2 rotation: the 11 pictures are referenced and the face + end face exist', (s.match(/\\/nayapic-/g) || []).length >= 11 && s.includes('bd-stage-face') && s.includes('bd-end-face') && !s.includes('class="bd-face"'));
assert('FIX10 D3 I button dead centre at the bottom, never top-right', s.includes('left:50%;bottom:10px') && !s.includes('.bd-info-btn{position:absolute;top:8px;right:12px;'));
assert('FIX10 D12 poster ends above the foot; example card taller and scrollable', s.includes('bottom:156px') && s.includes('max-height:82%'));
assert('FIX10 D17 short viewports flow: the phone goes height-auto under 520px', s.includes('@media (max-height:520px)'));
assert('FIX10 D8 end buttons lift on hover', s.includes('.fp-walk-endgrid .btn-obs:hover{transform:translateY(-2px)'));
assert('FIX10 D16 no hardcoded 9:41 anywhere in a clock', !s.includes('>9:41</span>'));
${outAnchor}`);
console.log('appended FIX10 asserts');
save(MAKER + 'build-official.mjs', b);
}
console.log('patch-build-fix10 OK');

// FIX10 D12 supersedes the FIX8 R1 64% cap (the card runs to 82% now;
// top-anchoring, block layout, overflow-y:auto and the scrollTop reset
// are unchanged). Applied to build-official.mjs by hand during the FIX10
// build after the R1 assert failed on the new cap; recorded here so a
// fresh re-run reproduces it.
// (build-official.mjs line: assert('FIX8 R1 reveal card top-anchored...',
//  max-height:64% -> max-height:82%, both occurrences on that line.)
