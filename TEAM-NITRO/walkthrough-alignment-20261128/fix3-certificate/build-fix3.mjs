// Build FIX3 (Certificate lane) from the verified fix2 base.
//   identity-base.html (392,603 B, ccecbd70...) -> identity-fix3.html
//   portal-base.html   (13,978,847 B, e3533632...) -> portal-fix3.html
// Every anchor must match exactly once; any miss aborts (no silent no-op).
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const sha = b => createHash('sha256').update(b).digest('hex');
const DIR = new URL('./', import.meta.url).pathname;

let identity = readFileSync(DIR + 'identity-base.html', 'utf8');
let portal = readFileSync(DIR + 'portal-base.html', 'utf8');
if (sha(Buffer.from(identity)) !== 'ccecbd705d6c4de280c2d1f516117099663890e367c296a092fde97658808610')
  throw new Error('identity-base sha mismatch');
if (sha(Buffer.from(portal)) !== 'e35336327ccfbd44c2c1c4ec1537c99165898cbffeab8f8379ccdd3643ad7d35')
  throw new Error('portal-base sha mismatch');

function rep(src, anchor, replacement, label) {
  const n = src.split(anchor).length - 1;
  if (n !== 1) throw new Error(`anchor "${label}" matched ${n}x (want 1)`);
  return src.replace(anchor, replacement);
}

// ---------- IDENTITY ----------
// (1) FIX3 CSS block, after the FIX2b glue style (last <style> in <head>).
const GLUE_END = '#enterBtn.enter-btn .ab-face{border-radius:999px;}</style>';
const FIX3_CSS = `#enterBtn.enter-btn .ab-face{border-radius:999px;}</style>
<style>/* FIX3 — Certificate overlap + foot fit (2026-11-29).
   MEASURED ROOT CAUSE (not the v2.10 echo-clearance guess): the head
   band's content (~345px at 1440x900, ~300px at 390x844) EXCEEDS its
   1fr track, and .face-zone{min-height:0} lets it spill down over the
   centre band — so the plaque covers the echo AND the certified name
   alike (name-vs-plaque 19,859 sq px at 1440x900 taken, 14,541 at
   390x844 taken, 6,260 certified). The foot then overflows the card
   (privacy 6.2px past at 1440x900 taken, 24.6px past at 390x844
   available) and the bottom frame-stone + corner crests sit on the
   privacy line. THE FIX, all by the page's own proven patterns:
   (a) the seal steps down to its panels-state size whenever the
   Smart Link / Mail panels are shown (the phone cure, extended to
   desktop, composing + certified — the panels are shown in both);
   (b) the head rhythm tightens in the panels state; (c) the echo
   steps down under 900px heights (the existing 820px step,
   extended); (d) the v2.11.1 foot rhythm extends to the TAKEN
   state, whose fit the v2.11.1 measurement wrongly claimed;
   (e) the phone panels foot compresses further; (f) 600-700px
   heights fit the grid instead of scrolling the face. Nothing is
   removed, no copy moves, no depth value changes, heading + name
   font untouched (captain decisions). */
@media (min-width: 641px) and (max-height: 900px) {
  .cert-name { font-size: clamp(2.4rem, 6.4vw, 4.1rem); }
  .cert-seal { width: 102px; height: 102px; }
}
.cert-plaque:has(.cert-lines:not([hidden])) .cert-seal { width: 72px; height: 72px; }
.cert-plaque:has(.cert-lines:not([hidden])) .cert-jewels { margin-top: 6px; }
.cert-plaque:has(.cert-lines:not([hidden])) .cert-title { margin-top: 4px; }
.cert-plaque:has(.cert-lines:not([hidden])) .cert-certifies { margin-top: 6px; }
.cert-plaque:has(.cert-lines:not([hidden])) .cert-live-date { margin-top: 6px; padding: 2px 12px 3px; }
.cert-plaque:has(.cert-lines:not([hidden])) .face-head { padding-top: 6px; }
.cert-plaque:has(.cert-lines:not([hidden])) .identity-face { padding-top: 12px; }
@media (min-width: 641px) {
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):has(.alias-status[data-state="taken"]) .alias-status { margin-top: 2px; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):has(.alias-status[data-state="taken"]) .cert-lines { margin-top: 6px; gap: 4px; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):has(.alias-status[data-state="taken"]) .cert-line { padding: 5px 18px 6px; gap: 2px; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):has(.alias-status[data-state="taken"]) .activate-btn { margin-top: 2px; min-height: 52px; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):has(.alias-status[data-state="taken"]) .cert-benefit { margin-top: 2px; line-height: 1.45; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):has(.alias-status[data-state="taken"]) .cert-privacy { margin-top: 2px; line-height: 1.42; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):not(:has(.alias-status[data-state="taken"])) .alias-status { margin-top: 2px; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):not(:has(.alias-status[data-state="taken"])) .cert-lines { margin-top: 6px; gap: 4px; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):not(:has(.alias-status[data-state="taken"])) .cert-line { padding: 5px 18px 6px; gap: 2px; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):not(:has(.alias-status[data-state="taken"])) .activate-btn { margin-top: 2px; min-height: 52px; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):not(:has(.alias-status[data-state="taken"])) .cert-claim { margin-top: 4px; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):not(:has(.alias-status[data-state="taken"])) .cert-benefit { margin-top: 2px; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):not(:has(.alias-status[data-state="taken"])) .cert-privacy { margin-top: 2px; }
}
@media (max-width: 640px) {
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-seal { width: 64px; height: 64px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .face-head { padding-top: 4px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .identity-face { padding-top: 8px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-jewels { margin-top: 4px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-title { margin-top: 2px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-certifies { margin-top: 4px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-live-date { margin-top: 4px; padding: 1px 12px 2px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .alias-status { margin-top: 0; }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-lines { margin-top: 2px; gap: 2px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-line { padding: 2px 18px 4px; gap: 2px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .id-box-value { font-size: 1.08rem; }
  .cert-plaque:has(.cert-lines:not([hidden])) .activate-btn { margin-top: 0; min-height: 44px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-claim { margin-top: 2px; font-size: 1.12rem; }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-benefit { margin-top: 0; line-height: 1.35; }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-privacy { margin-top: 0; line-height: 1.35; }
  .cert-plaque:has(.cert-lines:not([hidden])):has(.alias-status[data-state="taken"]) .face-foot { margin-top: 6px; }
}
@media (max-height: 800px) {
  .cert-name { font-size: clamp(2.1rem, 5.4vw, 3.4rem); }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-seal { width: 56px; height: 56px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .alias-field-wrapper { padding: 10px 18px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .identity-face { padding-top: 8px; padding-bottom: 12px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .face-head { padding-top: 4px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-jewels { margin-top: 4px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-title { margin-top: 2px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-certifies { margin-top: 4px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-live-date { margin-top: 4px; padding: 1px 12px 2px; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])) .activate-btn { min-height: 48px; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])) .cert-claim { font-size: 1.12rem; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])) .id-box-value { font-size: 1.08rem; }
  /* FIX3c — the ENTER button is 69px tall at every viewport, and the
     driver is NOT min-height (58px base; my 52/48/44 cuts changed
     nothing) but .ab-content's 14px vertical padding + the 1.34rem
     title: 28 + ~24 + border. At short heights the button steps
     down the same way the seal does: padding 14 -> 8 saves 12px
     of foot, no text size touched (title stays 1.34rem). */
  #enterBtn .ab-content { padding: 8px 20px; }
}
@media (min-width: 641px) and (max-height: 800px) {
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):has(.alias-status[data-state="taken"]) .cert-lines { margin-top: 2px; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):has(.alias-status[data-state="taken"]) .cert-line { padding: 4px 18px 5px; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):has(.alias-status[data-state="taken"]) .activate-btn { margin-top: 0; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):has(.alias-status[data-state="taken"]) .cert-benefit { margin-top: 0; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):has(.alias-status[data-state="taken"]) .cert-privacy { margin-top: 0; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):not(:has(.alias-status[data-state="taken"])) .cert-lines { margin-top: 2px; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):not(:has(.alias-status[data-state="taken"])) .cert-line { padding: 4px 18px 5px; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):not(:has(.alias-status[data-state="taken"])) .activate-btn { margin-top: 0; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):not(:has(.alias-status[data-state="taken"])) .cert-claim { margin-top: 2px; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):not(:has(.alias-status[data-state="taken"])) .cert-benefit { margin-top: 0; }
  .cert-plaque:not(.is-certified):has(.cert-lines:not([hidden])):not(:has(.alias-status[data-state="taken"])) .cert-privacy { margin-top: 0; }
}
@media (min-height: 600px) and (max-height: 700px) {
  .identity-face { display: grid; }
  .cert-plaque.is-certified .identity-face { display: grid; }
  .identity-face .face-zone { flex-shrink: 1; }
  .activation-stage { padding-bottom: 0; }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-seal { width: 40px; height: 40px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .face-head { padding-top: 4px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .identity-face { padding-top: 8px; padding-bottom: 0; }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-jewels { margin-top: 4px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-title { margin-top: 2px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-certifies { margin-top: 4px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-live-date { margin-top: 4px; padding: 1px 12px 2px; }
  .cert-name { font-size: clamp(1.9rem, 10vw, 2.6rem); }
  .cert-plaque:has(.cert-lines:not([hidden])) .alias-field-wrapper { padding: 8px 18px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-line { padding: 1px 18px 3px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .activate-btn { min-height: 40px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-claim { font-size: 1.12rem; margin-top: 0; }
}
</style>`;
identity = rep(identity, GLUE_END, FIX3_CSS, 'glue-end');

// (2) JS one-line echo fit: the echo lane is sized for ONE line, so a long
// typed name shrinks to fit its line instead of wrapping into the plaque.
// Composing only — updateSmartCredentials returns early when certified.
const FIT_FN = `    /* FIX3 — one-line echo: the echo lane is sized for ONE line, so a
       long typed name shrinks to fit its line instead of wrapping into
       the plaque. Composing only; the certified name keeps its wrap. */
    function fitCertEcho(el) {
      if (!el) return;
      el.style.whiteSpace = 'nowrap';
      el.style.fontSize = '';
      var fs = parseFloat(window.getComputedStyle(el).fontSize) || 0;
      var guard = 0;
      while (el.scrollWidth > el.clientWidth && fs > 20 && guard++ < 40) {
        fs -= 2; el.style.fontSize = fs + 'px';
      }
    }
    function updateSmartCredentials() {`;
identity = rep(identity, '    function updateSmartCredentials() {', FIT_FN, 'updateSmartCredentials-def');
identity = rep(identity,
  "if (nameEl) { nameEl.textContent = prettyName(currentAlias); nameEl.hidden = false; }",
  "if (nameEl) { nameEl.textContent = prettyName(currentAlias); nameEl.hidden = false; fitCertEcho(nameEl); }",
  'echo-paint');
// Certified painters must clear the composing fit (same element carries
// the inline nowrap/shrink into the certified document otherwise).
identity = rep(identity,
  "if (nm) { nm.textContent = certName; nm.hidden = !certName; }",
  "if (nm) { nm.style.whiteSpace = ''; nm.style.fontSize = ''; nm.textContent = certName; nm.hidden = !certName; }",
  'own-restore-paint');
identity = rep(identity,
  "if (heroEl) { var heroName = ''; try { heroName = localStorage.getItem('nayanet_smart_name') || ''; } catch(e){} heroEl.textContent = heroName; heroEl.hidden = !heroName; }",
  "if (heroEl) { var heroName = ''; try { heroName = localStorage.getItem('nayanet_smart_name') || ''; } catch(e){} heroEl.style.whiteSpace = ''; heroEl.style.fontSize = ''; heroEl.textContent = heroName; heroEl.hidden = !heroName; }",
  'stamp-paint');

// ---------- PORTAL ----------
// Defect 2 (fix2 checker): "This is me" hidden on staged, visible on live.
// The button goes to /identity.html (staged-relative, stays in staging),
// exactly what Shawn's live screenshot shows. Unhide it in the returning view.
const HIDE_RULE = "body.fp-returning #thisIsMeLine{display:none!important}\n";
const nHide = portal.split(HIDE_RULE).length - 1;
if (nHide !== 1) throw new Error(`portal hide-rule matched ${nHide}x (want 1)`);
portal = portal.replace(HIDE_RULE, '/* FIX3 — "This is me" shows in the returning view, as on live (fix2 checker defect 2). Its tap goes to /identity.html, staged-relative. */\n');

writeFileSync(DIR + 'identity-fix3.html', identity);
writeFileSync(DIR + 'portal-fix3.html', portal);
console.log('identity-fix3.html', identity.length, 'B sha256', sha(Buffer.from(identity)));
console.log('portal-fix3.html', portal.length, 'B sha256', sha(Buffer.from(portal)));
console.log('identity delta B:', identity.length - 392603, ' portal delta B:', portal.length - 13978847);
