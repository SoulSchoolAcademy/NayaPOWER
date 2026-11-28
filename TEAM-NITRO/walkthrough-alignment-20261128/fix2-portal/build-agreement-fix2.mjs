// Walkthrough-alignment FIX2 — agreement video-page fix (maker).
// Base: agreement-base.html = the CURRENT staged /agreement bytes
// (KV key agreement-v25-r6f.html), sha 48420f96... — verified below.
// The staged /agreement ALREADY opens on the PROMAX PLAYER video page
// (no bridge page: "Let's begin with trust" / "Begin the visual story"
// occur 0x; red-N tap + inspect proved it 2026-11-28). What Shawn
// asked to FIX on it (voice call 2026-11-28 ~16:08 MST):
//   (a) VIDEO + AUDIO CUT OFF — measured 2026-11-28:
//       desktop 1280x800: .promax 159-969 (169px below the fold); the
//       video column runs long (art frame 377 + saying 105 + cover-N
//       84 + cap 42 -> bottom 987), the audio column ends 813.
//       mobile 390x844: .promax 137-851 (7px below the fold);
//       LET'S GO 784-836 sits inside, audio panel ends 841.
//       Fix (same technique as the file's own ROUND 6f D5a phone
//       compact — new rules, same screen, desktop + mobile):
//       desktop (>=641px): art frame max-height 260, saying 28px,
//       cover-N 56px, orb-wrap 140px, tighter paddings — saves ~240px,
//       whole player + LET'S GO inside 800. Mobile (<=640px): trim
//       pm-main/pm-side bottom padding 4px — saves ~8px, promax
//       bottom ~843, inside 844.
//   (b) FOOTER LINKS — all 12 legal buttons showed in rows. Fix:
//       ONE link shows ("agreement"); the 12 stay in the DOM, hidden
//       behind it, and open on click. The buttons themselves (and
//       their data-legal-open handlers) are untouched.
//   (c) LET'S GO — untouched: btnStart -> current=0, renderSlide(),
//       show('slide') — first slide "THE OLD WAY". Verified by tap.
// Nothing else in the file changes. Restore path: re-PUT
// agreement-base.html to the same KV key.
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
const sha = b => createHash('sha256').update(b).digest('hex');
const DIR = new URL('./', import.meta.url).pathname;

const aBase = readFileSync(DIR + 'agreement-base.html');
const aBaseSha = sha(aBase);
if (aBaseSha !== '48420f964efa21ee900e4d2b8ae59917b4a4519bb53c2759a15cce0753399fb7')
  throw new Error('agreement-base sha mismatch (staged bytes moved?): ' + aBaseSha);
let a = aBase.toString('utf8');
const acount = (sub) => a.split(sub).length - 1;
const arep = (oldS, newS, n, label) => {
  const c = a.split(oldS).length - 1;
  if (c !== n) throw new Error(label + ': expected ' + n + ' occurrence(s), found ' + c + ' :: ' + oldS.slice(0, 90));
  a = a.split(oldS).join(newS);
};

// --- (b) Footer: one "agreement" link; the 12 stay, hidden behind it. ---
arep('<nav class="fp-legal-links" aria-label="Legal pages">',
  '<button class="fp-legal-link fp-legal-toggle" id="legalToggle" type="button" aria-expanded="false">agreement</button><nav class="fp-legal-links" id="legalLinks" aria-label="Legal pages" hidden>',
  1, 'A-footer-toggle');

// --- (a)+(b) CSS: footer hide rule + desktop fit + mobile trim. ---
{
  const i = a.lastIndexOf('</style>');
  if (i < 0) throw new Error('agreement: no </style>');
  const css = `
/* WALKTHROUGH ALIGNMENT 2026-11-28 (FIX2, agreement video page) —
   Shawn's call ~16:08 MST. (b) FOOTER: the 12 legal links no longer all
   show — one "agreement" link shows, click to see all. The nav's own
   display:flex would override the hidden attribute, so the [hidden]
   rule is explicit. The toggle reuses .fp-legal-link, so it looks like
   the links it guards. (a) FIT: the video + audio were cut off at the
   edges — desktop .promax ran to 969 in an 800 viewport, mobile to
   851 in 844. Same technique as the file's own ROUND 6f D5a phone
   compact: trim the cover stack until the whole player fits. Desktop
   saves ~240px (frame 377->260, saying 42->28px, cover-N 84->56,
   orb-wrap 184->140, paddings); mobile saves ~8px (bottom paddings).
   LET'S GO and the deck are untouched. */
.legalbar .fp-legal-links[hidden]{display:none}
@media (min-width:641px){
  #screen-cover .pm-art-frame{max-height:260px}
  #screen-cover .cover-saying{font-size:28px;margin-top:6px}
  #screen-cover .cover-n{width:56px;height:56px;margin-top:6px}
  #screen-cover .pm-side .orb-wrap{width:140px;height:140px}
  #screen-cover .pm-main{padding-top:6px;padding-bottom:6px}
  #screen-cover .pm-side{padding-top:8px;padding-bottom:8px}
  #screen-cover .pm-cap{padding-top:6px}
}
@media (max-width:640px){
  #screen-cover .pm-main{padding-bottom:2px}
  #screen-cover .pm-side{padding-bottom:4px}
}
`;
  a = a.slice(0, i) + css + a.slice(i);
}

// --- (b) Wiring: the toggle opens/closes the 12 links. ---
{
  const i = a.lastIndexOf('</body>');
  if (i < 0) throw new Error('agreement: no </body>');
  const js = `<script>/* FIX2 (agreement footer): one "agreement" link guards the 12
   legal links — click toggles them open/closed. The 12 buttons and
   their data-legal-open handlers are untouched. */
(function(){var t=document.getElementById('legalToggle'),n=document.getElementById('legalLinks');if(!t||!n)return;t.addEventListener('click',function(){var open=n.hidden;n.hidden=!open;t.setAttribute('aria-expanded',String(open));});})();
</script>
`;
  a = a.slice(0, i) + js + a.slice(i);
}

const aassert = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) process.exitCode = 1; };
aassert('base is the current staged /agreement (48420f96...)', aBaseSha.startsWith('48420f96'));
aassert('(b) ONE footer link shows: toggle present once, nav hidden', acount('id="legalToggle"') === 1 && acount('id="legalLinks" aria-label="Legal pages" hidden') === 1 && a.includes('>agreement</button>'));
aassert('(b) all 12 legal buttons intact (data-legal-open x12)', acount('data-legal-open=') === 12);
aassert('(b) hidden rule present (flex would override hidden)', a.includes('.legalbar .fp-legal-links[hidden]{display:none}'));
aassert('(a) desktop fit rules present', a.includes('#screen-cover .pm-art-frame{max-height:260px}') && a.includes('#screen-cover .pm-side .orb-wrap{width:140px;height:140px}') && a.includes('#screen-cover .cover-saying{font-size:28px'));
aassert('(a) mobile trim rules present', a.includes('#screen-cover .pm-main{padding-bottom:2px}'));
aassert('no bridge page (0x "begin with trust" / "visual story")', acount('begin with trust') === 0 && acount('Begin the visual story') === 0);
aassert('video page intact (PROMAX + ticker + audio + LET\'S GO)', a.includes('PROMAX PLAYER') && a.includes('NAYA&rsquo;S WELCOME') && a.includes('id="btnStart"') && a.includes('id="videoPoster"'));
aassert('LET\'S GO still enters the deck at slide 0', a.includes("document.getElementById('btnStart').addEventListener('click', function(){ current = 0; renderSlide(); show('slide'); })"));
aassert('deck first station still THE OLD WAY', a.includes('THE OLD WAY'));
{
  const blocks = [...a.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  let bad = [];
  blocks.forEach((code, i) => { try { new vm.Script(code); } catch (e) { bad.push(i + ': ' + e.message); } });
  aassert('all ' + blocks.length + ' agreement inline scripts compile (vm.Script)', bad.length === 0);
  if (bad.length) console.log('  COMPILE FAILURES: ' + bad.join(' | '));
}
const aOut = Buffer.from(a, 'utf8');
writeFileSync(DIR + 'agreement-fix2.html', aOut);
console.log('agreement-fix2.html', aOut.length, 'B sha256', sha(aOut));
console.log('agreement-base was', aBase.length, 'B; delta', aOut.length - aBase.length, 'B');
