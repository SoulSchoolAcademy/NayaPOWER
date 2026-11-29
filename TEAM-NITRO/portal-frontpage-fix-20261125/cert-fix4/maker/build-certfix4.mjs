// CERT-FIX4 maker build — Certificate fix round on the FIX3 build.
// Base: FIX3 staged bytes (branch portal-frontpage-fix-20261125-r6,
// HEAD c8099083): identity 403,325 B 1b0d84e2..., portal 13,978,933 B
// 6284d8ba..., agreement (KV) 22,941,242 B 1e154f5a.... The brief's
// cert-fix1 base (305,033 B) is TWO rounds stale (fix2 ae367648, fix3
// c8099083) — working from the CURRENT staged bytes, not rebuilding.
// Staged only, nothing live. Portal + agreement UNTOUCHED (re-embedded
// byte-identical in the worker; KV agreement not re-PUT).
//
// Shawn's eye, items 1-8 (change ONLY these):
// 1 Date/time body box GONE: #certLiveDate HTML + its CSS + paintLiveDate
//   JS + tick. The top-right chrome clock (sysClock) stays — it is chrome,
//   not the body box. The certified regalia (Certificate Nº + Certified
//   date, hidden until certified) stays — it is the certificate standard,
//   not the live body box; named in the report.
// 2 Heading white + bigger: .cert-title Marcellus 25px white layered.
// 3 Seal becomes the REAL family N: the flat crystal jpeg goes; the seal
//   is now <span class="orb" data-orb="n"> filled by this file's own
//   fillOrb/orbHTML — the family orb CSS+JS already harvested in this
//   file, declaration-identical to the vault for the locked aluminium
//   set (proven by diff in the build log). Twin comets, checkered ring
//   CCW 120s, marble CW 110s, inner current CW. Brief-directed deltas,
//   named: flow recolored white -> royal purple #8e24aa and slowed
//   18s -> 60s; inner current 58s -> 60s; underglow purple.
// 4 One input style: alias input / Smart Link / Secure Smart Mail ID /
//   ENTER share width 460px, radius 12px, rhythm; ENTER is an obsidian
//   pill with a GREEN edge (#07925f), icon left, white ENTER text.
// 5 Bottom text is JUST an "I": claim/benefit/privacy paragraphs removed;
//   a family pearl "i" button + one family orb sit centred at the bottom.
//   Tapping I opens the privacy text IN FRAME (fixed in-page view, no
//   pop-up, no new page) with a centred family X that returns.
// 6 Bottom family icon: a 48px family orb beside the I, same row.
// 7 Name "Shawn" keeps full room (date removal frees the head band);
//   "already claimed" green is registry-driven (Supabase lookup) —
//   verified in bytes, untouched, never faked.
// 8 Nothing else touched. No Portal, no Walkthrough, no Hub, no frame,
//   no corner jewels, no footer redesign.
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

// ================= IDENTITY =================
let id = readFileSync(LANE + 'identity-base.html', 'utf8');
if (sha(Buffer.from(id)) !== '1b0d84e25456e73a6c4de48447a074d6202c38966303f3ee9e791a1e85b2c3d0')
  throw new Error('identity base sha mismatch (expected FIX3 staged 1b0d84e2...)');

// --- 1: remove the body date/time block (HTML). ---
id = rep(id, `        <div class="cert-live-date" id="certLiveDate" aria-label="Today's date and time">\n          <div class="live-line"><span class="live-day" id="liveDay">SATURDAY</span><span class="live-date" id="liveDate">NOVEMBER 28, 2026</span></div>\n          <div class="live-time" id="liveTime" aria-hidden="true"></div>\n        </div>\n`, ``, 1, 'E1-date-html');

// --- 1: remove the date CSS: the CERT-FIX1 comment block + the 7 rules,
//     then every panels-state tighten line that names .cert-live-date. ---
{
  const lines = id.split('\n');
  const cStart = lines.findIndex(l => l.includes('/* CERT-FIX1 (D3) — live date/time, CENTRED'));
  const dcolon = lines.findIndex(l => l.trim().startsWith('.cert-live-date .dcolon'));
  if (cStart < 0 || dcolon < 0 || dcolon < cStart) throw new Error('E2-date-css: anchors not found');
  const droppedBlock = dcolon - cStart + 1;
  lines.splice(cStart, droppedBlock);
  let tight = 0;
  for (let i = lines.length - 1; i >= 0; i--) {
    if (lines[i].trim().startsWith('.cert-plaque:has(.cert-lines:not([hidden])) .cert-live-date')) { lines.splice(i, 1); tight++; }
  }
  console.log('E2: dropped date CSS block lines:', droppedBlock, '+ tighten lines:', tight);
  if (tight !== 5) throw new Error('E2-date-css: expected 5 tighten lines, found ' + tight);
  id = lines.join('\n');
}
// (live-date trace assert runs after the JS removal below, not here.)

// --- 1: remove the date JS: DAY_COLORS + DIGIT_COLORS + paintLiveDate,
//     and the paintLiveDate() call inside tickClock. tickClock itself
//     (the chrome sysClock) stays. ---
{
  const a = id.indexOf('    /* CERT-FIX1 (D3) — the centred live date/time:');
  const b = id.indexOf('    function tickClock() {', a);
  if (a < 0 || b < 0) throw new Error('E4-date-js: anchors not found');
  id = id.slice(0, a) + id.slice(b);
}
id = rep(id, `      paintLiveDate();\n`, ``, 1, 'E4-date-js-call');
assert('E1: no paintLiveDate / DAY_COLORS / DIGIT_COLORS left', count(id, 'paintLiveDate') === 0 && count(id, 'DAY_COLORS') === 0 && count(id, 'DIGIT_COLORS') === 0);
assert('E1: chrome clock kept', id.includes("getElementById('sysClock')") && id.includes('function tickClock()'));

// --- 3: the seal becomes the real family N. The flat crystal jpeg
//     (50KB base64) + seal-star go; the seal is the harvested orb,
//     filled by this file's own [data-orb] filler with the N glyph.
//     Vars are the vault's locked aluminium set (THE SET). ---
{
  const a = id.indexOf('<div class="cert-seal" id="certSeal">');
  if (a < 0) throw new Error('E5-seal: start anchor not found');
  const b = id.indexOf('</div>', a);
  if (b < 0) throw new Error('E5-seal: end anchor not found');
  const seal = `<div class="cert-seal" id="certSeal"><span class="orb" data-orb="n" id="certOrb" style="--core-hi:#3d3a4a; --core-mid:#100e16; --core-lo:#030304; --glow:rgba(167,139,250,.55); --glyph-ink:#ffffff; --under:rgba(147,51,234,.6); --accent:#ddd9ec; --accent-deep:#57536e;" aria-label="NayaNET N"></span></div>`;
  id = id.slice(0, a) + seal + id.slice(b + '</div>'.length);
}
assert('E5: seal is the family orb (data-orb=n)', id.includes('id="certOrb"') && id.includes('data-orb="n"'));
assert('E5: flat crystal seal jpeg gone (logo-hero img)', !id.includes('alt="NayaNET identity crystal — the crystal N"'));
assert('E5: chrome brand-mark kept (header logo untouched)', id.includes('alt="NayaNET crystal N mark"') || id.includes('brand-mark'));
// --- 3: the dead seal CSS goes with the jpeg (star + logo-hero rules). ---
{
  const lines = id.split('\n');
  const sStart = lines.findIndex(l => l.includes("/* The star at the N's heart"));
  const sEnd = lines.findIndex(l => l.includes('@keyframes star-breathe'));
  if (sStart < 0 || sEnd < 0 || sEnd < sStart) throw new Error('E5-dead-css: star anchors not found');
  lines.splice(sStart, sEnd - sStart + 1);
  id = lines.join('\n');
}
id = rep(id, `    .cert-seal .logo-hero { position: relative; z-index: 1; width: 100%; height: 100%;\n      display: block; border-radius: 50%; object-fit: cover;\n      box-shadow: 0 24px 48px rgba(0,0,0,0.72), 0 8px 20px rgba(0,0,0,0.6),\n        0 0 30px rgba(160,107,255,0.28); }\n`, ``, 1, 'E5-dead-logo-hero');
id = rep(id, `    .logo-hero { border-radius: 50%; }\n`, ``, 1, 'E5-dead-logo-hero-rule');
id = rep(id, `    .cert-seal.stamped .logo-hero {\n      box-shadow: 0 24px 48px rgba(0,0,0,0.72), 0 8px 20px rgba(0,0,0,0.6),\n        0 0 88px rgba(160,107,255,0.32); }\n`, ``, 1, 'E5-dead-stamped-logo');
id = rep(id, `      .seal-star { animation: none; opacity: 0.35; }\n`, ``, 1, 'E5-dead-seal-star-media');
assert('E5: no seal-star / logo-hero rules left', count(id, 'seal-star') === 0 && count(id, 'logo-hero') === 0);

// --- 5: the three bottom paragraphs go (claim + benefit + privacy). ---
id = rep(id, `        <p class="cert-claim">Claim your Smart Name — yours alone: one person, one route, forever.</p>\n`, ``, 1, 'E8-claim');
id = rep(id, `        <p class="cert-benefit">Your alias is your Smart Link route — alias.nayanet.app — your Smart Mail, and your identity in NayaNET.</p>\n`, ``, 1, 'E8-benefit');
id = rep(id, `        <p class="cert-privacy">Your name is never shared. Your alias is your identity in NayaNET — private by default.</p>\n`, ``, 1, 'E8-privacy');
assert('E8: bottom paragraphs gone from the body', !id.includes('cert-claim">Claim your Smart Name') && !id.includes('cert-benefit">Your alias is your Smart Link route') && !id.includes('cert-privacy">Your name is never shared'));

// --- 5+6: the bottom row — one family orb + the pearl "I" — after ENTER. ---
id = rep(id, `          </span>\n        </button>\n`,
  `          </span>\n        </button>\n        <div class="cert-foot-row">\n          <span class="orb" data-orb="n" style="--s:48px; --core-hi:#3d3a4a; --core-mid:#100e16; --core-lo:#030304; --glow:rgba(167,139,250,.55); --glyph-ink:#ffffff; --under:rgba(147,51,234,.6); --accent:#ddd9ec; --accent-deep:#57536e;" aria-hidden="true"></span>\n          <button type="button" class="cert-info-btn" id="certInfoBtn" aria-label="About your privacy" aria-controls="certPrivacyView">i</button>\n        </div>\n`, 1, 'E8-foot-row');

// --- 5: the privacy view IN FRAME (after </main>, before the footer). ---
id = rep(id, `  </main>\n`,
  `  </main>\n\n  <section class="cert-privacy-view" id="certPrivacyView" hidden aria-label="Your privacy in NayaNET">\n    <div class="cert-privacy-card">\n      <p class="cert-privacy-text">Your alias is your Smart Link, your Smart Mail, and your identity in NayaNET. It&rsquo;s private by default, shared only by your consent. We don&rsquo;t sell your data, we don&rsquo;t read your messages, we don&rsquo;t listen to your calls, and we don&rsquo;t keep your data. This is a truly private, secure collective intelligence network.</p>\n      <button type="button" class="cert-privacy-close" id="certPrivacyClose" aria-label="Close">&times;</button>\n    </div>\n  </section>\n`, 1, 'E8-privacy-view');
assert('E8: privacy view carries the exact text (no "never share your name")', id.includes('shared only by your consent') && id.includes('We don&rsquo;t sell your data') && !id.includes('Your name is never shared'));

// --- 5: the I open / X close wiring (appended to the main script). ---
{
  const js = `    /* CERT-FIX4 (5) — the privacy "I": opens the privacy text IN FRAME
       (a view inside this page — no pop-up, no new page, no navigation
       away); the centred X returns to the certificate. */
    (function(){
      var view = document.getElementById('certPrivacyView');
      var openBtn = document.getElementById('certInfoBtn');
      var closeBtn = document.getElementById('certPrivacyClose');
      if (!view || !openBtn || !closeBtn) return;
      openBtn.addEventListener('click', function(){ view.hidden = false; closeBtn.focus(); });
      closeBtn.addEventListener('click', function(){ view.hidden = true; openBtn.focus(); });
    })();
`;
  const close = id.lastIndexOf('</script>');
  if (close < 0) throw new Error('E8-js: no </script> found');
  id = id.slice(0, close) + js + id.slice(close);
}
assert('E8: I-button wiring present', id.includes("getElementById('certPrivacyView')") && id.includes("getElementById('certInfoBtn')"));

// --- 2/3/4/5/6: the FIX4 CSS block (appended last, so it wins). ---
const FIX4_CSS = `
    /* ================= CERT-FIX4 (2026-11-29) — Shawn's eye, certificate only.
       1 Date/time body box GONE (HTML+CSS+JS removed above; this block only
         restyles what remains). 2 Heading white + bigger. 3 Family orb N.
       4 One input style, ENTER green. 5 Bottom = I button + family icon;
         privacy lives in-frame behind the I. Nothing else touched. */
    /* 2 — HEADING: white, bigger, elegant, centred. Marcellus, layered. */
    .cert-title { font-family: 'Marcellus', Georgia, serif; font-size: 25px; font-weight: 400; letter-spacing: 0.10em; text-indent: 0.10em; line-height: 1.35; color: #ffffff; text-align: center; text-shadow: 0 1px 0 rgba(0,0,0,.85), 0 0 18px rgba(255,255,255,.28), 0 4px 18px rgba(0,0,0,.6); }
    /* 3 — SEAL SIZES mirror the seal's own rules, rule for rule, in the
       same order (container sizes: 116 base; 102 at max-height 820;
       72 at max-width 640 — the FIX1 94->72 step; 72 panels; 88 taken;
       102 at min-width 641 + max-height 900; 64 panels at max-width 640;
       56 panels at max-height 800). --s lives ONLY here, never inline:
       an inline --s would beat these media/state rules and the orb
       would overflow its seal. Identical selectors in the same order
       as the container rules, so --s always equals the container. */
    .cert-seal .orb { --s: 116px; }
    @media (max-height: 820px) { .cert-seal .orb { --s: 102px; } }
    @media (max-width: 640px) { .cert-seal .orb { --s: 72px; } }
    .cert-plaque:has(.cert-lines:not([hidden])) .cert-seal .orb { --s: 72px; }
    .cert-plaque:has(.alias-status[data-state="taken"]) .cert-seal .orb { --s: 88px; }
    @media (min-width: 641px) and (max-height: 900px) { .cert-seal .orb { --s: 102px; } }
    @media (max-width: 640px) { .cert-plaque:has(.cert-lines:not([hidden])) .cert-seal .orb { --s: 64px; } }
    @media (max-height: 800px) { .cert-plaque:has(.cert-lines:not([hidden])) .cert-seal .orb { --s: 56px; } }
    /* 3 — Shawn's newer word (2026-11-29): PURPLE flow, SLOW (60s+ ambient).
       The vault's twin-comet structure is untouched; only the flow's colour
       (white -> royal purple #8e24aa, brightening to lavender into the white
       light heads) and pace (18s -> 60s) change, the inner current steps
       58s -> 60s, and the underglow is purple. */
    .cert-seal .orb .ring-outer, .cert-foot-row .orb .ring-outer { animation-duration: 60s; }
    .cert-seal .orb .ring-inner, .cert-foot-row .orb .ring-inner { animation-duration: 60s; }
    .cert-seal .orb .ring-outer .comet-spill, .cert-foot-row .orb .ring-outer .comet-spill { background: conic-gradient(from 0deg, transparent 0deg, transparent 100deg, rgba(142,36,170,.015) 108deg, rgba(158,60,190,.04) 122deg, rgba(177,140,255,.08) 138deg, rgba(192,132,252,.14) 154deg, rgba(216,180,254,.22) 168deg, rgba(216,180,254,.30) 179deg, rgba(216,180,254,.30) 180deg, transparent 182deg, transparent 280deg, rgba(142,36,170,.015) 288deg, rgba(158,60,190,.04) 302deg, rgba(177,140,255,.08) 318deg, rgba(192,132,252,.14) 334deg, rgba(216,180,254,.22) 348deg, rgba(216,180,254,.30) 359deg, rgba(216,180,254,.30) 360deg); }
    .cert-seal .orb .ring-outer .comet-tail, .cert-foot-row .orb .ring-outer .comet-tail { background: conic-gradient(from 0deg, transparent 0deg, transparent 108deg, rgba(142,36,170,.03) 118deg, rgba(158,60,190,.09) 132deg, rgba(177,140,255,.20) 146deg, rgba(192,132,252,.36) 160deg, rgba(216,180,254,.58) 172deg, rgba(233,213,255,.78) 180deg, transparent 182deg, transparent 288deg, rgba(142,36,170,.03) 298deg, rgba(158,60,190,.09) 312deg, rgba(177,140,255,.20) 326deg, rgba(192,132,252,.36) 340deg, rgba(216,180,254,.58) 352deg, rgba(233,213,255,.78) 360deg); }
    .cert-seal .orb .ring-outer .comet-filament, .cert-foot-row .orb .ring-outer .comet-filament { background: conic-gradient(from 0deg, transparent 0deg, transparent 142deg, rgba(142,36,170,0) 146deg, rgba(192,132,252,.28) 158deg, rgba(233,213,255,.62) 170deg, rgba(255,255,255,.95) 180deg, transparent 182deg, transparent 322deg, rgba(142,36,170,0) 326deg, rgba(192,132,252,.28) 338deg, rgba(233,213,255,.62) 350deg, rgba(255,255,255,.95) 360deg); }
    .cert-seal .orb .under, .cert-foot-row .orb .under { background: radial-gradient(ellipse, rgba(142,36,170,.45) 0%, rgba(142,36,170,.18) 46%, transparent 68%); }
    /* 4 — ONE INPUT STYLE: same width, same radius, same rhythm. */
    .alias-field-wrapper, .cert-line, .activate-btn { width: 100%; max-width: 460px; margin-left: auto; margin-right: auto; border-radius: 12px; }
    .cert-line { padding: 15px 18px; }
    .activate-btn { display: flex; align-items: center; justify-content: center; gap: 12px; }
    .activate-btn .orb { flex: 0 0 auto; }
    .activate-btn .ab-content { flex: 0 0 auto; padding: 14px 0; }
    /* 4 — ENTER goes GREEN (deep emerald #07925f — green means enter). */
    .activate-btn { border-color: #07925f; box-shadow: inset 0 1px 0 rgba(255,255,255,0.48), inset 0 2px 6px rgba(255,255,255,0.22), inset 0 -8px 18px rgba(0,0,0,0.75), 0 4px 14px rgba(0,0,0,0.50), 0 14px 40px rgba(0,0,0,0.60), 0 0 30px -8px rgba(7,146,95,0.55); }
    .activate-btn .ab-title { text-shadow: 0 0 24px rgba(7,146,95,0.45); }
    @media (hover: hover) and (pointer: fine) {
      .activate-btn:hover, .activate-btn.dim:hover, .activate-btn.armed:hover { border-color: #07925f; box-shadow: inset 0 1px 0 rgba(255,255,255,0.55), inset 0 2px 6px rgba(255,255,255,0.26), inset 0 -8px 18px rgba(0,0,0,0.75), 0 5px 14px rgba(0,0,0,0.52), 0 16px 40px rgba(0,0,0,0.62), 0 0 30px -6px rgba(7,146,95,0.62); }
    }
    .activate-btn:active, .activate-btn.dim:active, .activate-btn.armed:active { box-shadow: inset 0 1px 0 rgba(255,255,255,0.18), inset 0 2px 3px rgba(255,255,255,0.04), inset 0 -6px 12px rgba(0,0,0,0.62), inset 0 6px 12px rgba(0,0,0,0.42), 0 1px 3px rgba(0,0,0,0.60), 0 0 24px rgba(7,146,95,0.45); }
    .activate-btn.dim { border-color: #07925f; box-shadow: inset 0 1px 0 rgba(255,255,255,0.30), inset 0 2px 5px rgba(255,255,255,0.14), inset 0 -7px 14px rgba(0,0,0,0.68), 0 3px 10px rgba(0,0,0,0.55), 0 10px 28px rgba(0,0,0,0.55), 0 0 26px -8px rgba(7,146,95,0.38); }
    .activate-btn.armed { border-color: #07925f; box-shadow: inset 0 1px 0 rgba(255,255,255,0.42), inset 0 2px 6px rgba(255,255,255,0.20), inset 0 -8px 18px rgba(0,0,0,0.75), 0 0 0 1px rgba(7,146,95,0.38), 0 4px 14px rgba(0,0,0,0.50), 0 14px 40px rgba(0,0,0,0.60), 0 0 30px -8px rgba(7,146,95,0.55); animation: breathe-green 5.6s ease-in-out infinite alternate; }
    @keyframes breathe-green {
      from { box-shadow: inset 0 1px 0 rgba(255,255,255,0.42), inset 0 2px 6px rgba(255,255,255,0.20), inset 0 -8px 18px rgba(0,0,0,0.75), 0 0 0 1px rgba(7,146,95,0.38), 0 4px 14px rgba(0,0,0,0.50), 0 14px 40px rgba(0,0,0,0.60), 0 0 30px -8px rgba(7,146,95,0.45); }
      to { box-shadow: inset 0 1px 0 rgba(255,255,255,0.42), inset 0 2px 6px rgba(255,255,255,0.20), inset 0 -8px 18px rgba(0,0,0,0.75), 0 0 0 1px rgba(7,146,95,0.38), 0 4px 14px rgba(0,0,0,0.50), 0 14px 40px rgba(0,0,0,0.60), 0 0 30px -8px rgba(7,146,95,0.66); } }
    .activate-btn:focus-visible { outline: 2px solid #07925f; outline-offset: 3px; }
    /* 5+6 — BOTTOM ROW: one family orb + the pearl "I" (laws §8: pearl/diamond
       circle, little "i" inside, black in the middle, never a coloured iris,
       never too big). */
    .cert-foot-row { display: flex; align-items: center; justify-content: center; gap: 16px; margin-top: 16px; }
    .cert-foot-row .orb { --s: 48px; flex: 0 0 auto; }
    .cert-info-btn { flex: 0 0 auto; width: 44px; height: 44px; border-radius: 50%; border: 1.5px solid #ffffff; background: radial-gradient(circle at 34% 28%, #2a2438, #050607 62%); color: #ffffff; font-family: 'Marcellus', Georgia, serif; font-style: italic; font-size: 25px; line-height: 1; cursor: pointer; box-shadow: 0 4px 14px rgba(0,0,0,.6), 0 0 18px -4px rgba(255,255,255,.35); transition: transform .18s ease, box-shadow .26s ease; }
    .cert-info-btn:hover { transform: translateY(-1px); box-shadow: 0 6px 18px rgba(0,0,0,.6), 0 0 24px -2px rgba(255,255,255,.5); }
    .cert-info-btn:active { transform: translateY(2px) scale(.97); }
    /* 5 — PRIVACY IN FRAME: full screen inside the page, no pop-up, no new page. */
    .cert-privacy-view { position: fixed; inset: 0; z-index: 200; display: flex; align-items: center; justify-content: center; background: #050607; padding: 24px; }
    .cert-privacy-view[hidden] { display: none; }
    .cert-privacy-card { max-width: 560px; text-align: center; }
    .cert-privacy-text { font-family: 'Marcellus', Georgia, serif; font-size: 19px; line-height: 1.65; color: #ffffff; text-shadow: 0 1px 0 rgba(0,0,0,.85), 0 0 18px rgba(255,255,255,.18); }
    .cert-privacy-close { margin: 28px auto 0; display: flex; align-items: center; justify-content: center; width: 48px; height: 48px; border-radius: 50%; border: 1.5px solid #ffffff; background: #050607; color: #ffffff; font-size: 28px; line-height: 1; cursor: pointer; box-shadow: 0 4px 14px rgba(0,0,0,.6); transition: transform .18s ease; }
    .cert-privacy-close:hover { transform: translateY(-1px); }
    .cert-privacy-close:active { transform: translateY(2px) scale(.97); }
`;
{
  const close = id.lastIndexOf('</style>');
  if (close < 0) throw new Error('FIX4-css: no </style> found');
  id = id.slice(0, close) + FIX4_CSS + id.slice(close);
}

// --- Identity assertions. ---
assert('1: body date/time gone (0 live-date traces)', count(id, 'certLiveDate') === 0 && count(id, 'paintLiveDate') === 0 && count(id, 'liveDay') === 0 && count(id, 'cert-live-date') === 0);
assert('1: no date/time digit tiles in body', count(id, 'dtile') === 0 && count(id, 'live-time') === 0);
assert('2: heading white 25px Marcellus', id.includes(".cert-title { font-family: 'Marcellus'") && id.includes('font-size: 25px'));
assert('3: seal orb present (2 family orbs: seal + foot)', (id.match(/data-orb="n"/g) || []).length === 2);
assert('3: seal --s mirrors every container step (116/102/72/72-panels/88-taken/102-desk900/64/56)', id.includes('.cert-seal .orb { --s: 116px; }') && id.includes('@media (max-width: 640px) { .cert-seal .orb { --s: 72px; } }') && id.includes('.cert-plaque:has(.cert-lines:not([hidden])) .cert-seal .orb { --s: 72px; }') && id.includes('@media (min-width: 641px) and (max-height: 900px) { .cert-seal .orb { --s: 102px; } }') && id.includes('@media (max-width: 640px) { .cert-plaque:has(.cert-lines:not([hidden])) .cert-seal .orb { --s: 64px; } }') && id.includes('@media (max-height: 800px) { .cert-plaque:has(.cert-lines:not([hidden])) .cert-seal .orb { --s: 56px; } }'));
assert('3: purple flow + 60s slow (FIX4 overrides)', id.includes('animation-duration: 60s') && id.includes('rgba(142,36,170'));
assert('3: checkered ring CCW + marble CW kept (harvested orb intact)', id.includes('animation:spinCCW 120s') && id.includes('animation:spinCW 110s'));
assert('4: ENTER green edge #07925f', id.includes('.activate-btn { border-color: #07925f'));
assert('4: one input style (460px shared)', id.includes('.alias-field-wrapper, .cert-line, .activate-btn { width: 100%; max-width: 460px'));
assert('5: I button + in-frame privacy view present', id.includes('id="certInfoBtn"') && id.includes('id="certPrivacyView"') && id.includes('id="certPrivacyClose"'));
assert('5: privacy text exact, no "never share your name"', id.includes('shared only by your consent') && !id.includes('Your name is never shared'));
assert('7: "already claimed" stays registry-driven (taken state from lookup)', id.includes("setAliasState('taken'") && id.includes("status.textContent = 'already claimed'"));
assert('KEEP: name font untouched (Newsreader serif var intact)', id.includes("--serif: 'Newsreader'"));
assert('KEEP: certificate standard intact', id.includes('Certificate of the Collective Agreement') && id.includes('Smart Link') && id.includes('Secure Smart Mail ID') && id.includes('Certificate N\u00ba') && id.includes('>ENTER<') && id.includes('NayaNET Private Network'));
assert('KEEP: chrome clock intact', id.includes('id="sysClock"'));
assert('KEEP: walkthrough handoff intact', id.includes('walkthroughEntryUrl') && id.includes('NayaNET \u2014 Smart Identity Activation'));
assert('KEEP: manifest link kept', id.includes('manifest.webmanifest') || id.includes('rel="manifest"'));
assert('KEEP: regalia (certified Nº + date) intact — certificate standard', id.includes('Certificate N\u00ba') && id.includes('id="certDate"'));
{
  const blocks = [...id.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  let bad = [];
  blocks.forEach((code, i) => { try { new vm.Script(code); } catch (e) { bad.push(i + ': ' + e.message); } });
  assert('all ' + blocks.length + ' inline scripts compile (vm.Script)', bad.length === 0);
  if (bad.length) console.log('  COMPILE FAILURES: ' + bad.join(' | '));
}
const idOut = Buffer.from(id, 'utf8');
writeFileSync(LANE + 'identity.html', idOut);
console.log('identity.html', idOut.length, 'B sha256', sha(idOut), '(base was 403325 B)');
console.log('BUILD DONE');
