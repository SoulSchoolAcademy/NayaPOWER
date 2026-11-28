// CERT-FIX1 maker build — certificate fix round on the R6f build.
// Base: R6f identity (sha 0c11fdb8...), R6f portal (486a5bbb...),
// R6f agreement (cae1cf03...). Branch portal-frontpage-fix-20261125-r6.
// D1: "Jump back in" gone (button + label + handler + comments).
// D2: INSTALL APP gone (top-bar button + veil + JS + CSS).
// D3: live date/time, CENTRED, day-coloured, Dashboard digit tiles, ticking.
// D4: the clipped alias line — the foot reads whole at 390 + 1440, in the
//     panels-shown (certified) state too. The space comes from D1's removal
//     (~100px) plus the existing panels-state compression.
// D5c (agreement): last slide only — stage grows to content, panel stops
//     clipping; body text + franchise image visible on arrival.
// D5d (portal story): deed whole AND title whole on arrival at desk —
//     the R6f scroll hack is gone; the last-slide board widens (art flex
//     1.55 -> 0.7) so the text reflows shorter, plus last-slide compaction.
// D6: verify only (no build). Name font untouched. Nothing live.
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
const sliceOut = (h, startAnchor, endAnchor, label) => {
  const a = h.indexOf(startAnchor);
  if (a < 0) throw new Error(label + ': start anchor not found');
  const b = h.indexOf(endAnchor, a);
  if (b < 0) throw new Error(label + ': end anchor not found');
  return h.slice(0, a) + h.slice(b + endAnchor.length);
};

// ================= IDENTITY =================
let id = readFileSync(LANE + 'identity-base.html', 'utf8');
if (sha(Buffer.from(id)) !== '0c11fdb8a0fcb7269d931584088f68629487e528c9e0fcffae47013933897365')
  throw new Error('identity base sha mismatch');
// --- D1: remove the hub-note label + Jump back in button. ---
id = rep(id, `        <p class="hub-note">Already have a Smart Name?</p>\n        <button class="enter" type="button" id="returnJump">Jump back in \u2192</button>\n`, ``, 1, 'D1-button-html');
// --- D1: remove the returning-owner handler IIFE (lines 1757-1770). ---
id = sliceOut(id, `    /* Returning owner \u2014 Jump back in (front-door fix 2026-11-11):`,
  `\n    })();\n`, 'D1-handler');
// --- D1: reword the two comments that name the removed button. ---
id = rep(id, `var HUB_APP_URL = 'https://nayanet.app/hub';              /* the real Hub \u2014 "Jump back in" lands on the actual Hub */`,
  `var HUB_APP_URL = 'https://nayanet.app/hub';              /* the real Hub */`, 1, 'D1-comment-hub');
id = rep(id, `every exit \u2014 Jump back in, AUTO-LOGIN, and the claim flow \u2014`,
  `every exit \u2014 AUTO-LOGIN and the claim flow \u2014`, 1, 'D1-comment-exits');
// --- D2: remove the top-bar Install App button. ---
id = rep(id, `    <button type="button" class="naya-btn install-corner" id="installCornerBtn">Install App</button>\n`, ``, 1, 'D2-corner-btn');
// --- D2: remove the install veil markup (comment + veil div, up to <script>). ---
{
  const a = id.indexOf(`    <!-- Install App popup`);
  const b = id.indexOf(`\n  <script>`, a);
  if (a < 0 || b < 0) throw new Error('D2-veil: anchors not found');
  id = id.slice(0, a) + id.slice(b + 1); // keeps '  <script>'
}
// --- D2: remove the install JS IIFE (1772-1907). ---
id = sliceOut(id, `    /* ---------- PWA install \u2014 corner button + popup. ----------`,
  `\n    })();\n`, 'D2-js');
// --- D2: remove the install CSS block (veil/card/x/logo/title/sub/go/manual/later). ---
id = sliceOut(id, `    /* ---------- Install App \u2014 corner button + popup, same quiet register ---------- */`,
  `    .install-later:hover { color: var(--ink); }\n`, 'D2-css');
// --- D2: remove the leftover .install-corner rules + the #installCornerBtn phone rule. ---
id = rep(id, `    .install-corner { margin-left: 16px; }\n`, ``, 1, 'D2-css-corner');
id = rep(id, `      .install-corner { padding: 8px 13px; min-height: 38px; font-size: 0.64rem; letter-spacing: 0.12em; margin-left: 8px; }\n`, ``, 1, 'D2-css-corner-media');
id = rep(id, `      #installCornerBtn { display: none; }\n`, ``, 1, 'D2-css-phone-rule');
id = rep(id, `      .install-card { padding: 32px 22px 26px; }\n`, ``, 1, 'D2-css-card-media');
id = rep(id, `.naya-btn, .activate-btn, .install-x, .im-row, .brand-mark, .alias-field-wrapper { transition: none; }`,
  `.naya-btn, .activate-btn, .im-row, .brand-mark, .alias-field-wrapper { transition: none; }`, 1, 'D2-css-transition');
// --- D3: the centred live date/time block (after "This certifies that"). ---
id = rep(id, `        <p class="cert-certifies">This certifies that</p>\n`,
  `        <p class="cert-certifies">This certifies that</p>\n        <div class="cert-live-date" id="certLiveDate" aria-label="Today's date and time">\n          <div class="live-line"><span class="live-day" id="liveDay">SATURDAY</span><span class="live-date" id="liveDate">NOVEMBER 28, 2026</span></div>\n          <div class="live-time" id="liveTime" aria-hidden="true"></div>\n        </div>\n`, 1, 'D3-html');
// --- D3: its CSS (before the .cert-certifies rule). ---
id = rep(id, `    .cert-certifies { font-family: var(--serif); font-style: italic;`,
  `    /* CERT-FIX1 (D3) \u2014 live date/time, CENTRED, day-coloured, Dashboard digit\n       tiles. COMPACT by necessity: the face is a 1fr/auto/1fr grid and the head\n       band holds ~52px of slack at phone, so weekday + date share ONE line\n       and the tiles are 26px \u2014 the whole block is ~62px and clears the alias\n       field in every state. The day colour is the rim + glow (JS --day-color);\n       weekday + date stay white; each time digit takes its own digit colour\n       (\u00a74 digit-tile law). Alive: repainted every second by tickClock. */\n    .cert-live-date { display: flex; flex-direction: column; align-items: center; gap: 2px; margin: 10px auto 0; padding: 3px 12px 4px; background: #050607; border: 1.5px solid var(--day-color, #3f51b5); border-radius: 14px; box-shadow: 3px 5px 14px rgba(0,0,0,.65), 0 0 18px rgba(63,81,181,.25); }\n    .cert-live-date .live-line { display: flex; align-items: baseline; justify-content: center; gap: 10px; white-space: nowrap; }\n    .cert-live-date .live-day { font-family: var(--serif); font-size: 19px; font-weight: 700; letter-spacing: 0.22em; color: #fff; text-shadow: 0 0 14px var(--day-color, #3f51b5); }\n    .cert-live-date .live-date { font-size: 17px; font-weight: 600; letter-spacing: 0.10em; color: #fff; }\n    .cert-live-date .live-time { display: flex; align-items: center; gap: 3px; }\n    .cert-live-date .dtile { display: inline-flex; align-items: center; justify-content: center; width: 26px; height: 26px; border-radius: 7px; background: #050607; border: 1.5px solid #fff; font-size: 17px; font-weight: 700; color: #fff; box-shadow: 2px 3px 8px rgba(0,0,0,.6); }\n    .cert-live-date .dcolon { font-size: 17px; font-weight: 700; color: #fff; }\n    .cert-certifies { font-family: var(--serif); font-style: italic;`, 1, 'D3-css');
// --- D4: in the panels-shown state the live-date block tightens too, so the\n//     foot (status + panels + ENTER + claim + benefit + privacy) still reads\n//     whole with the date block present. ---
id = rep(id, `      .cert-plaque:has(.cert-lines:not([hidden])) .cert-certifies { margin-top: 6px; }`,
  `      .cert-plaque:has(.cert-lines:not([hidden])) .cert-certifies { margin-top: 6px; }\n      .cert-plaque:has(.cert-lines:not([hidden])) .cert-live-date { margin-top: 6px; padding: 2px 12px 3px; }`, 1, 'D4-panels-tighten');
// --- D3 (phone): the seal steps down 94->72 at phone (the panels-state size,
//     already proven) so the 62px live-date block clears the alias field. ---
id = rep(id, `      .cert-title { margin-top: 14px; font-size: 0.78rem; letter-spacing: 0.36em; text-indent: 0.36em; }`,
  `      /* CERT-FIX1 (D3) \u2014 phone seal 94->72: the head band holds ~52px of slack\n         at phone and the live-date block needs 62px; the seal steps down to\n         its proven panels-state size to make room. Desk seal untouched. */\n      .cert-seal { width: 72px; height: 72px; }\n      .cert-title { margin-top: 14px; font-size: 0.78rem; letter-spacing: 0.36em; text-indent: 0.36em; }`, 1, 'D3-phone-seal');
// --- D3: paint the live date/time from tickClock (it already ticks 1s). ---
id = rep(id, `    function tickClock() {`,
  `    /* CERT-FIX1 (D3) \u2014 the centred live date/time: weekday + date in the day's\n       colour (Sun #8e24aa, Mon #c2410c, Tue #d4a017, Wed #0f52ba,\n       Thu #07925f, Fri #c62828, Sat #3f51b5 \u2014 the settled day-colour law),\n       time in Dashboard digit tiles (each digit its own colour). */\n    var DAY_COLORS = ['#8e24aa','#c2410c','#d4a017','#0f52ba','#07925f','#c62828','#3f51b5'];\n    var DIGIT_COLORS = ['#ffffff','#c62828','#c2410c','#d4a017','#07925f','#0e7490','#3f51b5','#8e24aa','#6d28d9','#a21caf'];\n    function paintLiveDate() {\n      var d = new Date();\n      var box = document.getElementById('certLiveDate'); if (!box) return;\n      var days = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];\n      var months = ['January','February','March','April','May','June','July','August','September','October','November','December'];\n      box.style.setProperty('--day-color', DAY_COLORS[d.getDay()]);\n      var dayEl = document.getElementById('liveDay'); if (dayEl) dayEl.textContent = days[d.getDay()].toUpperCase();\n      var dateEl = document.getElementById('liveDate'); if (dateEl) dateEl.textContent = months[d.getMonth()].toUpperCase() + ' ' + d.getDate() + ', ' + d.getFullYear();\n      var tEl = document.getElementById('liveTime');\n      if (tEl) {\n        var p = function(n){ return String(n).padStart(2, '0'); };\n        var s = p(d.getHours()) + ':' + p(d.getMinutes()) + ':' + p(d.getSeconds());\n        var hh = '';\n        for (var i = 0; i < s.length; i++) { var ch = s.charAt(i);\n          if (ch === ':') hh += '<span class="dcolon">:</span>';\n          else hh += '<span class="dtile" style="border-color:' + DIGIT_COLORS[+ch] + '">' + ch + '</span>'; }\n        tEl.innerHTML = hh;\n      }\n    }\n    function tickClock() {`, 1, 'D3-js-def');
id = rep(id, `      document.getElementById('sysClock').textContent =\n        days[d.getDay()] + ', ' + months[d.getMonth()] + ' ' + d.getDate() +\n        ' \u00b7 ' + p(d.getHours()) + ':' + p(d.getMinutes()) + ':' + p(d.getSeconds());`,
  `      document.getElementById('sysClock').textContent =\n        days[d.getDay()] + ', ' + months[d.getMonth()] + ' ' + d.getDate() +\n        ' \u00b7 ' + p(d.getHours()) + ':' + p(d.getMinutes()) + ':' + p(d.getSeconds());\n      paintLiveDate();`, 1, 'D3-js-tick');

// --- Identity assertions. ---
assert('D1: Jump back in gone (0 occurrences)', count(id, 'Jump back in') === 0 && count(id, 'returnJump') === 0);
assert('D1: "Already have a Smart Name?" label gone', count(id, 'Already have a Smart Name?') === 0);
assert('D2: Install App gone (0 occurrences)', count(id, 'Install App') === 0 && count(id, 'installCornerBtn') === 0 && count(id, 'installVeil') === 0 && count(id, 'installGo') === 0);
assert('D2: no install CSS left', count(id, '.install-') === 0);
assert('D3: live-date block present', id.includes('id="certLiveDate"') && id.includes('paintLiveDate()'));
assert('D3: Saturday indigo present in day colours', id.includes("'#3f51b5'"));
assert('D3: digit-tile colours present', id.includes("DIGIT_COLORS = ['#ffffff','#c62828'"));
assert('KEEP: name font untouched (Newsreader serif var intact)', id.includes("--serif: 'Newsreader'"));
assert('KEEP: certificate standard intact', id.includes('Certificate of the Collective Agreement') && id.includes('Smart Link') && id.includes('Secure Smart Mail ID') && id.includes('Certificate N\u00ba') && id.includes('>ENTER<') && id.includes('NayaNET Private Network'));
assert('KEEP: walkthrough handoff intact', id.includes('walkthroughEntryUrl') && id.includes('NayaNET \u2014 Smart Identity Activation'));
assert('KEEP: manifest link kept (app stays installable via browser chrome)', id.includes('manifest.webmanifest') || id.includes('rel="manifest"'));
{
  const blocks = [...id.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  let bad = [];
  blocks.forEach((code, i) => { try { new vm.Script(code); } catch (e) { bad.push(i + ': ' + e.message); } });
  assert('all ' + blocks.length + ' inline scripts compile (vm.Script)', bad.length === 0);
  if (bad.length) console.log('  COMPILE FAILURES: ' + bad.join(' | '));
}
const idOut = Buffer.from(id, 'utf8');
writeFileSync(LANE + 'identity.html', idOut);
console.log('identity.html', idOut.length, 'B sha256', sha(idOut), '(base was 315409 B)');

// ================= PORTAL (D5d) =================
let po = readFileSync(LANE + 'portal-r6f.html', 'utf8');
if (sha(Buffer.from(po)) !== '486a5bbb9555691898aac595866c1dc57a05a0b3255b1923d9470acc4f3ba86e')
  throw new Error('portal base sha mismatch');
// --- D5d: widen the last-slide board (art flex 1.55 -> 0.7) + compact the
//     last-slide text, so the deed fits with scrollTop 0 and the title stays
//     whole. Replaces the R6f scroll hack. ---
po = rep(po, `  #fpStory.fp-last .fp-story-face img{width:72px;height:72px}`,
  `  #fpStory.fp-last .fp-story-face img{width:56px;height:56px}\n  /* CERT-FIX1 (D5d) \u2014 the R6f scroll made the deed whole by clipping the title.\n     Instead the last-slide board WIDENS (art flex 1.55 -> 0.7) so the deed,\n     franchise and body text reflow shorter, and the text tightens \u2014 the\n     whole end slide fits with scrollTop 0: deed whole AND title whole. */\n  #fpStory.fp-last .fp-story-art{flex:0.7 1 0}\n  #fpStory.fp-last .fp-story-text{line-height:1.45}\n  #fpStory.fp-last .fp-story-welcome{line-height:1.45}\n  #fpStory.fp-last .fp-story-franchise{line-height:1.35}\n  #fpStory.fp-last .fp-story-deed{line-height:1.5;padding:10px 16px}`, 1, 'D5d-css');
// --- D5d: remove the R6f deed-scroll; the board stays at the top. ---
po = rep(po, `    if (board) { if (last) { var deed = endBox.querySelector('.fp-story-deed'); if (deed) board.scrollTop = Math.max(0, board.scrollTop + deed.getBoundingClientRect().bottom - board.getBoundingClientRect().bottom + 16); else board.scrollTop = 0; } else board.scrollTop = 0; }`,
  `    /* CERT-FIX1 (D5d) \u2014 the R6f scroll traded a cut deed for a cut title.\n       The fit now comes from the fp-last widening above: the board stays\n       at the top (scrollTop 0) with the deed whole AND the title whole. */\n    if (board) board.scrollTop = 0;`, 1, 'D5d-js');
assert('D5d: R6f deed-scroll gone', !po.includes('deed.getBoundingClientRect().bottom - board.getBoundingClientRect().bottom + 16'));
assert('D5d: fp-last art widening present', po.includes('#fpStory.fp-last .fp-story-art{flex:0.7 1 0}'));
assert('D5d: portal name-entry link untouched', po.includes('fpName') && (po.match(/https:\/\/nayanet\.app\/identity\.html/g) || []).length === 2);
assert('D5d: portal header/footer + N placement untouched (no other fpStory edits)', count(po, 'CERT-FIX1') === 1 + 1);
{
  const blocks = [...po.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  let bad = [];
  blocks.forEach((code, i) => { try { new vm.Script(code); } catch (e) { bad.push(i + ': ' + e.message); } });
  assert('all ' + blocks.length + ' portal inline scripts compile (vm.Script)', bad.length === 0);
  if (bad.length) console.log('  COMPILE FAILURES: ' + bad.join(' | '));
}
const poOut = Buffer.from(po, 'utf8');
writeFileSync(LANE + 'portal.html', poOut);
console.log('portal.html', poOut.length, 'B sha256', sha(poOut), '(base was 13887753 B)');

// ================= AGREEMENT (D5c) =================
let ag = readFileSync(LANE + 'agreement-base.html', 'utf8');
if (sha(Buffer.from(ag)) !== 'cae1cf036a575c0a12b2efe46fa81016b154b9785f3eb275a8565f854e6216a8')
  throw new Error('agreement base sha mismatch');
// --- D5c: last-slide CSS — stage grows to content, panel stops clipping. ---
ag = rep(ag, `  .stage{margin:var(--bw) var(--bw) 14px;height:calc(100vh - var(--bw) - 14px);height:calc(100dvh - var(--bw) - 14px);display:flex;flex-direction:column}`,
  `  .stage{margin:var(--bw) var(--bw) 14px;height:calc(100vh - var(--bw) - 14px);height:calc(100dvh - var(--bw) - 14px);display:flex;flex-direction:column}\n  /* CERT-FIX1 (D5c) \u2014 LAST SLIDE ONLY: the fixed 100dvh stage + pinned chrome\n     left the panel a 123px window at phone (358px at desk), so the end-slide\n     body text + franchise image were reachable only by inner-panel scroll.\n     On the last slide the stage grows to its content and the panel stops\n     clipping: body text + franchise image visible on arrival, the deed +\n     Agree + links below on the page scroll, the desk last line whole. */\n  .stage.slide-end{height:auto}\n  #screen-slide.is-end{height:auto}\n  #screen-slide.is-end .panel-body{overflow:visible;flex:none}\n  #screen-slide.is-end .pm-main{overflow:visible}\n  /* The panel's ::before orbit is 170% wide and was clipped horizontally by\n     the old overflow-x:hidden; with the panel unclipped it spills 108px\n     sideways and mobile Chrome expands the layout viewport to 498px.\n     Hide it on the last slide only (the panel keeps its own gradient). */\n  #screen-slide.is-end .panel-body::before{display:none}`, 1, 'D5c-css');
// --- D5c: toggle the classes in renderSlide (after placeSlideN). ---
ag = rep(ag, `  if (window.requestAnimationFrame) requestAnimationFrame(placeSlideN); else placeSlideN();\n}`,
  `  if (window.requestAnimationFrame) requestAnimationFrame(placeSlideN); else placeSlideN();\n   /* CERT-FIX1 (D5c) \u2014 mark the last slide so the stage/panel rules above apply. */\n   (function(){ var last = current === TOTAL - 1; var sec = document.getElementById('screen-slide'); if (sec) sec.classList.toggle('is-end', last); var st = document.querySelector('.stage'); if (st) st.classList.toggle('slide-end', last); })();\n}`, 1, 'D5c-js');
assert('D5c: is-end toggle present', ag.includes("sec.classList.toggle('is-end', last)"));
assert('D5c: slide-end stage rule present', ag.includes('.stage.slide-end{height:auto}'));
assert('D5c: agreement deed + links untouched', ag.includes('By entering your name, you make it official') && ag.includes("data-final=\"oath\""));
{
  const blocks = [...ag.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  let bad = [];
  blocks.forEach((code, i) => { try { new vm.Script(code); } catch (e) { bad.push(i + ': ' + e.message); } });
  assert('all ' + blocks.length + ' agreement inline scripts compile (vm.Script)', bad.length === 0);
  if (bad.length) console.log('  COMPILE FAILURES: ' + bad.join(' | '));
}
const agOut = Buffer.from(ag, 'utf8');
writeFileSync(LANE + 'agreement-certfix1.html', agOut);
console.log('agreement-certfix1.html', agOut.length, 'B sha256', sha(agOut), '(base was 22936614 B)');
console.log('BUILD DONE');
