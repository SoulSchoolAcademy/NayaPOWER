# MAKER REPORT — CERT-FIX6 (2026-11-29)

**Round:** Certificate FIX6 — Shawn's addition, same morning, on the FIX5 build.
**Scope:** staged only. Nothing live, nothing sent to Shawn.
**Staged page:** https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev/identity.html
**Base:** FIX5 commit `85361d4c` (identity 733,120 B, sha `9a8ad085…`).
**Lane:** `~/workspace/team-nitro/portal-frontpage-fix-20261125/cert-fix6/maker/`

## Deliverables (final, verified)

- **Staged identity.html:** 609,245 B, sha256 `30dfeafec9967cb6301bb6250a2a68954396a7359677774d396dd20b2d838851` — re-fetched from staging after deploy and confirmed byte-identical to the lane file.
- **Staged worker:** `worker-consolidated.js` 14,614,203 B, sha256 `6c19958e4c98c6e3c763285c11b84c9a8e1af2cd2945182beecbf213dfb607a2`.
- **GitHub:** branch `portal-frontpage-fix-20261125-r6` (SoulSchoolAcademy/NayaPOWER), commit — see the commit step below for the sha (parent `85361d4c` = FIX5).
- **Portal and agreement untouched:** portal 13,978,933 B sha `6284d8ba…`; agreement 22,941,242 B sha `1e154f5a…` (KV key `agreement-v25-r6f.html`, not re-PUT).
- **Proof:** build script 28/28 PASS; staged verifier 25/25 PASS; real Chromium probe (fresh profile, 390×844 + 1440×900, two build→deploy→probe cycles); `check-design-laws.py` 2 FAIL / 1 WARN — identical to the FIX5 base (pre-existing lines only), zero new violations.

## What changed, per Shawn's item (his addition supersedes FIX5 item 3)

### 1. Emblem OUT of the bottom — bottom is JUST the I, centred
The emblem img is gone from the foot row (HTML line + its data URI — the file shrank 733,120 → 609,245 B, almost all of it the emblem's base64) and every emblem CSS rule is gone (the pre-FIX5 48px base rule + the whole FIX5 emblem block + the certified desk guard). The foot row is a centred column with one child: the pearl I (44px, untouched — same style, same id, same wiring). Nothing beside it, nothing below it. Verified: 0 occurrences of `cert-emblem` / `certEmblem` / the emblem data URI in the staged bytes, and the probe finds no emblem element at either width.
The I is **bottom-anchored**: the foot zone stretches to its band and the foot row takes the free space above it (`margin-top: auto`), so ENTER stays directly beneath the input (the harness gate, gap ≤ 24px) and the I sits at the frame's bottom edge — phone rest 35px above the plaque bottom, desk rest 21px, phone certified 35px, desk certified 21px. The gap between ENTER and the I (189px phone / 225px desk at rest) is the breathing room, not a void — the I is the last thing on the page, with the frame's bottom edge and corner crests right below it.

### 2. The RIGHT PHONE FRAME — the certificate reads as a phone, and the I panel pops up INTO it
**The judgment call.** The family file holds no phone-frame element to harvest (its "shell" is boards-within-boards — which is what the plaque already is; verified by outlining the whole file, `evidence/family-outline.cjs`). So the phone frame IS the plaque itself (ONE-BUILD: same frame, same parts, no new layout, no invented component):
- **Desktop (1440×900):** the plaque is now a centred phone-width slab — 430px wide, rounded 28px, floating on the dark page below the full-width top bar — instead of a full-bleed void. Inside it the page renders at phone sizes (28px title, the phone's name clamp, phone face padding), so the desk view IS the phone view. The probe measures the slab at x505–935, y64–884 — the whole phone visible, no page scroll. Long documents scroll INSIDE the phone (`overflow-y: auto` on the face) instead of clipping — a phone scrolls, it never slices. (In the event, no state needs the scroll: certified desk fits with scrollHeight == clientHeight.)
- **Phone (390×844):** the plaque fills the screen — it IS the phone. The bottom void (the empty black below the I once the emblem was out) is killed by the bottom anchor in item 1.
- **The I panel** stops being a solid-black full-screen takeover ("plain text in the middle of a blank page") and is now a **framed obsidian card inside the phone frame**: dimmed backdrop (`rgba(2,2,3,0.70)` + 3px blur) so the phone's labels, title, seal and frame stay visible around it; a 342px board with the ENTER button's own 6-layer depth recipe (obsidian gradient, bright rim, contact + throw + purple halo); the exact headline ("Claim your smart name — one person, one route, forever.", 25px) and the exact privacy text; the X close rebuilt as the I button's own pearl (same radial, same white rim, same shadow, same press physics); and a short spring pop-in as the card lands. Probe: card 342×567 phone (24px margins to the plaque) and 342×544 desk, inside the plaque on both widths (margins 51/51/126/150 desk), headline + text exact, X closes cleanly back to the certificate.

### 3. The RIGHT N, NOT spinning upside down — N still, only the outer flow moves
**No code change was needed for the seal in this round: FIX5 already built exactly this.** The OFFICIAL N (`OFFICAL_N.png`, sha `9da7396c…`, re-verified) stays byte-for-byte, upright, never rotating; the spin is the orbit ring around the seal (white + royal-purple `#8e24aa` arcs, 60s linear). Re-proven on the FIX6 bytes by timed renders: orbit angle 12.1° → 75.0° → 136.2° (phone) and 11.5° → 74.4° → 137.3° (desk) over 20s, N at 0.0° throughout, at both widths. The seal clips (t0/t10/t20) show the N upright and legible in every frame — it reads as an N, never a Z.
**Why Shawn saw a spinning N:** the staged FIX5 bytes were verified identical to the lane file, the worker serves identity with `cache-control: no-store`, and the page registers no service worker (the lane `sw.js` is self-retiring and identity.html never registers it). The "spinning N" is FIX4's 120s whole-image spin — a tab opened before the FIX5 deploy still shows it until it reloads. The FIX6 deploy is fresh bytes under the same URL; a reload shows the still N with the moving orbit.

### 4. ENTER reads "Enter NayaNET"
HTML label `>Enter NayaNET<` and the `_unclaim` restore updated to match; "Claiming…" during the claim itself is a transient state label, not the button's name, and is left as it is. The catch: `.ab-title` carries `text-transform: uppercase`, which would have rendered it "ENTER NAYANET" — the transform is lifted for this button only (`.activate-btn .ab-title { text-transform: none; }`), letter-spacing kept. Probe: rendered label `Enter NayaNET` at both widths, computed `text-transform: none`, 21.44px, still the black obsidian pill with the thin green edge (`rgb(7,146,95)` measured both widths) and white text.

### 5. PRO and professional — no flat buttons, real depth, same family, centred to the Enter button
Audit, not restyle: ENTER (6-layer depth recipe), the I (radial pearl + shadow + hover lift + press-in), the input well (carved well, inset shadows, silver rim, green focus travel), and the link/mail lines (7-layer lit slabs) all already carry layered depth — none of them is flat. The one flat control was the privacy X (single shadow on flat black); it is now the I button's own pearl (item 2). Spacing is the family's rhythm; centring is measured, not claimed: title, input, ENTER, I, name, status and both lines all share one centre — cx 195 on phone, cx 720 on desk — in rest, typing and certified states.

## Standing items (still holding from FIX5)

- **Date/time gone altogether:** 0 occurrences of `sysClock` / `tickClock` / `formatCertStamp` / `formatCertDate` / `UTC` / `November` / `setInterval` / `certLiveDate` in the staged bytes (data URIs stripped) and no month word, no UTC, no `HH:MM` in the rendered face text at either width. No live clock anywhere. Regalia keeps "Certificate Nº 000927 · Certified".
- **Heading clearly bigger:** 28px Marcellus white layered, centred, two lines at both widths. Note the desk change: FIX5 had the desk title at 40px; in FIX6 the desk view IS a phone (430px frame), so the title steps to the phone's 28px — proportionally bigger in its column than 40px was in the old 985px column, and the same size Shawn approved on the phone. Named here as the judgment call it is.
- **Name whole/unclipped:** "Shawn" 352×52 phone / 388×53 desk, scrollWidth == clientWidth in typing and certified states.
- **Fresh claim form proven** in a fresh browser profile (empty localStorage — the eye had only ever seen welcome-back on a device with a saved alias): type "Shawn", name whole, all four blocks the same aligned style (352 wide phone / 388 wide desk, all centred on the Enter axis), ENTER green. Screenshots: `cf6-phone-typing.png`, `cf6-desk-typing.png`.

## Probe-caught defects fixed in-round (two build→deploy→probe cycles)

1. **Certified phone I floated 101px above the plaque bottom** (cycle 1). Cause: the stretch was scoped to non-certified only, so the welcome-back foot zone stayed centred in its band. Fix: the foot zone stretches in EVERY state (the selector lost its `:not(.is-certified)`). Cycle 2: phone certified I is 35px above the plaque bottom, desk certified 21px — the same anchor as rest. The certified stack is tall, so the shift is small and nothing else moved.
2. **Desk panel card measured 328px against the 342px rule** (cycle 1, 800ms after opening). Cause: the pop-in animation's start scale — 342 × 0.96 = 328.3, caught mid-flight (the animation's start varies run to run). Re-measured at +2.8s in cycle 2: 342px, computed width 342px, transform none, on both widths. Transient, not a width bug — no code change.

## §11 check, in writing (design laws + five gates)

- **Laws read before design work:** `THE-NAYA-DESIGN-LAWS.md` (read in full in FIX5; re-checked for this round) + the checker. Applied: §1 circles get flow (the orbit ring, 60s — inside the 60–180s ambient band); §2.3 headline scale 25 — deviation named (28px by Shawn's newer word, and 28px in the desk frame because the desk view is a phone); §3.1 deep palette (orbit arcs white + `#8e24aa` only; panel halo royal purple); §8 pearl/diamond I-button (the X is the I's own pearl); §4 real shadows (the panel board's contact + throw; the foot row's grounding is the frame itself).
- **Checker:** `check-design-laws.py` on the new identity.html: **2 FAIL / 1 WARN — identical to the FIX5 base** (`.top-system-bar .naya-btn` gray at line 258; `.activate-btn.dim` gray at line 880; `color:transparent` warn at 1404 — the same pre-existing lines, only the line numbers moved). Zero new violations.
- **Gate 1 — Is it right?** Yes: every change is Shawn's own words, staged only, nothing live, nothing to him directly.
- **Gate 2 — Is it what they truly need?** Yes: the five items are his list, done in one round, walked at true 390×844 from the fresh claim form.
- **Gate 3 — Is it mine to do?** Yes: staged certificate only. Portal + agreement byte-identical to FIX3; no money, no credentials, no destructive action.
- **Gate 4 — Is now the time?** Yes: the round is the addition he sent this morning; the two probe cycles stayed inside the hour's work.
- **Gate 5 — Can I prove it?** Yes: build 28/28, staged verify 25/25, probe numbers + screenshots below.

## Evidence

- `evidence/certfix6-verify-staged.txt` — staged verifier log (25/25 PASS).
- `evidence/cf6-probe-log.json` + `cf6-probe-log.txt` — full probe numbers.
- `evidence/probe-certfix6.py` — the probe (Playwright Chromium, fresh profile; run with `/home/hatch/.pw-venv/bin/python` — the system `python3` has no playwright module).
- `evidence/cf6-phone-rest.png`, `cf6-phone-typing.png`, `cf6-phone-privacy.png`, `cf6-phone-certsim.png` — phone 390×844.
- `evidence/cf6-desk-rest.png`, `cf6-desk-typing.png`, `cf6-desk-privacy.png`, `cf6-desk-certsim.png` — desk 1440×900 (the phone frame).
- `evidence/cf6-phone-seal-t0/t10/t20.png`, `evidence/cf6-desk-seal-t0/t10/t20.png` — timed seal clips (N upright, orbit advancing).
- `evidence/design-laws-cf6-identity.txt`, `evidence/design-laws-cf6-identity-base.txt` — law checks (new vs base).
- `evidence/family-outline.cjs` — the family-file outline that established there is no phone-frame element to harvest (the plaque is the frame).

## Probe limits (stated honestly)

- Google Fonts + Supabase both fail through the forwarder with `ERR_CERT_AUTHORITY_INVALID` (plus one 404, favicon — pre-existing). So the probe renders Marcellus in fallback serif, and certified/taken registry states are proven in bytes + a DOM-mirrored certified simulation (the page's own `setAliasState('own')` effects, including the real welcome-back status text), not by a live registry round-trip.
- The cycle-2 probe was run with the Playwright venv (`/home/hatch/.pw-venv/bin/python`); the system `python3` reports no playwright module. The forwarder (`h1-proxy-forwarder.py`, 127.0.0.1:18080) was started for the probe and stopped afterwards.

## Coordinator decisions — none outstanding

The two FIX5 open questions are answered by this round itself: Shawn's item 1 supersedes the emblem-bigger question (the emblem is out, not bigger), and his item 3 confirms the orbit-ring spin (N upright, ring spins) as the design. The one new judgment call to be aware of: the desk title is 28px, not FIX5's 40px, because the desk view is now a phone — the same frame, the same size as the phone title.
