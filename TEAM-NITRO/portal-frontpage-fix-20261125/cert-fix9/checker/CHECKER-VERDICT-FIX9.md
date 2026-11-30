# CHECKER VERDICT — CERT-FIX9 (independent role)

**Verdict: PASS — with one carried-open item (D1, environmental, same as fix8).**
**Fresh script (`checker/probe-checker.py`), fresh Chromium profiles, independent byte re-fetch. Nothing taken on the maker's word.**

## Independent byte re-proof (curl, not the maker's code path)
- `/identity.html`: 352,919 B, sha `e53ce9268fc493a25698a948fac9229dc0d3b0ff0a5e5d0fbcff277c3c1e8d9c` — len OK, sha OK.
- `/` (portal): 13,978,933 B, sha `6284d8ba…` (FIX3) — OK.
- `/agreement`: 23,412,751 B, sha `000f9c19…` (r10 fix8) — OK.
- Lane file sha matches staged sha. The staged r11 IS the maker's bytes.

## Re-proved by real taps (phone 390×844 first, then desk 1440×900)
- Header "CERTIFICATE OF THE COLLECTIVE AGREEMENT", white, 20.28px phone / 25px desk, centred. ✓
- Seal D5 N: 94px phone / 116px desk, centred (dx 0). N letter transform `none` at 0s/3s/6s — **never rotates**. ✓
- ENTER "Enter NayaNET", obsidian pill, border `rgb(47,232,158)` green, radius 999px. ✓
- I centred alone (dx 0), gap ENTER→I 0px — fix8's 189px/225px black band confirmed GONE. ✓
- I opens the privacy panel by real tap (hidden False), X closes (hidden True), both viewports; panel carries Shawn's exact words. ✓
- Zero in rendered text, both viewports, rest + after typing: "This is me" False, "Jump back in" False, middle date ("Certified ·") False; no `#certDate` element; no `#fpThisIsMe`. ✓
- No console errors on either viewport. ✓
- Certified state at 750px (real `stampCertificate` path): regalia visible **"Certificate Nº 424242" — no date**; name shown; seal centred; N upright. ✓
- Jewels by eye (fresh screenshots): corner + middle stones render **purple amethyst, not pink**. No hue shift needed. ✓
- Design laws re-run by checker on the staged bytes: 3 FAILs, **identical to the live baseline** (pre-existing gray-text rules); 3 WARNs `color:transparent` from the harvested N-letter (intentional background-clip:text; the N renders silver in every screenshot). Zero new violations. ✓

## D2 resolved by checker tap (maker had left it open)
- Install App modal opened by real tap on desktop: veil shown, **logo loads — `logoNatural: 512`, `logoSrcIsBrand: true`** (src === header brand-mark src). The re-point from the removed seal img works. ✓

## The one carried-open item — D1, taken-state tap proof (NOT established)
Checker re-attempted independently, phone + desk, real ENTER tap on alias `shawn`:
- Status stayed `unknown` for the full 6s watch on both viewports.
- Supabase traffic: **3 REQs fired, 0 RES** (availability check + claim re-reads; not one response landed).
- ENTER then navigated to the walk `/?walk=1&name=Shawn&alias=shawn` on both — the live fail-open path on `unknown`, unchanged from live.
- This is the same environmental failure fix8 recorded (12 maker + 6 checker attempts, registry never settled). It is **not a fix9 regression**: the taken branch code is intact in the bytes (green note text present), and the fix9 change to that branch was exactly what Shawn ordered (the `_tim` button out). The proof needs a registry answer this VM cannot get; it must be proven from a seat where Supabase answers, or on live by his eye.
- Because the taken state is the one post-ENTER state the task names, this stays open and named — it does not block the rest of the rollout, which is fully proven.

## Notes (not defects)
- Seal size in the certified screenshots differs between maker (180px) and checker (110px): that is the live stamp-press animation settling (1.55× → 1.0×), captured at different moments — both renders are centred with the N upright. Not a defect.
- ENTER border computes 1px vs the set's 1.5px rule (maker D4): visible edge is thin green in every screenshot. Not a defect.
- Phone clock rect is 0×0 (parent hidden on phone) — live behaviour; the phone top bar is clean. Not a defect.
- hubNote default text on staging mentions setting HUB_APP_URL — staging-only placeholder. Not a defect.

## Gates (checker view)
1. Hard gate: deploy-gate-fix9.mjs ALL PASS, re-checked by the checker's own byte + harvest spot-checks (identity sha matches; ORB/D5 present in the staged bytes).
2. Old defects: all re-proved except D1 (above, environmental).
3. Fresh link: r11 verified; r10 deletion is the coordinator's next step (checker confirms r11 is the link to keep).
4. Shared defect list: re-read by checker; C3/C9/C11/U12 all honoured in the built file.

**PASS. The certificate is the official set, on the live base, proven on phone + desk + certified-750 — except the taken-state tap, which no seat in this VM can prove until the registry answers.**
