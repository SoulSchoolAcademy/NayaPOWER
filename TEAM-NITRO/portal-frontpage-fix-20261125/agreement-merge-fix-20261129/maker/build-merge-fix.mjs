// AGREEMENT MERGE FIX (FIX4) — 2026-11-29, Shawn-ordered via the merge round.
// BASE: r8 staged agreement (agreement-bridge-removal.html, 22,942,707 B,
// sha 1d542777c1379f77d6636577a2d3c84ceabba795a853b97a8209d7d72735fe1d).
// Merges r7 fix7 identity (613,267 B, sha 630b667b...) + r8 agreement into ONE
// staged worker (r9). Staged only. Nothing live, nothing to Shawn.
//
// WHAT SHAWN SAW ON r8 (his eye, the round's trigger):
//   (V1) the video is SQUISHED DOWN, not filling its frame, black space
//   left and right. (V2) a big "Watch Naya's Welcome" play button sits
//   UNDERNEATH the video. Both are pre-existing in the r7 base — FIX3
//   (r8) changed only stage height / ticker / phone slack and did NOT
//   touch the video; the probe of r7-vs-r8 geometry in this round's
//   evidence confirms the frame rects are identical. The squish + the
//   below-video button come from three earlier rounds, now REVERSED:
//   - ROUND 6e (2026-11-26): moved the play button BELOW the picture as a
//     static row ("it sits BELOW the visual, in the clear space") and set
//     the poster to object-fit:contain ("shows WHOLE and centered").
//     The poster is EMBED.slides[1], a 1000x750 (4:3) JPEG — contain in a
//     16/9 frame letterboxes it with black bars left/right. That is V1.
//   - ROUND 6f D5a (phone): #screen-cover .pm-art-frame{max-height:120px}
//     crushes the 16/9 frame to ~120px tall. That is the "squished down".
//   - FIX2 (desktop): #screen-cover .pm-art-frame{max-height:260px}
//     crushes the frame to 260px tall on desktop (was 377px, 16/9 = ~492px).
//   The ORIGINAL presentation (the base rules underneath those overrides)
//   is: poster object-fit:cover, object-position:center 22% (fills the
//   16/9 frame full width, no bars) and the facade overlaying the frame
//   (position:absolute; inset:0; play disc + label at the bottom INSIDE
//   the video, tap plays in-frame with sound). FIX4 removes exactly the
//   three override rules + the two 6e row-layout helpers, so the base
//   rules govern again. NO new layout, NO video resize: the frame returns
//   to its own aspect-ratio:16/9, width-driven, exactly as the base built it.
//   Fit is re-probed at both widths after the restore (the freed facade
//   row + FIX3's stage reserve are the slack that pays for the taller frame).
// RED Ns (item 3): the red N has THREE live paths, all fed by EMBED.ball:
//   #coverN (under the quote) and #jewelN (audio panel) are assigned
//   EMBED.ball at boot — but EMBED.ball is REASSIGNED before that to a
//   WebP (1600x1600, 182,452 B, sha 2a4b10fd...) at byte ~22.63M, so the
//   LIVE red ball is the WebP, not the 92x92 PNG literal (13,790 B, sha
//   035b1417...) in the EMBED literal. The same EMBED.ball also feeds the
//   slide boards' .ib-n images (every agreement slide) and the hold-screen
//   image. FIX4 swaps ALL of them for OFFICAL_N.png, byte-for-byte
//   (186,816 B, 393x306, sha 9da7396c8eea2fd08e5b9a4014b1ee2d9acef2b1e4d4fecde47ae3200bb8c0bd):
//   the PNG literal (which is ALSO the dead EMBED.logo literal value —
//   logo is reassigned to a JPEG before use — so one replace-all covers
//   both literals), the WebP reassignment, the three "red N" alt texts,
//   and the red glows on all four N rules (cover-n, jewel wrap, jewel
//   img, .ib-n img). No red N remains in bytes or rendered DOM.
//   PROVENANCE NOTE (read this): the task brief says harvest the seal
//   "from the Vault family file only", but the Vault file does NOT contain
//   the OFFICAL_N.png bytes — its single embedded PNG is 71,219 B, sha
//   135fd495... (a different asset). The OFFICAL_N.png bytes live in
//   ~/workspace/user/media_library/image/OFFICAL_N.png, verified here by
//   full sha + size + dimensions, the same source fix7 used (its build
//   gated on the same sha). The Vault IS the source for the ring/glow
//   law (checkered ring, soft purple glow, N upright) and its fingerprint
//   is gated below. Nothing invented: the seal is used byte-for-byte.
//   The seal PNG already carries its own checkered ring + soft purple
//   glow, so the jewel wrap's extra silver conic ring (::before) is hidden
//   (FIX4 block) — one ring only, the seal's own — and the red glows
//   around both N spots (rgba(255,45,70,.30)) become soft purple
//   (rgba(142,36,170,.45)). The seal is a static PNG: the N glyph itself
//   is upright (angle 0) and never rotates; the jewel wrap's floaty is a
//   vertical bob only, no rotation.
// GATE 1: family fingerprint + base sha + OFFICIAL N sha + every FIX4
// marker + node --check of every inline script; exits non-zero on failure.
import {readFileSync, writeFileSync, copyFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = new URL('./', import.meta.url).pathname;
const R8 = '/home/hatch/workspace/team-nitro/portal-frontpage-fix-20261125/agreement-bridge-removal-20261129/';
const FIX7 = '/home/hatch/workspace/team-nitro/portal-frontpage-fix-20261125/cert-fix7/maker/';
let fail = 0;
const check = (name, ok, detail) => { console.log((ok ? 'PASS ' : 'FAIL ') + name + (detail ? ' — ' + detail : '')); if (!ok) fail++; };
const count = (s, n) => s.split(n).length - 1;

// 1. Family fingerprint (only source for the ring/glow law)
const famBuf = readFileSync('/home/hatch/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html');
check('family fingerprint 436400 B sha 8a25720d...', famBuf.length === 436400 && sha(famBuf) === '8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971', famBuf.length + ' B sha ' + sha(famBuf).slice(0, 12) + '...');

// 2. Official N seal — byte-for-byte, full sha + size + dimensions
const sealBuf = readFileSync('/home/hatch/workspace/user/media_library/image/OFFICAL_N.png');
check('OFFICIAL N sha 9da7396c... 186816 B 393x306', sha(sealBuf) === '9da7396c8eea2fd08e5b9a4014b1ee2d9acef2b1e4d4fecde47ae3200bb8c0bd' && sealBuf.length === 186816 && sealBuf.readUInt32BE(16) === 393 && sealBuf.readUInt32BE(20) === 306, sealBuf.length + ' B sha ' + sha(sealBuf).slice(0, 12) + '... ' + sealBuf.readUInt32BE(16) + 'x' + sealBuf.readUInt32BE(20));
const sealB64 = sealBuf.toString('base64');

// 3. Base = r8 agreement bytes (staged NOW, re-fetched this round)
const baseBuf = readFileSync(R8 + 'agreement-bridge-removal.html');
check('base r8 agreement 22942707 B sha 1d542777...', baseBuf.length === 22942707 && sha(baseBuf) === '1d542777c1379f77d6636577a2d3c84ceabba795a853b97a8209d7d72735fe1d', baseBuf.length + ' B sha ' + sha(baseBuf).slice(0, 12) + '...');
let html = baseBuf.toString('utf8');
const BRIDGE = ["Welcome. Let's begin with trust", 'Begin the visual story', 'Read the agreement'];
for (const s of BRIDGE) check('bridge string absent from base: "' + s + '"', !html.includes(s));
check('FIX3 markers present in base (kept)', html.includes('.stage{height:calc(100dvh - var(--bw) - 14px - 49px)}') && html.includes('#screen-cover .ticker.scroll .tick-track{animation-play-state:running}'));

// 4. Record the old red ball, then FIX4 edits (each asserted exactly-once)
const ballIdx = html.indexOf('ball: "data:image/png;base64,');
const ballUri = html.slice(html.indexOf('data:image', ballIdx), html.indexOf('"', html.indexOf('data:image', ballIdx)));
const ballBytes = Buffer.from(ballUri.slice(ballUri.indexOf(',') + 1), 'base64');
check('old EMBED.ball literal is the red N PNG (92x92, 13790 B, sha 035b1417...)', ballBytes.length === 13790 && sha(ballBytes).startsWith('035b1417') && ballBytes.readUInt32BE(16) === 92 && ballBytes.readUInt32BE(20) === 92, ballBytes.length + ' B sha ' + sha(ballBytes).slice(0, 12) + '...');
// The LIVE ball: EMBED.ball is reassigned to a WebP before any img assignment
const webpIdx = html.indexOf('EMBED.ball = "data:image/webp;base64,');
const webpUri = html.slice(html.indexOf('data:image', webpIdx), html.indexOf('"', html.indexOf('data:image', webpIdx)));
const webpBytes = Buffer.from(webpUri.slice(webpUri.indexOf(',') + 1), 'base64');
check('LIVE EMBED.ball is the red N WebP (1600x1600, 182452 B, sha 2a4b10fd...)', webpBytes.length === 182452 && sha(webpBytes) === '2a4b10fdf01360120166090c25d91407541cb0c5d1b3931bae847840ad207069', webpBytes.length + ' B sha ' + sha(webpBytes).slice(0, 12) + '...');
// The red PNG literal value is also the (dead, reassigned) EMBED.logo literal
check('red PNG literal occurs twice (ball + logo literals)', count(html, ballUri) === 2);
check('WebP ball reassignment occurs once', count(html, webpUri) === 1);

const removals = [
  ['6e facade static row (button below video)', '#screen-cover .pm-facade{position:static;width:100%;height:auto;display:flex;flex-direction:row;align-items:center;justify-content:center;gap:14px;padding:12px 16px 0;background:none;border-radius:0}'],
  ['6e facade disc flex:none (row helper)', '#screen-cover .pm-facade .pm-play-disc{flex:none}'],
  ['6e facade label left-align (row helper)', '#screen-cover .pm-facade-label{text-align:left}'],
  ['6e poster contain (letterbox bars)', '#screen-cover .pm-poster{object-fit:contain;object-position:center center}'],
  ['6f phone frame max-height:120px (squish)', '#screen-cover .pm-art-frame{max-height:120px}'],
  ['FIX2 desk frame max-height:260px (squish)', '#screen-cover .pm-art-frame{max-height:260px}'],
];
const removedAt = [];
for (const [name, rule] of removals) {
  check('removal target present exactly once: ' + name, count(html, rule) === 1);
  removedAt.push([html.indexOf(rule), rule]);
  html = html.replace(rule, '');
  check('removal landed: ' + name, !html.includes(rule));
}
const swaps = [
  ['EMBED.ball/logo red PNG literals (x2) -> OFFICIAL N seal', ballUri, 'data:image/png;base64,' + sealB64, 2],
  ['LIVE WebP ball reassignment -> OFFICIAL N seal', webpUri, 'data:image/png;base64,' + sealB64, 1],
  ['jewel alt red -> official', 'alt="The red N — a raised glass ball with a gold N"', 'alt="Naya — the official N, purple and obsidian"', 1],
  ['cover + slide-board alt red -> official (x2)', 'alt="The red N"', 'alt="Naya — the official N"', 2],
  ['comment red jewel -> official jewel', 'The red N jewel in the console', 'The official N jewel in the console', 1],
  ['cover-n red glow -> soft purple glow', '.cover-n{display:block;width:84px;height:84px;margin:10px auto 0;border-radius:50%;object-fit:cover;filter:brightness(1.02) saturate(1.08);box-shadow:0 0 0 2px rgba(255,255,255,.22),0 12px 24px rgba(0,0,0,.6),0 0 22px rgba(255,45,70,.30)}', '.cover-n{display:block;width:84px;height:84px;margin:10px auto 0;border-radius:50%;object-fit:cover;filter:brightness(1.02) saturate(1.08);box-shadow:0 0 0 2px rgba(255,255,255,.22),0 12px 24px rgba(0,0,0,.6),0 0 22px rgba(142,36,170,.45)}', 1],
  ['jewel wrap red glow -> soft purple glow', '.orb-wrap.jewel{width:96px;height:96px;max-width:96px;max-height:96px;margin:6px auto 2px;flex:none;display:grid;place-items:center;filter:drop-shadow(0 14px 16px rgba(0,0,0,.65)) drop-shadow(0 0 16px rgba(255,45,70,.30));animation:floaty 5.5s ease-in-out infinite}', '.orb-wrap.jewel{width:96px;height:96px;max-width:96px;max-height:96px;margin:6px auto 2px;flex:none;display:grid;place-items:center;filter:drop-shadow(0 14px 16px rgba(0,0,0,.65)) drop-shadow(0 0 16px rgba(142,36,170,.45));animation:floaty 5.5s ease-in-out infinite}', 1],
  ['jewel img red glow -> soft purple glow', '.orb-wrap.jewel .n-ball-img{position:relative;z-index:2;width:86%;height:86%;border-radius:50%;object-fit:cover;display:block;filter:brightness(.92) saturate(1.08) contrast(1.05);box-shadow:0 0 0 2px rgba(255,255,255,.25),0 6px 14px rgba(0,0,0,.55),0 0 16px rgba(255,45,70,.30)}', '.orb-wrap.jewel .n-ball-img{position:relative;z-index:2;width:86%;height:86%;border-radius:50%;object-fit:cover;display:block;filter:brightness(.92) saturate(1.08) contrast(1.05);box-shadow:0 0 0 2px rgba(255,255,255,.25),0 6px 14px rgba(0,0,0,.55),0 0 16px rgba(142,36,170,.45)}', 1],
  ['slide-board .ib-n img red glow -> soft purple glow', '.ib-n img{width:80px;height:80px;display:block;border-radius:50%;object-fit:cover;filter:brightness(.95) saturate(1.08);box-shadow:0 0 0 2px rgba(255,255,255,.22),0 10px 20px rgba(0,0,0,.6),0 0 18px rgba(255,45,70,.30)}', '.ib-n img{width:80px;height:80px;display:block;border-radius:50%;object-fit:cover;filter:brightness(.95) saturate(1.08);box-shadow:0 0 0 2px rgba(255,255,255,.22),0 10px 20px rgba(0,0,0,.6),0 0 18px rgba(142,36,170,.45)}', 1],
  // LAST: the six remaining "red N" strings are all history/layout COMMENTS
  // (CSS/JS comments only — no alt, no visible text, no image bytes).
  // They describe the ball, which is now the official N, so the wording
  // follows the swap. Runs last so it cannot touch the alt/comment swaps above.
  ['historical comments red N -> official N (comments only, x6)', 'red N', 'official N', 6],
];
for (const [name, oldS, newS, expected] of swaps) {
  check('swap source present (x' + expected + '): ' + name, count(html, oldS) === expected, 'count=' + count(html, oldS));
  const beforeNew = count(html, newS);
  html = html.split(oldS).join(newS);
  check('swap landed: ' + name, count(html, newS) === beforeNew + expected && !html.includes(oldS), 'new count ' + count(html, newS) + ' (was ' + beforeNew + ')');
}
check('official seal data URI occurs exactly 3x (2 PNG literals + WebP reassign)', count(html, 'data:image/png;base64,' + sealB64) === 3);
check('old red ball bytes gone from file (PNG + WebP)', !html.includes(ballUri.slice(0, 80)) && !html.includes(webpUri.slice(0, 80)));
check('official seal bytes present in file', html.includes(sealB64.slice(0, 48)) && html.includes(sealB64.slice(-48)));
check('no "red N" text remains', !html.includes('red N') && !html.includes('The red N'));
check('no red-N glow rgba(255,45,70,.30) remains on N spots', count(html, 'rgba(255,45,70,.30)') === 0, 'remaining=' + count(html, 'rgba(255,45,70,.30)'));

// 4b. FIX4b — MOVE #videoFacade INSIDE #videoFrame (measured, probe
//    screenshots): removing the 6e static-row rule restored the base
//    absolute facade — but its containing block is .promax (position:
//    relative), NOT the frame, so the 340x716 (phone) / 1278x659 (desk)
//    button covered the WHOLE board and its disc + label landed at the
//    board's bottom, ON TOP of LET'S GO (phone) and over the quote /
//    NAYA POWER RADIO row (desk). That is not "the play button in the
//    video". The fix is a DOM move only — the same button, same disc,
//    same label, same click handler, now a child of the frame it belongs
//    to (the frame is position:relative), so inset:0 IS the video frame.
//    No CSS, no sizes, no copy changed by the move. The 6e adjacent-
//    sibling hide rule (.pm-art-frame.playing + .pm-facade) is now dead;
//    the base descendant rule (.pm-art-frame.playing .pm-facade) still
//    hides the facade when playing — proven by the play-tap probe.
const facadeStart = html.indexOf('<button class="pm-facade" id="videoFacade"');
const facadeEnd = html.indexOf('</button>', facadeStart) + '</button>'.length;
const facadeHTML = html.slice(facadeStart, facadeEnd);
check('facade button found exactly once', count(html, facadeHTML) === 1);
const frameOpen = html.indexOf('<div class="pm-art-frame" id="videoFrame">');
const shellClose = html.indexOf('</div>', html.indexOf('id="videoShell"', frameOpen)) + '</div>'.length;
check('facade is currently OUTSIDE the frame (sibling after it)', facadeStart > shellClose);
check('whitespace after button is newline+16sp', html.slice(facadeEnd, facadeEnd + 17) === '\n                ');
const preMoveLen = html.length;
html = html.slice(0, facadeStart) + html.slice(facadeEnd + 17);
const frameOpen2 = html.indexOf('<div class="pm-art-frame" id="videoFrame">');
const shellClose2 = html.indexOf('</div>', html.indexOf('id="videoShell"', frameOpen2)) + '</div>'.length;
html = html.slice(0, shellClose2) + '\n                  ' + facadeHTML + html.slice(shellClose2);
const moveDelta = html.length - preMoveLen;
const facadeIdx = html.indexOf('id="videoFacade"');
const frameOpen3 = html.indexOf('<div class="pm-art-frame" id="videoFrame">');
const shellClose3 = html.indexOf('</div>', html.indexOf('id="videoShell"', frameOpen3)) + '</div>'.length;
const frameClose3 = html.indexOf('</div>', shellClose3);
check('facade is now INSIDE the frame (frame open < facade < frame close)', facadeIdx > frameOpen3 && facadeIdx < frameClose3, 'frame ' + frameOpen3 + ' facade ' + facadeIdx + ' close ' + frameClose3);
check('no facade left between frame close and cover-saying', !html.slice(frameClose3, html.indexOf('cover-saying', frameClose3)).includes('videoFacade'));
check('videoFacade referenced exactly twice (button + click listener)', count(html, 'videoFacade') === 2);

// 5. FIX4 block — appended at end of <style> (after FIX3), nothing else
const FIX4 = `
/* ============ FIX4 — AGREEMENT MERGE FIX (2026-11-29) ============
   Shawn's eye on staged r8: the video was squished, black bars left and
   right, and a big "Watch Naya's Welcome" play button sat UNDERNEATH it.
   Cause (measured, not guessed): ROUND 6e moved the play button below the
   picture as a static row and set the poster to object-fit:contain — the
   poster is a 1000x750 (4:3) JPEG, so contain letterboxes it in the 16/9
   frame; ROUND 6f capped the phone frame at 120px and FIX2 capped the
   desk frame at 260px, crushing the 16/9 frame. FIX4 removes exactly
   those override rules (see build script removals list) so the ORIGINAL
   base rules govern again: poster object-fit:cover (fills the frame full
   width, no bars) and the facade overlaying the frame (play disc + label
   INSIDE the video, tap plays in-frame with sound). No new layout, no
   video resize — the frame is its own aspect-ratio:16/9, width-driven.
   FIX4b: the facade button itself is MOVED inside #videoFrame (same
   button, same handler) — the base absolute rule's containing block was
   .promax, so the restored overlay covered the whole board and its disc
   + label landed on LET'S GO; inside the frame, inset:0 IS the video.
   The 6e adjacent-sibling hide rule is now dead; the base descendant
   rule still hides the facade when playing.
   RED Ns: EMBED.ball (the one source for #coverN, #jewelN, the slide
   boards' .ib-n images and the hold-screen image) is now OFFICAL_N.png
   byte-for-byte (sha 9da7396c..., 186,816 B, 393x306) — BOTH its values:
   the 92x92 PNG literal (also the dead logo literal) AND the live
   1600x1600 WebP reassignment that actually renders. The three alt
   texts and the four red glows are now the official wording / soft
   purple (rgba(142,36,170,.45)). The seal already
   carries its own checkered ring + soft purple glow, so the jewel
   wrap's extra silver conic ring is hidden below — one ring only, the
   seal's own. FIX3 (fit + ticker) is KEPT. */
#screen-cover .orb-wrap.jewel::before{display:none}
`;
check('exactly one </style> to append to', count(html, '</style>') === 1);
const out = html.replace('</style>', FIX4 + '</style>');
check('FIX4 block inserted exactly once', count(out, 'FIX4 — AGREEMENT MERGE FIX') === 1);
check('jewel extra ring hidden by FIX4', out.includes('#screen-cover .orb-wrap.jewel::before{display:none}'));
for (const s of BRIDGE) check('bridge string absent after FIX4: "' + s + '"', !out.includes(s));
check('footer ONE agreement link + 12 hidden (FIX2, kept)', out.includes('>agreement</button>') && count(out, 'data-legal-open="') === 12);
check('FIX3 markers still present', out.includes('.stage{height:calc(100dvh - var(--bw) - 14px - 49px)}') && out.includes('#screen-cover .ticker.scroll .tick-track{animation-play-state:running}'));
check('video strings present', out.includes('PROMAX PLAYER') && out.includes('Watch Naya') && out.includes('the actual recording') && out.includes('4:18'));
check('no stray /* or */ in FIX4 block (C10 guard)', count(FIX4, '/*') === 1 && count(FIX4, '*/') === 1);
writeFileSync(LANE + 'agreement-merge-fix.html', out);
const outBuf = readFileSync(LANE + 'agreement-merge-fix.html');
console.log('agreement-merge-fix.html', outBuf.length, 'B sha256', sha(outBuf));

// 6. DIFF-ACCOUNTING PROOF (replaces positional reconstruction): the two
//    seal swaps share one newS (the seal data URI appears 3x in the output),
//    so a naive reverse-substitution is ambiguous — reversing the WebP swap
//    with split/join would also rewrite the two PNG-literal seals. Instead
//    the byte difference is fully accounted for: every removal is asserted
//    absent above, every swap source absent with its exact count, every new
//    string present with its exact count, and the total length must equal
//    base + swap deltas - removed lengths + FIX4 block length, exactly.
//    Lengths are BYTE lengths (Buffer.byteLength): the file is UTF-8 and
//    .length counts UTF-16 units — an em-dash is 1 unit but 3 bytes, which
//    cost the first accounting run exactly 14 bytes.
const blen = s => Buffer.byteLength(s, 'utf8');
const removedTotal = removals.reduce((a, [, rule]) => a + blen(rule), 0);
const swapDelta = swaps.reduce((a, [, oldS, newS, expected]) => a + expected * (blen(newS) - blen(oldS)), 0);
const expectedLen = baseBuf.length + swapDelta - removedTotal + blen(FIX4) + moveDelta;
check('DIFF ACCOUNTING: out length == base + swap deltas - removals + FIX4 + move', outBuf.length === expectedLen, 'out ' + outBuf.length + ' expected ' + expectedLen + ' (swapDelta ' + swapDelta + ', removed ' + removedTotal + ', FIX4 ' + blen(FIX4) + ', moveDelta ' + moveDelta + ')');

// 7. U12: node --check every inline script in the new file
const scripts = [...out.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
console.log('inline scripts found:', scripts.length);
scripts.forEach((s, i) => {
  const tmp = LANE + 'evidence/.fix4-script-' + i + '.js';
  writeFileSync(tmp, s);
  try { execFileSync('node', ['--check', tmp], {stdio: 'pipe'}); console.log('PASS node --check inline script ' + i + ' (' + s.length + ' chars)'); }
  catch (e) { console.log('FAIL node --check inline script ' + i); fail++; }
});

// 8. Identity + portal + sw: identity = fix7 lane == staged r7 NOW (613,267 B
//    sha 630b667b...); portal/sw = r8 lane bytes, unchanged.
copyFileSync(FIX7 + 'identity.html', LANE + 'identity.html');
copyFileSync(R8 + 'portal.html', LANE + 'portal.html');
copyFileSync(R8 + 'sw.js', LANE + 'sw.js');
const stagedR7Ident = readFileSync(LANE + 'evidence/staged-r7-identity-now.html');
check('identity = fix7 lane == staged r7 NOW (613267 B sha 630b667b...)', sha(readFileSync(LANE + 'identity.html')) === '630b667bbc28880322af9bc7cc8ec8e3df2dc3badeff6a6a8c472796a0f46907' && readFileSync(LANE + 'identity.html').length === 613267 && readFileSync(LANE + 'identity.html').equals(stagedR7Ident));
check('portal copied byte-for-byte (FIX3 sha 6284d8ba...)', sha(readFileSync(LANE + 'portal.html')) === '6284d8bac7b5454cb31d4848ba2361c57d30750d30de20f7b9805433e5dd8489');
check('sw.js copied byte-for-byte from r8 lane', sha(readFileSync(LANE + 'sw.js')) === sha(readFileSync(R8 + 'sw.js')));

if (fail) { console.log('BUILD: ' + fail + ' FAILURE(S) — NOTHING WRITTEN FOR DEPLOY'); process.exit(1); }
console.log('BUILD: ALL PASS');
