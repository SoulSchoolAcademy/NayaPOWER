// CERT-FIX8 + AGREEMENT PHONE-FRAME maker build — Shawn's voice-call order
// 2026-11-29 ~16:58 MST. Staged only. One hour max.
//
// BASES (both re-fetched + sha-verified before any change):
//   identity: staged r7 /identity.html, 613,267 B,
//     sha 630b667bbc28880322af9bc7cc8ec8e3df2dc3badeff6a6a8c472796a0f46907
//     (cert-fix7/maker/identity.html is the same file; fix8/identity-base.html
//     is the staged refetch, cmp-clean against it).
//   agreement: LIVE r9 https://nayanet.app/agreement, 23,410,606 B,
//     sha 4b42ae69fe5e895a5d932607661ce4d786e4ef490f467c48af7e1d385451b2d9.
//   portal + sw.js: copied byte-identical from cert-fix7/maker (FIX3).
//
// 1. CERTIFICATE — REMOVE the "This is me" / "it's my name" button
//    altogether. There is NO "Jump back in" and NO "This is me, my name"
//    on the certificate page at all. (Jump-back-in belongs on the login
//    page, not the certificate — portal.html is UNTOUCHED here; it still
//    carries its own "Jump back in" / "This is me" strings, as the login
//    page should.) Remove the button AND its whole flow from the
//    certificate: no dead handler, no hidden element, no text remnant.
//    What goes, exactly (taken branch of onClaimResult only):
//      - the WHOLE-SYSTEM CONNECTION comment describing This-is-me
//        (replaced by a CERT-FIX8 note recording the removal);
//      - the <br> that spaced the button + the whole _tim button
//        creation block (element, id, class, text, click handler that
//        set localStorage + routed to walkthroughEntryUrl);
//      - the "This is me" mention in the scrollIntoView comment
//        (the scroll call itself STAYS — it serves the green note);
//      - the CSS comment above #hubNote.fp-taken-green naming the
//        button as "the way back in" (the green-note rule STAYS).
//    What STAYS: the green taken message ("That alias is already
//    claimed on another device. Pick a different alias to continue."),
//    setAliasState('taken'), _unclaim(), the scrollIntoView({block:
//    'nearest'}) call, the "Try again" retry button in the unconfirmed
//    branch (same .fp-this-is-me class — the class CSS STAYS), and
//    walkthroughEntryUrl / rawName / prettyName (still used by the
//    created-alias path). NO CSS change to identity at all, so the
//    sizing behaviour is preserved byte-for-byte: full-size on
//    desktop/laptop, collapsed on mobile (order 2 — preserve, don't
//    touch).
// 2. AGREEMENT — PHONE FRAME around the edge (mobile only, <=640px).
//    The agreement is mobile-optimized, so frame it in a phone frame
//    on mobile; on desktop keep it readable, do not break the video /
//    deck flow. Construction (harvested, not invented): the phone slab
//    from the certificate page — obsidian bezel, thin chrome rim,
//    28px radius (the certificate's .identity-pro-card radius), one
//    light top-left. The frame is a fixed overlay, pointer-events:none,
//    so it can never eat a tap or break the deck flow:
//      .phone-frame — 6px board-black (#050607) bezel, 28px radius,
//        1.5px chrome inner rim + top light; ::before a 5px camera
//        lens centred in the top bezel band; ::after a 120x4px white
//        home-indicator pill centred in the bottom bezel band.
//    The royal frame must stay WHOLE inside the phone — nothing sliced,
//    nothing overlapped — so on mobile the royal frame shifts inward
//    by the bezel width (.royal-frame{inset:6px}) and the stage +
//    footer margins grow to match (22px = 6 bezel + 16 royal band):
//    .stage margin 22px, height calc with 22px; .legalbar margin 0 22px.
//    The mobile stage loses 6px height + 12px width against the ~13px
//    cover slack the r9 checker proved — the probe must re-prove the
//    fit (cover + LET'S GO + footer inside 100dvh). Desktop: the frame
//    div exists but display:none and no rule applies — desktop bytes
//    behave identically. No JS change to the agreement at all.
//
// Family source only:
// ~/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html
// (436,400 B, sha 8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971)
// Shared defect list checked before starting:
// ~/workspace/team-nitro/SHARED-DEFECT-LIST.md — Universal U1–U10 +
// Certificate C1–C7 + Agreement A1–A6 all apply.
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = new URL('./', import.meta.url).pathname;
const count = (h, sub) => h.split(sub).length - 1;
const assert = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) process.exitCode = 1; };
const noData = h => h.replace(/data:image\/[^"']+/g, 'DATAURI');
const countND = (h, sub) => noData(h).split(sub).length - 1;
const FAMILY_PATH = '/home/hatch/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html';

// --- Bases. ---
let id = readFileSync(LANE + 'identity-base.html', 'utf8');
if (sha(Buffer.from(id)) !== '630b667bbc28880322af9bc7cc8ec8e3df2dc3badeff6a6a8c472796a0f46907')
  throw new Error('identity base sha mismatch (expected staged r7 630b667b...)');
assert('base is staged r7 identity (613267 B, sha 630b667b...)', Buffer.byteLength(id, 'utf8') === 613267);
let ag = readFileSync(LANE + 'agreement-base.html', 'utf8');
if (sha(Buffer.from(ag)) !== '4b42ae69fe5e895a5d932607661ce4d786e4ef490f467c48af7e1d385451b2d9')
  throw new Error('agreement base sha mismatch (expected live r9 4b42ae69...)');
assert('base is live r9 agreement (23410606 B, sha 4b42ae69...)', Buffer.byteLength(ag, 'utf8') === 23410606);
const FAMILY = readFileSync(FAMILY_PATH, 'utf8');
if (Buffer.byteLength(FAMILY, 'utf8') !== 436400 || sha(Buffer.from(FAMILY)) !== '8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971')
  throw new Error('family file sha/size mismatch (expected 436400 B 8a25720d...)');
assert('GATE1 family fingerprint (436400 B, sha 8a25720d...)', true);
const OFFICIAL_N = readFileSync('/home/hatch/workspace/user/media_library/image/OFFICAL_N.png');
if (sha(OFFICIAL_N) !== '9da7396c8eea2fd08e5b9a4014b1ee2d9acef2b1e4d4fecde47ae3200bb8c0bd')
  throw new Error('OFFICAL_N.png sha mismatch');
assert('GATE1 OFFICIAL N sha 9da7396c... (byte-for-byte harvest)', id.includes(OFFICIAL_N.toString('base64').slice(0, 48)));

// --- Pre-change inventory (identity): what is there before the fix. ---
assert('PRE: "This-is-me" present exactly twice before the fix (CSS comment + taken-branch comment)', count(id, 'This-is-me') === 2);
assert('PRE: "This is me" present exactly twice before the fix (button text + scroll comment)', count(id, 'This is me') === 2);
assert('PRE: fpThisIsMe present exactly once before the fix', count(id, 'fpThisIsMe') === 1);
assert('PRE: _tim block present exactly once before the fix', count(id, "var _tim = document.createElement('button');") === 1);
assert('PRE: no "Jump back in" anywhere in the certificate already', count(id, 'Jump back in') === 0);
assert('PRE: retry button present (fpClaimRetry + "Try again")', count(id, 'fpClaimRetry') === 1 && count(id, 'Try again') === 1);
assert('PRE: taken green message present', count(id, 'That alias is already claimed on another device. Pick a different alias to continue.') === 1);
assert('PRE: fp-this-is-me class used 4x before the fix (2 CSS + retry + _tim)', count(id, 'fp-this-is-me') === 4);
const ID_BASE = id;

// --- 1. CERTIFICATE: remove the "This is me" button + its whole flow. ---
const OLD_CSS_COMMENT = `/* WHOLE-SYSTEM CONNECTION 2026-11-24 (item 70 + item-61 amendment): the
   already-claimed message goes GREEN, bigger, unmissable, fits whole in the
   viewport; This-is-me is the way back in — never a dead end. */`;
const NEW_CSS_COMMENT = `/* WHOLE-SYSTEM CONNECTION 2026-11-24 (item 70 + item-61 amendment): the
   already-claimed message goes GREEN, bigger, unmissable, fits whole in the
   viewport. (CERT-FIX8: the self-claim button is gone — the green note
   itself is the message now; the citizen picks a different alias.) */`;
assert('FIX8-1: CSS taken-note comment present exactly once', count(id, OLD_CSS_COMMENT) === 1);
id = id.split(OLD_CSS_COMMENT).join(NEW_CSS_COMMENT);
assert('FIX8-1: CSS taken-note comment updated exactly once', count(id, NEW_CSS_COMMENT) === 1);
assert('FIX8-1: green-note CSS rule itself untouched', id.includes('#hubNote.fp-taken-green{color:#2fe89e !important;font-size:19px !important;font-weight:800;text-align:center}'));

const OLD_COMMENT = `          /* WHOLE-SYSTEM CONNECTION 2026-11-24 (item 70 + item-61
             amendment): an existing member's own name must never
             dead-end. The message goes GREEN + bigger + unmissable,
             and This-is-me sets the device-local walk identity and
             opens the official walkthrough. */`;
const NEW_COMMENT = `          /* CERT-FIX8 (2026-11-29) — Shawn's order: NO self-claim
             button on the certificate at all, and no return-to-portal
             button here either — that belongs on the login page. The
             taken message stays GREEN + bigger + unmissable, and the
             citizen picks a different alias to continue. */`;
assert('FIX8-1: taken-branch This-is-me comment present exactly once', count(id, OLD_COMMENT) === 1);
id = id.split(OLD_COMMENT).join(NEW_COMMENT);
assert('FIX8-1: FIX8 comment present exactly once after the fix', count(id, NEW_COMMENT) === 1);

const OLD_TIM = `          note.appendChild(document.createElement('br'));
          var _tim = document.createElement('button');
          _tim.id = 'fpThisIsMe'; _tim.type = 'button';
          _tim.className = 'fp-this-is-me';
          _tim.textContent = 'This is me \\u2014 it\\u2019s my name \\u2192';
          _tim.addEventListener('click', function(){
            var _nm = rawName || prettyName(finalAlias);
            try { localStorage.setItem('nayanet_smart_name', _nm);
                 localStorage.setItem('nayanet_smart_alias', finalAlias); } catch(e){}
            /* FIX2 (defect 7a) — this built a hardcoded walkthrough URL
               that bypassed walkthroughEntryUrl, so no &cert= and no
               pending route rode with it. It routes through the helper
               now: same destination, cert + route carried. */
            window.location.href = walkthroughEntryUrl(_nm, finalAlias);
          });
          note.appendChild(_tim);
`;
assert('FIX8-1: _tim button block present exactly once (incl. its spacing <br>)', count(id, OLD_TIM) === 1);
id = id.split(OLD_TIM).join('');
assert('FIX8-1: _tim button block gone entirely', count(id, OLD_TIM) === 0);

const OLD_SCROLL = `          /* WHOLE-SYSTEM CONNECTION 2026-11-24 v2 (items 61/70): the green
             note + "This is me" sat below the fold (y950 on a 900 viewport).
             Bring them into view the moment they appear. */`;
const NEW_SCROLL = `          /* WHOLE-SYSTEM CONNECTION 2026-11-24 v2 (items 61/70): the green
             note sat below the fold (y950 on a 900 viewport). Bring it
             into view the moment it appears. (CERT-FIX8: the self-claim
             button it used to bring along is gone.) */`;
assert('FIX8-1: scroll comment present exactly once', count(id, OLD_SCROLL) === 1);
id = id.split(OLD_SCROLL).join(NEW_SCROLL);
assert('FIX8-1: scroll comment updated exactly once', count(id, NEW_SCROLL) === 1);

// --- Post-change asserts (identity). ---
assert('FIX8-1: "This is me" is GONE from the certificate (0 hits)', count(id, 'This is me') === 0);
assert('FIX8-1: "This-is-me" is GONE from the certificate (0 hits)', count(id, 'This-is-me') === 0);
assert('FIX8-1: fpThisIsMe id is GONE (0 hits)', count(id, 'fpThisIsMe') === 0);
assert('FIX8-1: _tim variable is GONE (0 hits)', count(id, '_tim') === 0);
assert('FIX8-1: no "Jump back in" anywhere in the certificate (0 hits)', count(id, 'Jump back in') === 0);
assert('FIX8-1: no "jump back" in any case (0 hits)', count(id.toLowerCase(), 'jump back') === 0);
assert('FIX8-1: no "my name" text remnant (the button text was its only occurrence)', count(id, 'my name') === 0);
assert('FIX8-1: fp-this-is-me class now used 3x only (2 CSS + the retry button)', count(id, 'fp-this-is-me') === 3);
assert('FIX8-1: retry button intact (fpClaimRetry + "Try again" + its handler)', count(id, 'fpClaimRetry') === 1 && count(id, 'Try again') === 1 && id.includes("noteU.innerHTML = _hubNoteHTML;"));
assert('FIX8-1: taken green message intact, still green', count(id, 'That alias is already claimed on another device. Pick a different alias to continue.') === 1 && id.includes("note.classList.add('fp-taken-green');"));
assert('FIX8-1: taken branch still sets state + unclaims + scrolls the note into view', id.includes("lastTakenAlias = finalAlias; setAliasState('taken', finalAlias);") && id.includes("          _unclaim();\n          /* WHOLE-SYSTEM CONNECTION 2026-11-24 v2") && count(id, "note.scrollIntoView({block:'nearest'})") === 1);
assert('FIX8-1: created-alias path still routes via walkthroughEntryUrl (rawName/prettyName kept)', count(id, 'walkthroughEntryUrl(') >= 2 && id.includes('rawName || prettyName(finalAlias)'));
assert('FIX8-1: no dead handler left — no reference to a removed id remains', !id.includes('getElementById(\'fpThisIsMe\')') && !id.includes('fpThisIsMe'));
// Exact reconstruction: undoing the 4 known changes reproduces fix7 base.
{
  const reconstructed = id.split(NEW_COMMENT).join(OLD_COMMENT).split(NEW_SCROLL).join(OLD_SCROLL).split(NEW_CSS_COMMENT).join(OLD_CSS_COMMENT);
  const rebuilt = reconstructed.slice(0, reconstructed.indexOf("          _unclaim();\n          /* WHOLE-SYSTEM CONNECTION 2026-11-24 v2")) + OLD_TIM + reconstructed.slice(reconstructed.indexOf("          _unclaim();\n          /* WHOLE-SYSTEM CONNECTION 2026-11-24 v2"));
  assert('FIX8-1: undoing the 4 known changes reproduces the FIX7 base exactly', rebuilt === ID_BASE);
  if (rebuilt !== ID_BASE) {
    for (let i = 0; i < Math.min(rebuilt.length, ID_BASE.length); i++) if (rebuilt[i] !== ID_BASE[i]) { console.log('  FIRST DIFF at char', i, JSON.stringify(rebuilt.slice(i - 60, i + 60)), 'VS', JSON.stringify(ID_BASE.slice(i - 60, i + 60))); break; }
    console.log('  lengths rebuilt/base:', rebuilt.length, ID_BASE.length);
  }
}
// --- Sizing preserved (order 2): NO CSS change to identity. ---
assert('KEEP-SIZE: FIX7 CSS block present verbatim, exactly once', count(id, 'CERT-FIX7 (2026-11-29)') === 1);
assert('KEEP-SIZE: phone frame on desk (430px slab, rounded 28px, centred stage)', id.includes('.identity-pro-card { width: min(430px, 100%); border-radius: 28px; }') && id.includes('.activation-stage { align-items: center; padding: 12px 16px 16px; }'));
assert('KEEP-SIZE: taken-state layout rules untouched (face column, Enter 69px)', count(id, 'min-height:69px; }') === 2 && id.includes('.cert-plaque:has(.alias-status[data-state="taken"]) .identity-face { display:flex; flex-direction:column; overflow-y:auto; }'));
assert('KEEP: no clock, no date, no time anywhere', countND(id, 'sysClock') === 0 && countND(id, 'tickClock') === 0 && countND(id, 'UTC') === 0 && countND(id, 'November') === 0 && countND(id, 'setInterval') === 0);
assert('KEEP: D1 closing line intact', count(id, 'Naya is a truly private, secure intelligence network') === 1);
assert('KEEP: aura span + purple glow intact (fix7 D3)', count(id, '<span class="cert-seal-aura" aria-hidden="true"></span>') === 1 && id.includes('rgba(142,36,170,.42)'));
assert('KEEP: ENTER reads "Enter NayaNET", green edge', id.includes('>Enter NayaNET<') && id.includes('.activate-btn { border-color: #07925f'));
assert('KEEP: certificate standard intact', id.includes('Certificate of the Collective Agreement') && id.includes('Certificate N\u00ba'));
{
  const blocks = [...id.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  let bad = [];
  blocks.forEach((code, i) => { try { new vm.Script(code); } catch (e) { bad.push(i + ': ' + e.message); } });
  assert('all ' + blocks.length + ' inline scripts compile (vm.Script)', bad.length === 0);
  if (bad.length) console.log('  COMPILE FAILURES: ' + bad.join(' | '));
}
const idOut = Buffer.from(id, 'utf8');
writeFileSync(LANE + 'identity.html', idOut);
console.log('identity.html', idOut.length, 'B sha256', sha(idOut), '(base was 613267 B)');

// --- Pre-change inventory (agreement). ---
assert('PRE-AG: no phone-frame anywhere in live r9 (0 hits)', count(ag, 'phone-frame') === 0);
assert('PRE-AG: royal frame present exactly once', count(ag, '<div class="royal-frame"') === 1);
assert('PRE-AG: exactly one </style> and one <body>', count(ag, '</style>') === 1 && count(ag, '<body>') === 1);
assert('PRE-AG: stage base rule + footer-reserve rule present', ag.includes('.stage{margin:var(--bw) var(--bw) 14px;height:calc(100vh - var(--bw) - 14px);height:calc(100dvh - var(--bw) - 14px);display:flex;flex-direction:column}') && ag.includes('.stage{height:calc(100dvh - var(--bw) - 14px - 49px)}'));
assert('PRE-AG: footer rule present', ag.includes('.legalbar{margin:0 var(--bw) 8px;padding:4px 10px 6px}'));
const AG_BASE = ag;

// --- 2. AGREEMENT: phone frame around the edge (mobile only). ---
const PHONE_DIV = '<div class="phone-frame" aria-hidden="true"></div>';
const BODY_ANCHOR = '<body>\n<div class="royal-frame"';
assert('FIX8-2: body anchor present exactly once', count(ag, BODY_ANCHOR) === 1);
ag = ag.split(BODY_ANCHOR).join('<body>\n' + PHONE_DIV + '\n<div class="royal-frame"');
assert('FIX8-2: phone-frame div present exactly once', count(ag, PHONE_DIV) === 1);

const FIX8_CSS = `
  /* ============ CERT-FIX8 — PHONE FRAME (2026-11-29) ============
     Shawn's order: the agreement is optimized for the mobile phone,
     so put the PHONE around the edge. Mobile only (<=640px); desktop
     is untouched — the frame div is display:none there and no rule
     below applies. Construction harvested from the certificate's
     phone slab: obsidian bezel, thin chrome rim, 28px radius (the
     certificate's .identity-pro-card radius), one light top-left.
     The frame is a fixed overlay, pointer-events:none — it can never
     eat a tap or break the video / deck flow. The royal frame stays
     WHOLE inside the phone, so on mobile it shifts inward by the
     bezel width (inset:6px) and the stage + footer margins grow to
     match (22px = 6 bezel + 16 royal band): nothing sliced, nothing
     overlapped. The mobile stage loses 6px height + 12px width
     against the ~13px cover slack r9 proved — the probe re-proves
     the fit (cover + LET'S GO + footer inside 100dvh). The camera
     lens sits in the top bezel band (clear of the winged N, which
     now starts below the bezel); the home pill sits in the bottom
     bezel band (clear of the footer, which ends 8px above the edge).
     No JS change anywhere in this file. */
  .phone-frame{position:fixed;inset:0;z-index:46;pointer-events:none;display:none;border:6px solid #050607;border-radius:28px;box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.45),inset 0 2px 5px rgba(255,255,255,.20)}
  .phone-frame::before{content:"";position:absolute;top:-5px;left:50%;transform:translateX(-50%);width:5px;height:5px;border-radius:50%;background:#000;box-shadow:0 0 0 1px rgba(255,255,255,.35),inset 0 0 1px rgba(140,190,255,.9)}
  .phone-frame::after{content:"";position:absolute;bottom:-5px;left:50%;transform:translateX(-50%);width:120px;height:4px;border-radius:999px;background:rgba(255,255,255,.85)}
  @media(max-width:640px){
    .phone-frame{display:block}
    .royal-frame{inset:6px}
    .stage{margin:22px 22px 14px;height:calc(100dvh - 22px - 14px - 49px)}
    .legalbar{margin:0 22px 8px}
  }
`;
{
  const close = ag.lastIndexOf('</style>');
  if (close < 0) throw new Error('FIX8-agreement-css: no </style> found');
  ag = ag.slice(0, close) + FIX8_CSS + ag.slice(close);
}
assert('FIX8-2: FIX8 CSS block present exactly once', count(ag, 'CERT-FIX8 — PHONE FRAME (2026-11-29)') === 1);
assert('FIX8-2: phone-frame mentioned exactly 5x (div + 3 rules + media display)', count(ag, 'phone-frame') === 5);
assert('FIX8-2: bezel is board black #050607, 6px, 28px radius, chrome rim', ag.includes('.phone-frame{position:fixed;inset:0;z-index:46;pointer-events:none;display:none;border:6px solid #050607;border-radius:28px;box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.45)'));
assert('FIX8-2: frame is pointer-events:none (can never eat a tap)', ag.includes('pointer-events:none;display:none;border:6px solid #050607'));
assert('FIX8-2: camera lens + home pill present', ag.includes('.phone-frame::before{content:"";position:absolute;top:-5px;') && ag.includes('.phone-frame::after{content:"";position:absolute;bottom:-5px;'));
assert('FIX8-2: mobile-only (media max-width:640px), royal frame shifts in 6px', ag.includes('@media(max-width:640px){\n    .phone-frame{display:block}\n    .royal-frame{inset:6px}'));
assert('FIX8-2: mobile stage margin 22px + height with 22px', ag.includes('.stage{margin:22px 22px 14px;height:calc(100dvh - 22px - 14px - 49px)}'));
assert('FIX8-2: mobile footer margin 22px', ag.includes('.legalbar{margin:0 22px 8px}'));
assert('FIX8-2: end-slide rule still wins (higher specificity, height:auto)', ag.includes('.stage.slide-end{height:auto}'));
assert('FIX8-2: no pink anywhere in the new block', !FIX8_CSS.toLowerCase().includes('pink'));
// Exact reconstruction: removing the div + CSS block reproduces live r9 base.
{
  const reconstructed = ag.split(FIX8_CSS).join('').split(PHONE_DIV + '\n').join('');
  assert('FIX8-2: undoing the 2 known changes reproduces the LIVE R9 base exactly', reconstructed === AG_BASE);
  if (reconstructed !== AG_BASE) {
    for (let i = 0; i < Math.min(reconstructed.length, AG_BASE.length); i++) if (reconstructed[i] !== AG_BASE[i]) { console.log('  FIRST DIFF at char', i, JSON.stringify(reconstructed.slice(i - 60, i + 60)), 'VS', JSON.stringify(AG_BASE.slice(i - 60, i + 60))); break; }
    console.log('  lengths rebuilt/base:', reconstructed.length, AG_BASE.length);
  }
}
// Agreement: no JS touched — the 3 inline scripts must still node --check.
// (Checked by verify step via extraction; here assert no <script> count changed.)
assert('FIX8-2: script count unchanged (no JS touched)', count(ag, '<script>') === count(AG_BASE, '<script>') && count(ag, '</script>') === count(AG_BASE, '</script>'));
assert('FIX8-2: video/deck flow strings intact (PROMAX, LET\'S GO, footer 1+12)', ag.includes('PROMAX PLAYER') && ag.includes("LET'S GO") && ag.includes('legalToggle'));
assert('FIX8-2: bridge strings still absent', count(ag, 'Welcome. Let\'s begin with trust') === 0 && count(ag, 'Begin the visual story') === 0);
const agOut = Buffer.from(ag, 'utf8');
writeFileSync(LANE + 'agreement-fix8.html', agOut);
console.log('agreement-fix8.html', agOut.length, 'B sha256', sha(agOut), '(base was 23410606 B)');
console.log('BUILD DONE');
