// AGREEMENT BRIDGE-REMOVAL build (2026-11-29, Shawn-ordered ~10:51 MST).
// BASE: the staged agreement bytes as they serve TODAY from r7
// (agreement-certfix1.html, 22,941,242 B, sha 1e154f5a...) — VERIFIED by
// re-fetch before building: staged /agreement ALREADY lands on the video
// page (PROMAX PLAYER, NAYA'S WELCOME title, WATCH NAYA'S WELCOME, audio
// 0:00/4:18, LET'S GO). Zero bridge strings in those bytes. The bridge
// lives only on LIVE nayanet.app, which this round does NOT touch.
// What was actually broken in the staged bytes (measured by real Chromium
// probe at 390x844 + 1440x900, evidence/probe-bridge-removal.json):
//   F1 footer below the fold: .stage takes a full 100dvh and .legalbar
//      sits below it, so the single "agreement" link is 57px (phone) /
//      61px (desk) below the fold. Scope 2: nothing below the fold that
//      should be visible.
//   F2 phone title statically clipped: the ticker only scrolls while the
//      video plays, so at rest the phone title sits cut mid-word
//      ("...THE COLLECTIVE AGREEME"). The ticker was built to scroll;
//      it now scrolls at rest on the cover. Desktop (no overflow, no
//      .scroll class) is unchanged.
// FIX3 = those two fixes + phone slack trim, appended as ONE clearly
// marked CSS block at the end of <style>. Nothing else in the file
// changes: no JS, no HTML, no copy. Identity + portal are copied
// byte-for-byte from the fix7 lane (fix7 round still running — DO NOT
// touch its files; this script only READS them).
// GATE 1: this script enforces family fingerprint + base shas + FIX3
// markers + bridge-absence + node --check of every inline script, and
// exits non-zero on any failure. The deploy gate (deploy-gate-bridge.mjs)
// re-checks before any PUT.
import {readFileSync, writeFileSync, copyFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = new URL('./', import.meta.url).pathname;
const FIX7 = '/home/hatch/workspace/team-nitro/portal-frontpage-fix-20261125/cert-fix7/maker/';
let fail = 0;
const check = (name, ok, detail) => { console.log((ok ? 'PASS ' : 'FAIL ') + name + (detail ? ' — ' + detail : '')); if (!ok) fail++; };

// 1. Family fingerprint (only source for parts)
const famBuf = readFileSync('/home/hatch/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html');
check('family fingerprint 436400 B sha 8a25720d...', famBuf.length === 436400 && sha(famBuf) === '8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971', famBuf.length + ' B sha ' + sha(famBuf).slice(0, 12) + '...');

// 2. Base agreement = the bytes staged TODAY on r7
const base = readFileSync(FIX7 + 'agreement-certfix1.html');
check('base agreement is the staged bytes (22941242 B sha 1e154f5a...)', base.length === 22941242 && sha(base) === '1e154f5a3a35c7070854fbac117a5cfd5031eb4b29b538d3346f1208788103e7', base.length + ' B sha ' + sha(base).slice(0, 12) + '...');
const html = base.toString('utf8');
const BRIDGE = ["Welcome. Let's begin with trust", 'Begin the visual story', 'Read the agreement'];
for (const s of BRIDGE) check('bridge string absent from base: "' + s + '"', !html.includes(s));
for (const s of ['PROMAX PLAYER', 'Watch Naya', 'the actual recording', 'Let&rsquo;s Go', '4:18']) check('video-page string present in base: "' + s + '"', html.includes(s));
check('footer is ONE agreement link + 12 hidden (FIX2)', html.includes('id="legalToggle"') && html.includes('>agreement</button>') && (html.match(/data-legal-open="/g) || []).length === 12);
check('exactly one </style> to append to', (html.match(/<\/style>/g) || []).length === 1);

// 3. FIX3 block — appended at end of <style>, nothing else changes
const FIX3 = `
/* ============ FIX3 — AGREEMENT BRIDGE REMOVAL (2026-11-29) ============
   Staged /agreement already lands on the video page (no bridge in these
   bytes — verified by re-fetch before building). The cover fit is what
   was broken, measured by real Chromium probe (390x844 + 1440x900):
   F1 footer below the fold (57px phone / 61px desk): .stage took a full
   100dvh and .legalbar sat below it. The stage now reserves the
   footer's 49px (40px box + 8px bottom margin + its 1px top border)
   and the footer trims to 40px + 8px margin, so cover + footer land
   inside exactly 100dvh on both widths — probe cycle 2 caught a 1px
   page overflow from that border, fixed by the 49th pixel.
   F2 phone title statically clipped at rest ("...AGREEME"): the ticker
   only scrolled while the video played. On the cover it now scrolls at
   rest, so the whole title passes through. Desktop (no overflow, no
   .scroll) is unchanged.
   F3 phone slack: 18px trimmed from the cover stack so the deck keeps
   breathing room inside the shorter stage. */
.stage{height:calc(100dvh - var(--bw) - 14px - 49px)}
.legalbar{margin:0 var(--bw) 8px;padding:4px 10px 6px}
#screen-cover .ticker.scroll .tick-track{animation-play-state:running}
@media(max-width:640px){
  #screen-cover .pm-side{padding:8px 14px}
  #screen-cover .pm-side .orb-wrap:not(.jewel){width:88px;height:88px}
  #screen-cover .cover-saying{margin-top:4px}
  #screen-cover .cover-n{margin-top:4px}
}
`;
const out = html.replace('</style>', FIX3 + '</style>');
check('FIX3 block inserted exactly once', out.split('FIX3 — AGREEMENT BRIDGE REMOVAL').length - 1 === 1);
check('only the FIX3 block differs from base (remove FIX3 -> base exactly)', out.replace(FIX3, '') === html);
for (const s of BRIDGE) check('bridge string absent after FIX3: "' + s + '"', !out.includes(s));
for (const s of ['.stage{height:calc(100dvh - var(--bw) - 14px - 49px)}', '.legalbar{margin:0 var(--bw) 8px;padding:4px 10px 6px}', '#screen-cover .ticker.scroll .tick-track{animation-play-state:running}']) check('FIX3 marker present: ' + s.slice(0, 44) + '...', out.includes(s));
writeFileSync(LANE + 'agreement-bridge-removal.html', out);
const outBuf = readFileSync(LANE + 'agreement-bridge-removal.html');
console.log('agreement-bridge-removal.html', outBuf.length, 'B sha256', sha(outBuf));

// 4. U12: node --check every inline script in the new file
const scripts = [...out.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
console.log('inline scripts found:', scripts.length);
scripts.forEach((s, i) => {
  const tmp = LANE + 'evidence/.fix3-script-' + i + '.js';
  writeFileSync(tmp, s);
  try { execFileSync('node', ['--check', tmp], {stdio: 'pipe'}); console.log('PASS node --check inline script ' + i + ' (' + s.length + ' chars)'); }
  catch (e) { console.log('FAIL node --check inline script ' + i); fail++; }
});

// 5. Identity + portal: identity is taken from the STAGED r7 bytes
// (evidence/staged-...-identity.html, re-fetched this round), NOT from
// the fix7 lane file — the lane file MOVED under this round at 10:58 MST
// and fix7 RE-DEPLOYED r7 during this round: staged identity is now
// 613,265 B sha 3ca0ed6a... (re-fetched 11:0x MST). The staged bytes are
// the only verified fix7 bytes; the gate pins THOSE.
copyFileSync(LANE + 'evidence/staged-portal-frontpage-fix-20261125-r7-staging-identity.html', LANE + 'identity.html');
copyFileSync(FIX7 + 'portal.html', LANE + 'portal.html');
copyFileSync(FIX7 + 'sw.js', LANE + 'sw.js');
check('identity = staged r7 bytes NOW (613265 B sha 3ca0ed6a...)', sha(readFileSync(LANE + 'identity.html')) === '3ca0ed6aa94a44f13036c612f625ba6e910dfe47508d6955ba482fea5b2ef6fa' && readFileSync(LANE + 'identity.html').length === 613265);
check('portal copied byte-for-byte (FIX3 sha 6284d8ba...)', sha(readFileSync(LANE + 'portal.html')) === '6284d8bac7b5454cb31d4848ba2361c57d30750d30de20f7b9805433e5dd8489');
check('sw.js copied byte-for-byte', sha(readFileSync(LANE + 'sw.js')) === sha(readFileSync(FIX7 + 'sw.js')));

if (fail) { console.log('BUILD: ' + fail + ' FAILURE(S) — NOTHING WRITTEN FOR DEPLOY'); process.exit(1); }
console.log('BUILD: ALL PASS');
