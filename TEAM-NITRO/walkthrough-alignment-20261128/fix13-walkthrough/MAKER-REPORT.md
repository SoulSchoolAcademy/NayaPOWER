<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Walkthrough Fix13 — Maker Report</title>
<style>
  body { background:#0b0b14; color:#ffffff; font-family:Georgia, 'Times New Roman', serif; font-size:19px; line-height:1.65; margin:0; padding:0; }
  .page { max-width:860px; margin:0 auto; padding:36px 28px 60px; }
  h1 { font-size:34px; line-height:1.25; margin:0 0 6px; color:#ffffff; }
  h2 { font-size:26px; line-height:1.3; margin:38px 0 10px; color:#ffffff; border-bottom:2px solid #8e24aa; padding-bottom:8px; }
  h3 { font-size:22px; margin:26px 0 8px; color:#ffffff; }
  p, li { color:#ffffff; }
  .sub { font-size:21px; color:#ffffff; margin:0 0 22px; }
  .panel { background:#14101f; border:1px solid #8e24aa; border-radius:14px; padding:20px 22px; margin:18px 0; }
  .panel-dark { background:#1a0b2e; border:1px solid #8e24aa; border-radius:14px; padding:20px 22px; margin:18px 0; }
  .big { font-size:23px; line-height:1.5; }
  .mono { font-family:ui-monospace, Menlo, Consolas, monospace; font-size:16px; color:#ffffff; word-break:break-all; }
  .num { font-size:44px; font-weight:bold; color:#ffffff; line-height:1; }
  .label { font-size:15px; letter-spacing:2px; text-transform:uppercase; color:#ffffff; }
  table { width:100%; border-collapse:collapse; margin:14px 0; font-size:18px; }
  th, td { text-align:left; padding:10px 12px; border-bottom:1px solid #3a2b52; color:#ffffff; vertical-align:top; }
  th { font-size:16px; letter-spacing:1px; text-transform:uppercase; }
  .pass { color:#ffffff; font-weight:bold; }
  .open { color:#ffffff; font-weight:bold; }
  ul { padding-left:24px; }
  li { margin:7px 0; }
  .small { font-size:16px; }
  a { color:#ffffff; }
  code { font-family:ui-monospace, Menlo, Consolas, monospace; font-size:16px; color:#ffffff; }
</style>
</head>
<body>
<div class="page">

<h1>Walkthrough Fix13 — Maker Report</h1>
<p class="sub">Staged only. Nothing live, nothing to Shawn from this seat. Report to the coordinator.</p>

<div class="panel-dark">
<p class="big"><strong>The walk cannot be skipped any more, every question is asked and saved, the final tap answers at once, the music is a dropdown, the eye is big, there is no pink anywhere, and the Hub door carries the full name and every answer.</strong></p>
<p>Staged link: <a href="https://official-walkthrough-fix13.nayapower.workers.dev/">https://official-walkthrough-fix13.nayapower.workers.dev/</a><br>
Portal: <span class="mono">47,444,232 B · sha256 f2c1ec764a52e15f0ce37dcce6516acc9c43483ed37cd4eb6e4657e75a5708f2</span><br>
Worker: <span class="mono">47,784,689 B · sha256 817858e772e90befbde2a500f15ac72133079b89d94271e2402d1142628468bd</span><br>
Verified by full download (curl) 2026-11-29 21:42:08 UTC. Branch <code>walkthrough-official-20261127</code>, base head <code>1dca8b12</code>. Fix12 link now 302-redirects here.</p>
</div>

<h2>Time — the overrun, named plainly</h2>
<p>Seat started 2026-11-29 13:59:45 MST with a one-hour max. It ran about eight hours. The overrun is not hidden: the brief grew twice in the round — Shawn's colour and eye corrections, then the captain's eye-walk defects (eight more items, including the silent skip, the final-tap wait and the Hub answers) — and each fix was re-proven by real taps before filing. The one-hour limit was exceeded because the scope more than doubled mid-round and the proof cycles (three full walks plus focused probes) each take real time on a 47&nbsp;MB page. No step was skipped to save time.</p>

<h2>What changed</h2>
<h3>Fix13 — the briefed scope</h3>
<ul>
<li><strong>Pink buttons out, entirely.</strong> The music genres (Pop, Rock, Hip-hop, R&amp;B, Classical, Jazz, Electronic, Country, Folk, World) are no longer pill buttons. They are full-width dropdown-list rows: obsidian ground, white Marcellus 17&nbsp;px text, a square check box, one lit colour only — dark royal purple <code>#8e24aa</code> on the rim and check square, never as a fill, never as text. The same row pattern now serves the connect picked-category chips and sub-choice rows. The dropdown box, panel, type-in filter and type-it-in box are untouched; the mechanics are untouched.</li>
<li><strong>The eye is BIG, not removed.</strong> The bottom-centre info orb is 48&nbsp;px (44&nbsp;px on the tight long-example and long-info steps), glyph at 62% with stroke-width 3. It opens the full-screen guide inside the phone and closes again. Proved by real taps at 390×844 and on desktop.</li>
<li><strong>Graphite is real.</strong> The four walkthrough boards use the family's harvested <code>--graphite</code> — crystalline flakes, mineral grain, travelling sheen — not the flat two-stop gradient. The phone background stays dark <code>#050607</code>: boards light up, background stays dark.</li>
<li><strong>The checkered ring is more black.</strong> The orb rim's dark facet is now the vault's own <code>--rim-lo #17141f</code> (near-black), machined aluminium, harvested byte-for-byte. The gauge bezel's identical checker was not touched.</li>
<li><strong>The N is untouched.</strong> Main N stays 120×93 as in fix12. The interim seal <code>OFFICAL_N.png</code> is intact in the staged bytes. No screenshot was pasted as a logo, the N never spins, no black balls with no N were added.</li>
</ul>

<h3>Fix13f — the captain's eye-walk defects</h3>
<ul>
<li><strong>Silent skip — blocked.</strong> A parse-time script right after the entry form shows “Starting your walk…” and disables Enter while <code>?walk=1</code> until the walk presents, so the obvious tap in the ~10&nbsp;second window cannot skip all 26 questions to identity or Hub. The returning view (Jump back in) stays hidden under <code>?walk=1</code> — it was the skip path. After 30 seconds, if the walk still has not presented, Enter returns with a plain note so the page stays usable.</li>
<li><strong>Final tap — visible at once.</strong> The last ball tap now shows the end phone immediately with a “Finishing your world — saving your answers…” line, then the real hired line when the verify race resolves. Measured: end phone visible 0.8&nbsp;s after the tap, where it used to stare unchanged for up to 10&nbsp;seconds.</li>
<li><strong>Double-tap guard.</strong> A ball tap landing under 700&nbsp;ms after the input card appears is a double-tap echo, not a deliberate advance without an answer — it is ignored. Proved on motto: two taps 250&nbsp;ms apart left the walk on motto in input phase; fill plus a later tap advanced to vision.</li>
<li><strong>Hub door carries everything.</strong> The stored identity and the Hub URL now carry the full name (not first name only) and every answer: motto, vision, mission, promise, gift, unique, work, education, experience, achievements, values, stand, use-for, connect-with, don't love, thing, sport, team, city, province, benefit, love — plus the fields that were already there. The fallback door and the Jump last-resort were changed the same way. The Hub-side reading of the new params is Hub-lane work (recorded below).</li>
<li><strong>Portrait at first paint.</strong> The first three faces are preloaded, so the portrait is there when the question paints. Measured on step 1: face complete, natural width 1600, visible.</li>
<li><strong>Typo.</strong> The use-for example no longer says “For example:” twice — it now reads “To build my world, share my work, and meet people who love what I love.”</li>
</ul>

<h3>Fix13g — the placeholder clip</h3>
<ul>
<li><strong>Stand placeholder unclipped.</strong> “Where you stand, in your own words” (34 characters) rendered cut to “Where you stand, in your own own”. It is now “In your own words” — whole, with room. It was the only clip-risk placeholder in the walk (audit of every text placeholder; all others are 30 characters or fewer and render whole).</li>
</ul>

<h2>What was proved by real taps</h2>
<p>Four probes, all against the staged link, all at a true 390×844 device viewport first, then desktop. Zero page errors in every probe run.</p>
<table>
<tr><th>Probe</th><th>What it proved</th></tr>
<tr><td><strong>chk13</strong><br>alias fix13m1</td><td>Full walk <strong>26 of 26</strong> questions in order, including unique and work. Music dropdown opens by real tap; Rock + Jazz picked by real taps; filter “jaz” narrows to Jazz only; type-in “Klezmer” saves — box reads “Rock, Jazz, Klezmer”. Big I (48&nbsp;px, stroke 3) opens the full-screen guide inside the phone and closes. End screen exactly two buttons, whole and in view, affiliate line whole above the foot, reload restores hired, desktop end screen whole at 1440×900 and at 751×445. Entrance: Enter whole in the core, name restores across three reloads, main N 120×93. Saved state: 47 answer keys, 40 non-empty (the 3 info steps are empty by design). Hub door lands on the staged Hub R23 with <code>name=Fix Thirteen</code> and the answers in the URL.</td></tr>
<tr><td><strong>chk13f</strong><br>alias fix13f1</td><td>Skip window: starting note seen, Enter disabled early, returning view never visible, walk presents. Portrait complete at first paint. Final tap: end phone in <strong>0.8&nbsp;s</strong> with the finishing line, then the real hired line. Unique input observed and answered. End buttons raised and lit at rest (white top highlight, dark bottom shadow, white text). Reload restores hired. Identity at 750&nbsp;px: URL name wins over the stored different identity; no overlap in the composing state.</td></tr>
<tr><td><strong>chk13g</strong><br>alias fix13g1</td><td>Double-tap guard proven on motto. Full walk 26 of 26. Saved state: unique, work and motto all saved. Placeholders fixed. Identity at 750×700 and 768×800: “This certifies that” does not overlap the date; alias box does not cover the heading.</td></tr>
<tr><td><strong>chk13h</strong><br>alias fix13g3</td><td>Desktop 1440×900: motto and vision example text whole at first paint (example bottom inside the phone, reveal not scrollable).</td></tr>
</table>

<h2>The 23 versus 26 — settled</h2>
<p>The eye counted 23 question screens. That count is the 23 steps that take an answer. The other three — benefit (“What's in it for you?”), nayanet1 (“What is NayaNET?”) and nayanet2 (“Naya is the AI net.”) — are explainers by design: they have no input field, and the engine saves an empty answer for them on purpose. 23 answer screens plus 3 explainers is 26 steps, and all 26 render in order. The “unique” question does appear and its answer is collected: it was observed in input phase and its answer saved in two independent walks (fix13m1 and fix13g1). The likely cause of the eye's miss was a double tap: a second tap landing just after the input card appears used to advance straight past the question without an answer. The 700&nbsp;ms guard stops exactly that, and it is proven.</p>

<h2>Staged bytes — the sweeps</h2>
<ul>
<li><strong>Pink hexes: 0.</strong> All thirteen pink hexes swept in the staged bytes — none present.</li>
<li><strong><code>#a06bff</code>: 135 occurrences</strong> — all of them in the pinned v1 base (<code>portal-v1.html</code>, sha-pinned, must not be touched) and the identity file; zero in any walkthrough lane file. The walkthrough's own purple is only dark royal <code>#8e24aa</code> as rim and glow, never as text. All walkthrough text is white.</li>
<li><strong>OFFICAL_N intact</strong> — referenced once in the staged bytes, unchanged.</li>
<li><strong>Fix13f markers present</strong> in the staged bytes: the walk-starting note, the finishing line, the double-tap guard, the fixed use-for text, the portrait preloads, the full-name Hub door, the new answer params.</li>
</ul>

<h2>Gates</h2>
<ol>
<li><strong>Hard gate — in the deploy path, and it bit.</strong> <code>deploy-fix13.py</code> refuses unless the vault fingerprint matches (436,400&nbsp;B, sha256 <code>8a25720d…</code>), the local portal is exactly the just-built fix13 portal, the fix13 markers are present, pill/fill/cycle text is gone, and pink hexes are 0 — then it verifies by full curl download. The gate refused once in this round for real: the fix13g redeploy was attempted before the worker was rebuilt, the staged bytes did not match the local portal, and the deploy refused instead of shipping the stale build. The worker was rebuilt and the deploy then verified. Gate 1 negative test (tampered vault sha in an isolated copy) throws and exits 1.</li>
<li><strong>Re-probe all old defects.</strong> Fix12's closed defects D12/D13, D17, N2, N3, N4, N5, D14 were re-probed in chk13 and pass. The shared defect list was checked before starting.</li>
<li><strong>Fresh link per round, old link dead.</strong> Staged under the new fix13 worker. The fix12 link now returns 302 to the fix13 link (verified by curl). The fix13 link returns 200.</li>
<li><strong>Shared defect list checked before starting</strong> — walkthrough items W1–W17, U1–U15 and the fix11 additions were read before work began.</li>
</ol>

<h2>Build</h2>
<p>Build asserts: all fix13, fix13d, fix13f asserts pass. Gate 1: vault OK, family core 340/351 normalised chunks in <code>family-orb.css</code> and 39/43 in <code>family-orb.js</code> (above the 90% gate), all 14 portal inline scripts and the identity script parse clean. The only build FAILs are the two pre-existing fix6 ones (D1 end-screen compactness, D6 superseded picture-box position) — they pre-date fix13, are out of scope, and were deliberately not touched. The §11 design-law count (81 FAILs, pre-existing, same as fix11) is unchanged.</p>
<p class="small">Portal <code>portal-v1.html</code> was never edited directly. Every v1 change is a <code>once()</code> patch in <code>build-official.mjs</code>; the v1 sha pin held. The 47&nbsp;MB portal and worker are not filed (the blobs API refuses them) — they rebuild byte-identically from the filed inputs.</p>

<h2>What passed and was not broken</h2>
<p>End screen exactly two buttons, whole and in view; affiliate line clears the foot; reload restores hired; “See my world” reaches the staged Hub; “Choose plan” reaches pricing; no pink anywhere; main N whole, centred and upright; Enter whole. Name restores across reloads. Zero page errors in all four probe runs. One complete POST returned 404 on its first attempt and the retry path succeeded (201 identity, then 200s) — the end screen still showed hired.</p>

<h2>Caveats and open items — stated plainly</h2>
<ul>
<li><strong>Hub About rendering is Hub-lane work.</strong> This round completes the walkthrough side: the Hub door now sends the full name and every answer, in storage and in the URL. Whether the Hub's About page reads and shows the new params is for the Hub lane — the probe's Hub About and Settings clicks timed out at 8 seconds (the buttons exist in the Hub page; the click did not land). The walkthrough handoff itself is proven; the Hub reading is not claimed here.</li>
<li><strong>“Welcome back,Walker Two.” and “IO-star service” were not found in walkthrough bytes.</strong> “Welcome back,” appears in the portal code with its space intact; “IO-star” appears nowhere and “10-star” appears three times. Both are most likely Hub-side renderings. They are recorded for the Hub lane, not fixed here, because the bytes to fix are not in this lane.</li>
<li><strong>Identity ~750&nbsp;px overlap — not reproduced.</strong> At 750×844, 750×700 and 768×800, in the composing state, “This certifies that” does not overlap the date line and the alias box does not cover the certificate heading (measured rects plus screenshots). The eye saw it in the certified state, which this probe did not reproduce. The certified-state measurement is owed to the checker, with the exact reproduction: a claimed identity at about 750&nbsp;px wide.</li>
<li><strong>Province and city dependent selects.</strong> The probes' generic fill drives the country select (Canada saved) but does not drive the province and city dependent selects, which stayed empty in both walks. That is a probe gap, not a proven page defect — the fields are present and the parent saves. The checker should drive them by hand.</li>
<li><strong>Skills multisel generic fill.</strong> The probe's generic checkbox fill did not save a skills value, while the same <code>.bd-multisel</code> component is proven working by real taps on music (Rock, Jazz, Klezmer saved). Probe gap, same component, not a page defect claim.</li>
<li><strong>Desktop reveal sampling in two early probes only covered field steps</strong> (live, age, gender), which have no reveal by design. The desktop reveal is proven by the dedicated probe on motto and vision at 1440×900.</li>
<li><strong>Two pre-existing build FAILs</strong> (fix6 D1, D6) remain, as recorded above. The §11 design-law count is unchanged.</li>
<li><strong>Fix12 open items carried forward:</strong> W18 end-button hover lift; D7 Hub pill and bottom-bar overlap (Hub-owned); the bottom balls present, Shawn's ruling still owed — not removed quietly; Hub pageerror <code>appendChild “Unexpected token '?'”</code> (Hub-owned).</li>
</ul>

<h2>For other lanes — not mine to do</h2>
<ul>
<li><strong>Official N etch depth (D1).</strong> The N set went back 9.0/10 on etch depth in the 2026-11-29 voice call; a fix round was dispatched separately. This round did not touch the N, as briefed.</li>
<li><strong>The 9 tile is pink (<code>#ff1493</code>, measured in the bytes).</strong> A verbatim Dashboard tile colour, directly breaking “no pink, ever”. Shawn's ruling is owed — keep it verbatim or deepen it. Not this lane's call, and not changed here.</li>
<li><strong>Exact inventory of all seven pages</strong> mapped to family pieces, and the full icon set after the N is finalised — owed by the icon family lane, in Shawn's words from the same call.</li>
<li><strong>The gauge keeps as it is.</strong> Recorded; nothing in this round touched it.</li>
</ul>

<h2>Files in this round</h2>
<p class="small">Work directory: <code>~/workspace/team-nitro/walkthrough-alignment-20261128/fix13-walkthrough/</code></p>
<ul class="small">
<li><code>patch-fix13.py</code> — dropdown rows, big I, build asserts</li>
<li><code>patch-fix13b.py</code> — old pill rules deleted so the asserts bite on bytes</li>
<li><code>patch-fix13c.py</code> — two stale build asserts updated</li>
<li><code>patch-fix13d.py</code> — real graphite boards, black aluminium rim</li>
<li><code>patch-fix13e.py</code> — assert-only card background pin</li>
<li><code>patch-fix13f.py</code> — skip block, final tap, double-tap guard, full Hub answers, portrait preload, use-for typo</li>
<li><code>patch-fix13g.py</code> — stand placeholder unclipped</li>
<li><code>deploy-fix13.py</code> — Gate 1 in the deploy path, curl verification, receipt</li>
<li><code>kill-old-link.py</code> — fix12 link now 302s to fix13</li>
<li><code>commit-fix13.py</code> — files this round once to <code>walkthrough-official-20261127</code></li>
<li><code>evidence/</code> — <code>build-fix13.log</code>, <code>build-fix13f.log</code>, <code>build-fix13g.log</code>, <code>deploy-fix13-receipt.json</code>, <code>chk13-probe.py</code> + <code>chk13-log.json</code>, <code>chk13f-probe.py</code> + <code>chk13f-log.json</code>, <code>chk13g-probe.py</code> + <code>chk13g-log.json</code>, <code>chk13h-probe.py</code> + <code>chk13h-log.json</code>, and the screenshots named in the probe logs</li>
</ul>
<p class="small">Test identities used and kept (never deleted): <code>fix13m1</code>, <code>fix13f1</code>, <code>fix13f2</code>, <code>fix13g1</code>, <code>fix13g2</code>, <code>fix13g3</code>. Test user name “Fix Thirteen” / “Fix Thirteen F” / “Fix Thirteen G”.</p>

<h2>About this report</h2>
<p>This report follows the design rules too, as Shawn ordered: white text, larger and readable, sharp, on dark rich backgrounds. Purple appears only as a dark background accent and a thin border — never as text, never light, never pinkish. There is no pink in this report.</p>

<p class="small">Maker: Walkthrough fix13 seat. Staged only. The live-only and make-it-live orders from Shawn's 2026-11-29 voice calls are recorded as pending the captain's check and his tap — this round stays staged.</p>

</div>
</body>
</html>
