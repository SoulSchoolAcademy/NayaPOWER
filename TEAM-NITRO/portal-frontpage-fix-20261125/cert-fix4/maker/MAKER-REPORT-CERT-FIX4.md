# MAKER REPORT — CERT-FIX4 (Certificate, staged only)

**Staged URL:** https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev/identity.html
**Branch:** `portal-frontpage-fix-20261125-r6` (SoulSchoolAcademy/NayaPOWER), parent HEAD `c8099083` (FIX3)
**Identity (lane):** 357,972 B, sha256 `d1671868f668312b82e277585fe794b6dae68c331929d5eca699cbca3460e84e` (FIX3 base was 403,325 B — shrink is the removed 50KB seal jpeg + date code, minus FIX4 additions)
**Worker (staged):** `worker-consolidated.js` 14,362,659 B, sha256 `61dd392dc0a9b5327e7075fcc23066ac17c14a739299110c9cbce3568e9160de`
**Portal (untouched):** 13,978,933 B, sha256 `6284d8bac7b5454cb31d4848ba2361c57d30750d30de20f7b9805433e5dd8489` (== FIX3)
**Agreement (untouched):** 22,941,242 B, sha256 `1e154f5a3a35c7070854fbac117a5cfd5031eb4b29b538d3346f1208788103e7` (== FIX3, KV key `agreement-v25-r6f.html` NOT re-PUT)
**Base:** FIX3 staged bytes (403,325 B, sha `1b0d84e2…`), NOT the brief's stale cert-fix1 base (305,033 B). The brief's "last known commit ae367648" was the fix2 parent; HEAD was `c8099083` (FIX3).
**Nothing live, nothing to Shawn.** Staged only.

## What changed — Shawn's eye, items 1–8

1. **Date/time GONE from the body.** `#certLiveDate` HTML (weekday + date line + 6 digit tiles), its CSS block, and `paintLiveDate`/`DAY_COLORS`/`DIGIT_COLORS` JS + the `paintLiveDate()` call are removed. 0 occurrences of `certLiveDate`/`paintLiveDate`/`dtile`/`liveDay` in the staged bytes (verify PASS). No other date was added. The chrome clock (`.sys-clock`, top-right) is kept — it does not overlap the name (desk screenshot: clock at top-right, name centred below, clear).
2. **Heading WHITE + BIGGER.** `.cert-title`: Marcellus, 25px, `#ffffff`, letter-spacing 0.10em, layered text-shadow, centred. Measured: phone 352×68 at (19,231) cx 195 (exact centre); desk 636×34 at (402,260) cx 720. Renders white in both screenshots (probe fonts were blocked by the proxy TLS, so Marcellus fell back to Georgia/serif in the probe — on a real device the Marcellus webfont loads; the 25px/white/centred measurements are real).
3. **Real spinning N.** The flat purple crystal jpeg (50KB base64) + `.seal-star` are gone. The seal is the harvested family orb (`data-orb="n"`, 12 children: checkered rim, marble core, twin-comet flow, glyph `N`), reusing the file's own embedded vault orb (declaration-identical to the vault's locked aluminium set) — connect, don't create. Ring CCW 120s + marble CW 110s kept; flow + inner current slowed to 60s; flow recolored white → royal purple #8e24aa ramp (brightening to lavender into the white light heads, which stay white as light); underglow purple. **Deviation, brief-directed:** the vault's flow is white at 18s; Shawn's newer word (2026-11-29 + MEMORY 2026-11-29 00:09 "purple underglow and flow") demands purple flow, slow 60s+. The twin-comet structure is untouched; only colour + pace are overridden in the FIX4 block. **Seal size mirror (found + fixed in this round):** `--s` first lived inline (`--s:116px`), which beat every media/state rule — the phone orb rendered 116px inside its 72px seal. Fixed: `--s` lives only in FIX4 CSS, mirroring every container step rule-for-rule in the same order (116 base; 102 at max-height 820; 72 at max-width 640; 72 panels; 88 taken; 102 at min-width 641 + max-height 900; 64 panels at max-width 640; 56 panels at max-height 800). Re-proved by render: phone rest 72/72, phone typing 64/64, desk rest (900h) 102/102, desk typing 72/72 — orb == container in all four states.
4. **ONE input style.** Alias input, SMART LINK, SECURE SMART MAIL ID, ENTER: same column, same width (phone 352, desk 460, all cx-centred), same 12px radius, same rhythm. ENTER is a family obsidian pill with a GREEN edge (deep emerald `#07925f`, measured `rgb(7,146,95)`), icon orb on the left, white ENTER text. Geometry is one style; the per-line deep-colour accents from the base are kept (link blue, mail gold) — one deep colour per object, per the laws.
5. **Bottom = just an "I".** The three bottom paragraphs (claim / benefit / privacy) are removed from the markup (0 occurrences). Bottom centre: 48px family orb + 44px pearl "i" button (`#certInfoBtn`, Marcellus italic "i", white rim, black centre, never a coloured iris), gap 16px, centred (phone cx 195, desk cx 720). Tapping opens the privacy text IN FRAME — full-screen inside the page (`position:fixed; inset:0`, 390×844 phone / 1440×900 desk, measured), exact text: "Your alias is your Smart Link, your Smart Mail, and your identity in NayaNET. It's private by default, shared only by your consent. We don't sell your data, we don't read your messages, we don't listen to your calls, and we don't keep your data. This is a truly private, secure collective intelligence network." Centred family X close below returns to the certificate (probe: opens, closes, `hidden` back to true). No "we never share your name" anywhere.
6. **Bottom family icon.** The 48px family N orb sits on the same line as the I, centred, harmonious — one icon, not cluttered.
7. **Name "Shawn" has full room.** Typing "Shawn": echo visible, whole, centred (phone 352×52 at (19,301) cx 195; desk 920×64 at (260,340) cx 720), no overlap with date (gone), jewels, or frame. "already claimed" stays registry-driven: `setAliasState('taken', …)` from the Supabase lookup only — verified in staged bytes, nothing faked. In the probe Supabase was unreachable through the forwarder (ERR_CERT_AUTHORITY_INVALID, probe-environment TLS), so the lookup could not complete and no status showed — correct behaviour (nothing claimed without the registry); certified/taken rendering is proven in bytes only, not by render, and is stated as such.
8. **No unasked changes.** Portal, Walkthrough, Hub, frame, corner jewels, footer untouched (portal + agreement byte-identical to FIX3, shas above).

## Judgment call (named, not silent)

**Regalia kept:** Certificate Nº + Certified date (hidden until certified) stays. It is the certificate standard from CERT-FIX1 keepers, not the live body date box the brief removed. The brief's item 1 target is the centre live date/time box.

## Proof

- `verify-certfix4.mjs`: **18/18 PASS** on the staged worker (staged == lane on `/`, `/identity.html`, `/agreement`, `/sw.js` + all 1–8 assertions). Log: `evidence/certfix4-verify-staged.txt`.
- `probe-certfix4.py` (Playwright Chromium 1255 via the localhost forwarder): real renders at 390×844 and 1440×900, rest + typing "Shawn" + privacy open/close. Log: `evidence/cf4-probe-log.json`; screenshots: `evidence/cf4-{phone,desk}-{rest,typing,privacy}.png`. Checked by eye: no body date/time; heading white/bigger/centred; N orb centred with rim + N; one aligned input column; green ENTER; I opens exact privacy text in frame and X closes back; "Shawn" whole and unclipped.
- `check-design-laws.py`: **2 FAIL / 1 WARN — identical to the FIX3 base** (same two lines: `.top-system-bar .naya-btn` rgba border; `.activate-btn.dim` rgba(160,107,255,0.52) border — the old rule; the FIX4 `.activate-btn.dim { border-color: #07925f }` override wins in the cascade, and the probe measures the rendered ENTER border as green `rgb(7,146,95)`; WARN is pre-existing `color:transparent`). **Zero new violations.**
- Probe-environment limits, stated honestly: Google Fonts + Supabase both fail through the forwarder with `ERR_CERT_AUTHORITY_INVALID` (plus one 404, favicon — pre-existing). So the probe renders Marcellus in fallback serif and cannot prove the certified/taken states by render. Spin equality (equal spin both sides) is proven structurally (harvested orb, 12 children, ring + flow present) and by the 60s durations in bytes — a still screenshot cannot show spin; Shawn's eye on the live page is the final gate for motion.
- Build: `build-certfix4.mjs` all asserts PASS (identity 357,972 B, sha `d1671868…`); `build-worker-certfix4.mjs` (worker 14,362,659 B, sha `61dd392d…`); inline scripts compile (vm.Script).

## Deliberately NOT changed

Portal, agreement, Walkthrough, Hub, frame, corner jewels, footer, chrome clock, name font (Newsreader echo untouched — Marcellus decision still owed to Shawn), walkthrough handoff, manifest link, "already claimed" registry logic.

## Known law items left in (with the law cited)

- §2.2 (no gray text): the two pre-existing checker FAILs above, carried from FIX3 — the `.activate-btn.dim` line is superseded in the cascade by the green FIX4 override (proven green by render), the `.naya-btn` line is pre-existing chrome.
- Purple flow at 60s vs the vault's white 18s flow: brief-directed deviation (Shawn's newer word, 2026-11-29); structure harvested byte-verbatim, only colour + pace overridden.
- Regalia certified-date retained (judgment call above).

## Time

The round's one-hour max was already overrun when this session resumed (per the handoff); the remaining work — deploy, verify, probe, the seal-size mirror fix, re-deploy, re-probe, commit — was completed in this session and is stated plainly here rather than hidden.

---

# ADDITION — Official assets verbatim (2026-11-29, Shawn's word)

This addition overrides the "harvest the N from the family file" part of the brief for these two elements only; everything else in CERT-FIX4 stands. Second commit on the same branch (parent `f0f83836`).

**Staged URL:** https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev/identity.html (same)
**Identity (lane):** 731,443 B, sha256 `f55090c6d5c85435e7856a4c402a16ce77594b4a95fe7b2bbe9f30c65d8c08a8`
**Worker (staged):** `worker-consolidated.js` 14,736,123 B, sha256 `0f500c4ad028ddcdbe6fab17255a9fa740201d5bb7dbca313e1c7d048f4fcc3c`
**Portal / agreement:** unchanged, byte-identical to FIX3 (`6284d8ba…` / `1e154f5a…`).

## 1 — OFFICIAL N (top seal)

- **Source:** `~/workspace/user/media_library/image/OFFICAL_N.png` (spelled OFFICAL, one F — copied exactly). 186,816 B, sha256 `9da7396c8eea2fd08e5b9a4014b1ee2d9acef2b1e4d4fecde47ae3200bb8c0bd`, 393×306 PNG — **verified before use, matches the brief**.
- Black marble ball, purple veining, brushed silver N centred, checkered ring around the edge — confirmed by eye.
- **Embedded byte-for-byte** as a data URI (`#certSealImg`). Not redrawn, not recoloured, file untouched. It replaces the harvested family orb in the seal (the FIX4 purple-flow overrides and the `--s` mirror are removed as dead — the purple now lives in the official image itself).
- **Whole, centred, spinning:** the ball's ring measures ~211 px of the 393-wide frame, centre (195,153) vs frame centre (196.5,153) — centred within 1.5 px. The img is scaled to 178.8% of the seal box so the ball renders whole at ~96% of the box; the seal box is the circular window (`border-radius: 50%; overflow: hidden`), so only the ball shows while it spins. The seal box sizes (116/102/72/64/56) are the file's own rules, untouched — the img scales with its box.
- **Spin:** the whole object, `seal-spin 120s linear infinite` (laws 60–180s ambient). Proven live by render: the computed transform changes over 3 s (`spinning: true` at both widths); the screenshots catch the N mid-rotation. `prefers-reduced-motion` disables it.
- Measured: seal img natural 393×306, complete; animation `seal-spin`, 120 s; img centred on the seal (cx 195 phone, 720 desk).

## 2 — NAYA EMBLEM (bottom, beside the I)

- **Source:** `~/workspace/user/media_library/image/NAYA_ICON.png`. 2,654,505 B, sha256 `1e3deb55ae00552a2cbe26baaa610e04dc91812b6bc68c3532a061be020c8bf4`, 1800×2000 PNG — **verified before use, matches the brief**.
- Purple diamond jewel in a silver winged crown frame — confirmed by eye.
- **Stated plainly:** the 2.6 MB original is NOT embedded whole — that would have bloated the staged file by ~3.5 MB base64. A cleanly scaled copy (256×284, LANCZOS, `naya-icon-256.png` in the lane, 94,786 B, sha256 `33df69a5c61586f1c263b92848040ccc797c6bf4c072ecd191265ad5289d1262`) is embedded as a data URI. The original stays the source, sha-verified at build time, never redrawn. Displayed 43×48 beside the I button, centred in the row. It replaces the foot-row family orb.

## 3 — I-BUTTON HEADLINE

The in-frame privacy panel now opens with the headline first, Marcellus 25 px white layered, centred: "Claim your smart name — one person, one route, forever." — then the privacy text already briefed. No "we never share your name". Measured: the panel's text starts with the headline at both widths; X closes back to the certificate.

## Proof (addition)

- `verify-certfix4.mjs`: **20/20 PASS** on staged (staged == lane on all four routes + all 1–8 assertions + the three addition assertions). Log: `evidence/certfix4-verify-staged.txt`.
- `probe-certfix4.py`: real Chromium renders 390×844 + 1440×900, rest + typing + privacy open/close, checked by eye (screenshots overwritten in `evidence/`): OFFICIAL N whole and centred with the ring visible, spinning; emblem beside the I; headline first in the panel; name Shawn whole; ENTER green.
- `check-design-laws.py`: **2 FAIL / 1 WARN — identical to the FIX3 base** (pre-existing lines only). Zero new violations. Log: `evidence/design-laws-cf4add-identity.txt`.
- Build: `build-certfix4.mjs` 29 PASS / 0 FAIL.
- Probe limits unchanged: Google Fonts + Supabase fail through the forwarder (`ERR_CERT_AUTHORITY_INVALID`), so Marcellus renders in fallback serif in the probe and certified/taken states are proven in bytes only.
