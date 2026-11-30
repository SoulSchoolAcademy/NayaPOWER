// build-certfix9.mjs — CERT-FIX9 maker build (Certificate lane, official-set rollout).
// BASE: LIVE nayanet.app/identity.html ONLY (310,386 B). No staged base.
// SOURCES (only): official preview + gauge-swap lock (hashes asserted), fix7 staged
//   bytes for the proven privacy panel only (ported verbatim, provenance recorded).
// Every edit is an enumerated op with an exact-count assert; the script then runs the
// inverse ops and asserts the output reconstructs the live bytes byte-for-byte.
import fs from 'node:fs';
import crypto from 'node:crypto';
import vm from 'node:vm';

const W = '/home/hatch/workspace/team-nitro/portal-frontpage-fix-20261125/cert-fix9/maker/';
const LIVE = W + 'identity-live.html';
const OUT = W + 'identity.html';
const PREVIEW = '/home/hatch/workspace/team-nitro/official-n-icon-set/full-set-gauge-swap.html';
const LOCK = '/home/hatch/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261129-Full-Set-GaugeSwap.html';
const LOCK28 = '/home/hatch/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html';
const F7 = '/home/hatch/workspace/team-nitro/portal-frontpage-fix-20261125/fix8/identity-base.html';

const sha = (s) => crypto.createHash('sha256').update(s).digest('hex');
const read = (p) => fs.readFileSync(p, 'utf8');
const fail = (m) => { console.error('FAIL: ' + m); process.exit(1); };

const live = read(LIVE);
const preview = read(PREVIEW);
const lock = read(LOCK);
const lock28 = read(LOCK28);
const f7 = read(F7);

// ---- Gate 1: source fingerprints (do NOT delete / do NOT modify these files) ----
const checks = [
  ['live', sha(live), '1b721d5ccb8400dd8d16c7be6fa1240c5899dce500168710ae96bc4e6e328131', live.length],
  ['preview', sha(preview), 'a3ddfeacb61624fa16ea73e97404a6070720401535d26227e8a187fc8e288c8b', preview.length],
  ['lock29gs', sha(lock), 'ee06238a14f0da3aca9e929972ebe62fcc57062e44dbcdd433846df88b09ac9f', lock.length],
  ['lock28', sha(lock28), '8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971', lock28.length],
  ['fix7base', sha(f7), '630b667bbc28880322af9bc7cc8ec8e3df2dc3badeff6a6a8c472796a0f46907', f7.length],
];
for (const [n, got, want, len] of checks) {
  console.log(`${n}: ${Buffer.byteLength(n === 'live' ? live : n === 'preview' ? preview : n === 'lock29gs' ? lock : n === 'lock28' ? lock28 : f7)} B sha ${got.slice(0, 12)}… ${got === want ? 'MATCH' : 'MISMATCH want ' + want}`);
  if (got !== want) fail(n + ' fingerprint mismatch');
}

// ---- helpers ----
function balanced(s, openIdx) { // openIdx = index of '{'; returns end index (exclusive) of matching '}'
  let d = 0;
  for (let i = openIdx; i < s.length; i++) {
    if (s[i] === '{') d++;
    else if (s[i] === '}') { d--; if (d === 0) return i + 1; }
  }
  fail('unbalanced braces from ' + openIdx);
}
function ruleBlock(s, startMarker) {
  const i = s.indexOf(startMarker);
  if (i < 0) fail('marker not found: ' + startMarker);
  const brace = s.indexOf('{', i);
  return s.slice(i, balanced(s, brace));
}
function countIn(s, sub) { return s.split(sub).length - 1; }

// ---- Harvest from the official preview ----
// E1: the .orb system (comment "Every icon shares this builder" through just before the hero-frame wings/emblem furniture).
const orbStartMark = 'Every icon shares this builder';
let i0 = preview.indexOf(orbStartMark);
if (i0 < 0) fail('orb comment missing');
const orbStart = preview.lastIndexOf('/*', i0);
const orbEndMark = '/* winged crown frame behind the hero */';
const orbEnd = preview.indexOf(orbEndMark);
if (orbEnd < 0) fail('hero-frame marker missing');
const ORB_CSS = preview.slice(orbStart, orbEnd).replace(/\s+$/, '');
for (const must of ['.orb{', '@keyframes spinCW', '@keyframes spinCCW', '@keyframes breatheGlow', '.orb .n-letter{', '.orb .marble{', 'data:image/webp;base64']) {
  if (!ORB_CSS.includes(must)) fail('ORB_CSS missing ' + must);
}
if (ORB_CSS.includes('hero-frame')) fail('ORB_CSS must exclude the wings/emblem furniture');
// E2: the three official .nb-official .n-letter rules, in file order.
const nletterRules = [];
{
  const re = /\.orb\.nb-official \.n-letter\{/g;
  let m;
  while ((m = re.exec(preview)) !== null) {
    const brace = preview.indexOf('{', m.index);
    nletterRules.push(preview.slice(m.index, balanced(preview, brace)));
  }
}
if (nletterRules.length !== 3) fail('expected 3 nb-official n-letter rules, got ' + nletterRules.length);
// E3: D5 deltas block (comment through end of first <style>).
const d5Start = preview.indexOf('/* ==== OFFICIAL D5 deltas');
if (d5Start < 0) fail('D5 block missing');
const styleClose = preview.indexOf('</style>', d5Start);
const D5_CSS = preview.slice(d5Start, styleClose).replace(/\s+$/, '');
for (const must of ['D5-1', 'D5-2', '.orb.nb-official']) if (!D5_CSS.includes(must)) fail('D5_CSS missing ' + must);
// E4: ripple + breathe keyframes.
const RIPPLE = ruleBlock(preview, '@keyframes rippleOut');
const BREATHE = ruleBlock(preview, '@keyframes breathe{');
// E5: orb-btn reset + focus-visible.
const ORB_BTN_RESET = ruleBlock(preview, 'button.orb, .orb-btn{') + '\n' + ruleBlock(preview, '.orb-btn:focus-visible, button:focus-visible{');
// E6: .fs-push (base + both :active rules).
const FS_PUSH = [ruleBlock(preview, '.fs-push{')].concat([...preview.matchAll(/\.fs-push:active\{[^}]*\}/g)].map((m) => m[0])).join('\n');
if (countIn(FS_PUSH, '.fs-push:active') !== 2) fail('expected 2 .fs-push:active rules');
// E7: the set's enter-btn pill.
const ENTER_BTN_CSS = ruleBlock(preview, '.enter-btn{') + '\n' + ruleBlock(preview, '.enter-btn .orb{');
// E8: builder functions — run the HARVESTED orbHTML + svgFor in a vm, never retyped.
function fnSource(s, name) {
  const i = s.indexOf('function ' + name + '(');
  if (i < 0) fail('function missing: ' + name);
  const brace = s.indexOf('{', i);
  return s.slice(i, balanced(s, brace));
}
const orbHTMLSrc = fnSource(preview, 'orbHTML');
const svgForSrc = fnSource(preview, 'svgFor');
function glyph(name) {
  const re = new RegExp(name + ": '([^']*)'");
  const m = preview.match(re);
  if (!m) fail('glyph missing: ' + name);
  return m[1];
}
const INFO_GLYPH = glyph('info');
const ENTER_GLYPH = glyph('enter');
const ctx = { GLYPHS: { info: INFO_GLYPH, enter: ENTER_GLYPH } };
vm.createContext(ctx);
vm.runInContext(orbHTMLSrc + '\n' + svgForSrc + '\nthis.__orbHTML = orbHTML; this.__svgFor = svgFor;', ctx);
const N_LETTER = (() => {
  const m = preview.match(/var N = '([^']*)';/);
  if (!m) fail('N letter html missing');
  return m[1];
})();
const sealOrbInner = ctx.__orbHTML(N_LETTER);
const infoOrbInner = ctx.__orbHTML(ctx.__svgFor('info'));
const enterOrbInner = ctx.__orbHTML(ctx.__svgFor('enter'));
for (const [n, v] of [['sealOrb', sealOrbInner], ['infoOrb', infoOrbInner], ['enterOrb', enterOrbInner]]) {
  for (const must of ['<span class="cast">', '<span class="marble">', '<span class="ring ring-outer">', '<span class="ripple">']) {
    if (!v.includes(must)) fail(n + ' missing ' + must);
  }
}
if (!sealOrbInner.includes('<span class="n-letter">N</span>')) fail('seal orb has no N letter');
if (!infoOrbInner.includes('M12 11.2V16')) fail('info orb has no info glyph');
if (!enterOrbInner.includes('M4 12h12.5')) fail('enter orb has no enter glyph');
console.log('harvest: ORB_CSS ' + ORB_CSS.length + 'B sha ' + sha(ORB_CSS).slice(0, 12) + '…; D5 ' + D5_CSS.length + 'B sha ' + sha(D5_CSS).slice(0, 12) + '…; sealOrb ' + sealOrbInner.length + 'B; infoOrb ' + infoOrbInner.length + 'B; enterOrb ' + enterOrbInner.length + 'B');

// ---- Port from fix7 staged bytes: the proven privacy panel (CSS + section + JS) ----
function f7Rules(patterns) {
  const out = [];
  for (const p of patterns) {
    const hits = [...f7.matchAll(new RegExp(p, 'g'))].map((m) => m[0]);
    if (hits.length !== 1) fail('fix7 rule count for ' + p + ' = ' + hits.length);
    out.push(hits[0]);
  }
  return out.join('\n');
}
const PRIVACY_CSS = [
  // .cert-foot-row ×3, full rules incl. selectors (the taken-state one has a :has() prefix).
  ...[...f7.matchAll(/(?:^|\n)([^\n{}]*\.cert-foot-row \{[^}]*\})/g)].map((m) => m[1]),
  ruleBlock(f7, '@keyframes privacy-in'),
  ...f7Rules([
    '\\.cert-privacy-view \\{[^}]*\\}',
    '\\.cert-privacy-view\\[hidden\\] \\{[^}]*\\}',
    '\\.cert-privacy-head \\{[^}]*\\}',
    '\\.cert-privacy-text \\{[^}]*\\}',
    '\\.cert-privacy-close \\{[^}]*\\}',
    '\\.cert-privacy-close:hover \\{[^}]*\\}',
    '\\.cert-privacy-close:active \\{[^}]*\\}',
    '\\.cert-privacy-view:not\\(\\[hidden\\]\\) \\.cert-privacy-card \\{[^}]*\\}',
  ]),
  // .cert-privacy-card alone: anchored to line start (the :not([hidden]) rule also contains the text).
  (() => {
    const m = f7.match(/(?:^|\n)([ ]*\.cert-privacy-card \{[^}]*\})/);
    if (!m) fail('fix7 .cert-privacy-card rule missing');
    return m[1];
  })(),
].join('\n');
{
  const rows = [...f7.matchAll(/(?:^|\n)([^\n{}]*\.cert-foot-row \{[^}]*\})/g)];
  if (rows.length !== 3) fail('expected 3 .cert-foot-row rules, got ' + rows.length);
  if (!rows.some((m) => m[1].includes(':has('))) fail('taken-state foot-row rule missing');
}
const privSecStart = f7.indexOf('<section class="cert-privacy-view"');
const privSecEnd = f7.indexOf('</section>', privSecStart) + '</section>'.length;
let PRIVACY_SECTION = f7.slice(privSecStart, privSecEnd);
if (!PRIVACY_SECTION.includes('Claim your smart name')) fail('privacy section head missing');
// Privacy words: C4 + Shawn's 2026-11-29 dictation (photo/real name/identity private by
// default, public by choice, shared by consent; alias is your identity). All his words.
const NEW_PRIVACY_TEXT = 'Your alias is your Smart Link, your Smart Mail, and your identity in NayaNET. Your photo, your real name and your identity are private by default, public by choice, shared by consent. We don&rsquo;t sell your data, we don&rsquo;t read your messages, we don&rsquo;t listen to your calls, and we don&rsquo;t keep your data. Naya is a truly private, secure collective intelligence network.';
PRIVACY_SECTION = PRIVACY_SECTION.replace(/<p class="cert-privacy-text">[\s\S]*?<\/p>/, '<p class="cert-privacy-text">' + NEW_PRIVACY_TEXT + '</p>');
const privJsStart = f7.indexOf('/* CERT-FIX6 (2b)');
if (privJsStart < 0) fail('fix7 privacy JS missing');
const privJsEnd = f7.indexOf('})();', privJsStart) + '})();'.length;
const PRIVACY_JS = f7.slice(privJsStart, privJsEnd);
if (!PRIVACY_JS.includes("getElementById('certPrivacyView')")) fail('privacy JS incomplete');
console.log('port: PRIVACY_CSS ' + PRIVACY_CSS.length + 'B; section ' + PRIVACY_SECTION.length + 'B; JS ' + PRIVACY_JS.length + 'B');

// ---- Build the CERT-FIX9 <style> (transplant first, then cert overrides) ----
const FIX9_STYLE = `<style>
/* ================= CERT-FIX9 — official-set rollout (2026-11-29) =================
   Harvested byte-for-byte from the OFFICIAL SET ONLY:
   preview full-set-gauge-swap.html sha a3ddfeac… (D5 N, icon balls, pill).
   The wings/emblem hero-frame furniture was NOT brought in. The pink-9 tile
   is in the set as approved — untouched here, no recolour. */
${ORB_CSS}
${nletterRules.join('\n')}
${D5_CSS}
${RIPPLE}
${BREATHE}
${ORB_BTN_RESET}
${FS_PUSH}
${ENTER_BTN_CSS}
${PRIVACY_CSS}
/* ---- CERT-FIX9 overrides (cert sizing + Shawn's eye, live law) ---- */
/* Header: white, bigger, centred (Shawn 2026-11-29). */
.cert-title{ color:#ffffff; font-size:clamp(20px,5.2vw,25px); letter-spacing:.06em; text-indent:.06em; line-height:1.35; text-align:center; }
/* D5 N fills the live seal box at every live size (mirror of the live .cert-seal rules). */
.cert-seal .orb{ --s:116px; }
@media (max-height:820px){ .cert-seal .orb{ --s:102px; } }
@media (max-width:640px){
  .cert-seal .orb{ --s:94px; }
  .cert-plaque:has(.cert-lines:not([hidden])) .cert-seal .orb{ --s:72px; }
  .cert-plaque:has(.alias-status[data-state="taken"]) .cert-seal .orb{ --s:88px; }
}
/* ENTER: the set's pill, sized to the certificate; thin GREEN edge (C3 — green is like enter).
   The live .armed/.dim rules (purple) must not win over the green edge. */
#enterBtn{ display:flex; width:100%; max-width:460px; min-height:58px; justify-content:center; align-items:center; background:#050505; margin-top:10px;
  box-shadow:0 0 24px -4px rgba(47,232,158,.55), inset 0 0 14px -6px rgba(47,232,158,.55); }
#enterBtn.armed, #enterBtn.dim, #enterBtn:hover, #enterBtn.armed:hover, #enterBtn.dim:hover{ border-color:#2fe89e; }
/* Bottom: JUST the I, centred alone — the set's info icon ball (44px, fix7 geometry). */
.cert-info-btn{ flex:0 0 auto; width:44px; height:44px; padding:0; }
.cert-info-btn .orb{ --s:44px; }
</style>`;

// ---- Edit ops (each asserted; inverse recorded) ----
let out = live;
const inverse = []; // applied in reverse to reconstruct live
function rep(oldS, newS, n = 1, label = '') {
  if (n !== 1) fail('rep only supports n=1: ' + label);
  const c = countIn(out, oldS);
  if (c !== n) fail(`rep ${label}: count ${c} != ${n} for ${JSON.stringify(oldS.slice(0, 80))}`);
  const idx = out.indexOf(oldS);
  out = out.slice(0, idx) + newS + out.slice(idx + oldS.length);
  inverse.push(() => {
    if (out.slice(idx, idx + newS.length) !== newS) fail(`inverse rep ${label}: new not at recorded index`);
    out = out.slice(0, idx) + oldS + out.slice(idx + newS.length);
  });
}
function repRx(re, newS, label = '') {
  const m = out.match(re);
  if (!m) fail('repRx no match: ' + label);
  const oldS = m[0];
  const idx = m.index;
  out = out.slice(0, idx) + newS + out.slice(idx + oldS.length);
  inverse.push(() => {
    const j = out.indexOf(newS);
    if (j < 0) fail('inverse repRx missing new: ' + label);
    out = out.slice(0, j) + oldS + out.slice(j + newS.length);
  });
  return oldS;
}
function del(oldS, label = '') { rep(oldS, '', 1, label); }
function delRx(re, label = '') {
  const m = out.match(re);
  if (!m) fail('delRx no match: ' + label);
  const oldS = m[0];
  const idx = m.index;
  out = out.slice(0, idx) + out.slice(idx + oldS.length);
  inverse.push(() => { out = out.slice(0, idx) + oldS + out.slice(idx); });
  return oldS;
}
function insAfter(anchor, text, label = '') {
  const c = countIn(out, anchor);
  if (c !== 1) fail(`insAfter ${label}: anchor count ${c}`);
  const idx = out.indexOf(anchor) + anchor.length;
  out = out.slice(0, idx) + text + out.slice(idx);
  inverse.push(() => {
    const j = out.indexOf(text);
    if (j < 0) fail('inverse insAfter missing: ' + label);
    out = out.slice(0, j) + out.slice(j + text.length);
  });
}
function insBefore(anchor, text, label = '') {
  const c = countIn(out, anchor);
  if (c !== 1) fail(`insBefore ${label}: anchor count ${c}`);
  const idx = out.indexOf(anchor);
  out = out.slice(0, idx) + text + out.slice(idx);
  inverse.push(() => {
    const j = out.indexOf(text);
    if (j < 0) fail('inverse insBefore missing: ' + label);
    out = out.slice(0, j) + out.slice(j + text.length);
  });
}

// 1. Marcellus for the official N's face (live loads no webfonts at all).
insAfter('<link rel="apple-touch-icon" href="icons/apple-touch-icon.png" />',
  '\n    <link href="https://fonts.googleapis.com/css2?family=Marcellus&display=swap" rel="stylesheet" />', 'font-link');
// 2. The fix9 style block, last in <head> (after the taken-green seam).
insBefore('</head>', FIX9_STYLE + '\n', 'fix9-style');
// 3. Header rename.
rep('<div class="cert-title">Certificate of Smart Identity</div>',
  '<div class="cert-title">CERTIFICATE OF THE COLLECTIVE AGREEMENT</div>', 1, 'title');
// 4. Seal: crystal-N JPEG + seal-star OUT; static D5 N orb IN (no --s inline: CSS mirrors it).
const SEAL_ORB = '<span class="orb nb-official" id="certSealOrb" style="--accent:#a06bff; --glow:rgba(160,107,255,.55); --glyph-ink:#ffffff;">' + sealOrbInner + '</span>';
repRx(/<div class="cert-seal" id="certSeal">[\s\S]*?<\/div>/, '<div class="cert-seal" id="certSeal">' + SEAL_ORB + '</div>', 'seal');
// 5. Regalia: Nº stays; dot + date span OUT.
del('          <span class="regalia-dot" aria-hidden="true">·</span>\n', 'regalia-dot');
del('          <span class="cert-date" id="certDate"></span>\n', 'cert-date-span');
// 6. ENTER: live obsidian door OUT; set pill + enter-glyph orb + foot-row I IN.
const ENTER_BTN = '<button type="button" class="activate-btn enter-btn fs-push" id="enterBtn" onclick="activateAndRedirect()" style="--accent:#2fe89e; --glow:rgba(47,232,158,.55);"><span class="orb">' + enterOrbInner + '</span><span class="ab-title">Enter NayaNET</span></button>';
const FOOT_ROW = '\n        <div class="cert-foot-row">\n          <button type="button" class="cert-info-btn orb-btn fs-push" id="certInfoBtn" aria-label="About your privacy" aria-controls="certPrivacyView" style="--accent:#f2f2f6; --glow:rgba(242,242,246,.55); --glyph-ink:#ffffff;"><span class="orb">' + infoOrbInner + '</span></button>\n        </div>';
repRx(/<button type="button" class="activate-btn" id="enterBtn" onclick="activateAndRedirect\(\)">[\s\S]*?<\/button>/, ENTER_BTN + FOOT_ROW, 'enter');
// 7. Foot: "Already have a Smart Name?" + Jump back in + claim/benefit/privacy lines OUT (words move into the I panel).
del('        <p class="hub-note">Already have a Smart Name?</p>\n', 'hub-note-already');
del('        <button class="enter" type="button" id="returnJump">Jump back in →</button>\n', 'returnJump-btn');
del('        <p class="cert-claim">Claim your Smart Name — yours alone: one person, one route, forever.</p>\n', 'claim-line');
del('        <p class="cert-benefit">Your alias is your Smart Link route — alias.nayanet.app — your Smart Mail, and your identity in NayaNET.</p>\n', 'benefit-line');
del('        <p class="cert-privacy">Your name is never shared. Your alias is your identity in NayaNET — private by default.</p>\n', 'privacy-line');
// 8. Privacy section (ported, words updated) before the script.
insBefore('  <script>', '  ' + PRIVACY_SECTION + '\n', 'privacy-section');
// 9. Privacy JS (ported verbatim) at the end of the script.
insBefore('</script>', '    ' + PRIVACY_JS + '\n', 'privacy-js');
// 10. Date/time OUT of the middle: formatCertStamp def + all three paint sites + dot logic.
{
  const defStart = out.indexOf('/* The official stamp line:');
  if (defStart < 0) fail('stamp comment missing');
  const fnStart = out.indexOf('function formatCertStamp(iso)', defStart);
  const brace = out.indexOf('{', fnStart);
  const fnEnd = balanced(out, brace);
  // include the trailing newline after the function's closing brace
  const end = out[fnEnd] === '\n' ? fnEnd + 1 : fnEnd;
  const oldBlock = out.slice(defStart, end);
  if (!oldBlock.includes('October 20, 2026')) fail('stamp def block wrong');
  out = out.slice(0, defStart) + out.slice(end);
  inverse.push(() => { out = out.slice(0, defStart) + oldBlock + out.slice(defStart); });
}
rep('        var cd = document.getElementById(\'certDate\');\n', '', 1, 'cd-var-render');
rep(`          var noWrap = noEl ? noEl.parentNode : null;
          var dot = wrap ? wrap.querySelector('.regalia-dot') : null;
          var hasNo = certRegalia.certNo != null;
          if (noWrap) noWrap.style.display = hasNo ? '' : 'none';
          if (dot) dot.style.display = hasNo ? '' : 'none';
          if (cd) cd.textContent = 'Certified · ' + formatCertStamp(certRegalia.createdAt);
`, `          var noWrap = noEl ? noEl.parentNode : null;
          var hasNo = certRegalia.certNo != null;
          if (noWrap) noWrap.style.display = hasNo ? '' : 'none';
`, 1, 'render-regalia');
rep(`        var cd = document.getElementById('certDate'); if (cd) cd.textContent = 'Certified · ' + formatCertStamp(createdAt);
`, '', 1, 'cd-stamp');
rep(`          var dot = wrap ? wrap.querySelector('.regalia-dot') : null;
          if (n != null) { if (noEl) noEl.textContent = formatCertNo(n); if (noWrap) noWrap.style.display = ''; if (dot) dot.style.display = ''; }
          else { if (noWrap) noWrap.style.display = 'none'; if (dot) dot.style.display = 'none'; }
`, `          if (n != null) { if (noEl) noEl.textContent = formatCertNo(n); if (noWrap) noWrap.style.display = ''; }
          else { if (noWrap) noWrap.style.display = 'none'; }
`, 1, 'paintNo-dot');
rep(`if (cd && rows[0].created_at) cd.textContent = 'Certified · ' + formatCertStamp(rows[0].created_at); `, '', 1, 'registry-date');
rep('shows their real number + certification moment;', 'shows their real number;', 1, 'regalia-comment-1');
rep('the regalia line —\n       Nº + date/time stamp — exists on the face ONLY in the certified', 'the regalia line —\n       Nº only — exists on the face ONLY in the certified', 1, 'regalia-comment-2');
// 11. "This is me" OUT (mirror of fix8's 4 changes, on live): br + _tim block, comments, scroll C11.
delRx(/          note\.appendChild\(document\.createElement\('br'\)\);\n          var _tim = document\.createElement\('button'\);[\s\S]*?note\.appendChild\(_tim\);\n/, 'tim-block');
rep(`             and This-is-me sets the device-local walk identity and
             opens the portal walk.`, `             CERT-FIX9 (Shawn 2026-11-29): This-is-me is OUT altogether —
             the message alone is the way back; pick a different alias.`, 1, 'tim-comment');
rep(`             note + "This is me" sat below the fold (y950 on a 900 viewport).
             Bring them into view the moment they appear.`, `             note sat below the fold (y950 on a 900 viewport).
             Bring it into view the moment it appears.`, 1, 'scroll-comment');
rep(`try { note.scrollIntoView({block:'center'}); } catch(e){}`, `try { note.scrollIntoView({block:'nearest'}); } catch(e){}`, 1, 'scroll-nearest-C11');
rep('This-is-me is the way back in — never a dead end.', 'CERT-FIX9: This-is-me is OUT — the green note alone is the way back; never a dead end.', 1, 'tim-css-comment');
// 12. "Jump back in" OUT: IIFE + deep-link prose mention.
delRx(/    \/\* Returning owner — Jump back in[\s\S]*?    \}\)\(\);\n/, 'jump-iife');
rep('every exit — Jump back in, AUTO-LOGIN, and the claim flow —', 'every exit — AUTO-LOGIN and the claim flow —', 1, 'deeplink-prose');
// 13. The .fp-this-is-me CSS is dead now (live has no Try again sharing the class) — remove both rules.
delRx(/\.fp-this-is-me\{[^}]*\}\n/, 'tim-css-1');
delRx(/\.fp-this-is-me:active\{[^}]*\}\n/, 'tim-css-2');
// 14. Old seal's dead CSS + star (element is gone) OUT; install modal re-points at the
// header brand-mark (same crystal-N art) — it used to copy the seal img's src.
function delRule(marker, label) {
  const i = out.indexOf(marker);
  if (i < 0) fail('delRule missing: ' + label);
  const brace = out.indexOf('{', i);
  const end = balanced(out, brace);
  const oldS = out.slice(i, end);
  out = out.slice(0, i) + out.slice(end);
  inverse.push(() => { out = out.slice(0, i) + oldS + out.slice(i); });
}
delRule('    .cert-seal .logo-hero {', 'seal-logo-css');
delRule('    .logo-hero {', 'logo-css');
delRule('    .cert-seal.stamped .logo-hero {', 'stamped-logo-css');
{
  const cStart = out.indexOf("/* The star at the N's heart");
  if (cStart < 0) fail('star comment missing');
  const kStart = out.indexOf('@keyframes star-breathe', cStart);
  const kEnd = balanced(out, out.indexOf('{', kStart));
  const oldS = out.slice(cStart, kEnd);
  // swallow one trailing newline if present
  const end = out[kEnd] === '\n' ? kEnd + 1 : kEnd;
  const oldFull = out.slice(cStart, end);
  out = out.slice(0, cStart) + out.slice(end);
  inverse.push(() => { out = out.slice(0, cStart) + oldFull + out.slice(cStart); });
}
delRule('      .seal-star { animation: none; opacity: 0.35; }', 'seal-star-reduced-motion');
rep(`var hero = document.querySelector('.logo-hero');`, `var hero = document.querySelector('.brand-mark'); /* CERT-FIX9: seal is the D5 orb now (no img); install logo takes the header brand-mark, the same crystal-N art. */`, 1, 'install-logo-src');

// ---- Final asserts (zero-tolerance markers) ----
const zero = [
  ['Jump back in', 'Jump back in'],
  ['This is me', 'This is me'],
  ['fpThisIsMe', 'fpThisIsMe'],
  ['formatCertStamp', 'formatCertStamp'],
  ['certDate', "getElementById('certDate')"],
  ['_tim', '_tim'],
  ['Certificate of Smart Identity', 'Certificate of Smart Identity'],
  ['logo-hero', 'logo-hero'],
  ['seal-star', 'seal-star'],
  ['star-breathe', 'star-breathe'],
  ['returnJump', 'returnJump'],
];
for (const [label, s] of zero) {
  const c = countIn(out, s);
  console.log(`zero ${label}: ${c}`);
  if (c !== 0) fail('marker not zero: ' + label + ' = ' + c);
}
const one = [
  ['CERTIFICATE OF THE COLLECTIVE AGREEMENT', 'CERTIFICATE OF THE COLLECTIVE AGREEMENT'],
  ['certSealOrb', 'certSealOrb'],
  ['certInfoBtn', 'certInfoBtn'],
  ['certPrivacyView', 'certPrivacyView'],
  ['Enter NayaNET', 'Enter NayaNET'],
  ['public by choice', 'public by choice'],
  ['Marcellus&display=swap', 'Marcellus&display=swap'],
];
for (const [label, s] of one) {
  const c = countIn(out, s);
  console.log(`expect>=1 ${label}: ${c}`);
  if (c < 1) fail('marker missing: ' + label);
}
// The old seal's data-URI JPEG must be gone with it; the orb marble webp must be present once.
if (countIn(out, 'NayaNET identity crystal') !== 0) fail('old seal alt text survives');
if (countIn(out, 'data:image/webp;base64,UklGRriZAABXRUJQVlA4IKyZAABwCQKdASoAAgACPj0ci0QiIaET+l1QIAPEtLd3Q3pf8CvAP0A/gGpjdw3nvvTi6/OkXjNdd5s9lb1Cf2TeU') < 1) fail('orb marble webp missing');
// No pink-9 recolour: the set's #ff1493 occurrences are NOT in this file (cert has no digit tiles);
// assert we introduced no #ff1493 and no new 'pink' string beyond live's own.
if (out.includes('#ff1493')) fail('pink-9 introduced');
// Node --check every inline <script> (U12).
{
  const scripts = [...out.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((m) => m[1]);
  console.log('inline scripts: ' + scripts.length);
  if (scripts.length !== 1) fail('expected exactly 1 inline script, got ' + scripts.length);
  const check = new vm.Script(scripts[0], { filename: 'identity-inline.js' });
  console.log('node vm.Script compile: OK');
}

// ---- Write + inverse reconstruction ----
fs.writeFileSync(OUT, out);
console.log(`wrote ${OUT}: ${Buffer.byteLength(out)} B sha ${sha(out).slice(0, 16)}… (live was ${Buffer.byteLength(live)} B, delta ${Buffer.byteLength(out) - Buffer.byteLength(live)})`);
// Reconstruct: apply inverse ops in reverse on the in-memory output.
for (let i = inverse.length - 1; i >= 0; i--) inverse[i]();
if (out !== live) {
  fail(`reconstruction MISMATCH: got ${out.length} B sha ${sha(out).slice(0, 16)}… want live ${live.length} B sha ${sha(live).slice(0, 16)}…`);
}
console.log(`RECONSTRUCTION OK: inverse ops reproduce live bytes exactly (${live.length} B sha ${sha(live).slice(0, 12)}…)`);
console.log('BUILD PASS');
