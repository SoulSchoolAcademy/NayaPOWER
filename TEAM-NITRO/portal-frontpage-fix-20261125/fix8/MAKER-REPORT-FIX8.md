# MAKER REPORT — CERTIFICATE FIX8 + AGREEMENT PHONE-FRAME

Date: 2026-11-29. Shawn's voice-call order ~16:58 MST. Staged only. Nothing live, nothing to Shawn.
Work dir: `~/workspace/team-nitro/portal-frontpage-fix-20261125/fix8/`

## Staged link

**`https://portal-frontpage-fix-20261125-r10-staging.nayapower.workers.dev/`**
- `/identity.html` — Certificate fix8
- `/agreement` — Agreement with phone frame (mobile)
- `/` — Portal (FIX3, unchanged)

## Bytes + sha256 (staged == lane, verified)

| Route | Bytes | sha256 |
|---|---|---|
| `/identity.html` (fix8) | 612,478 | `289931a62e6ce2748cb6fb8aad9868ddcb0fe570e3feaeb8b6cfc38f77f92fe3` |
| `/agreement` (fix8) | 23,412,751 | `000f9c1951f9d44dcc6f50047d8eb51189399394c42ab55bdd21811f250d9b5a` |
| `/` portal (FIX3, unchanged) | 13,978,933 | `6284d8bac7b5454cb31d4848ba2361c57d30750d30de20f7b9805433e5dd8489` |
| `/sw.js` (unchanged) | 567 | `abac2ab507fc162788d9bdcd60f895049222e125d1445a4870be71342625d6a3` |

Bases (both re-fetched + sha-verified before any change):
- Identity: staged r7 `/identity.html`, 613,267 B, sha `630b667bbc28880322af9bc7cc8ec8e3df2dc3badeff6a6a8c472796a0f46907`
- Agreement: live r9 `https://nayanet.app/agreement`, 23,410,606 B, sha `4b42ae69fe5e895a5d932607661ce4d786e4ef490f467c48af7e1d385451b2d9`
- Branch: `portal-frontpage-fix-20261125` (commit: TBD — see §7)

## 1. CERTIFICATE — the "This is me" button is gone altogether

Shawn's order: there is NO "Jump back in" and NO "This is me, my name" on the certificate page at all. If jump-back-in belongs anywhere, it belongs on the login page, not the certificate.

What was removed (taken branch of `onClaimResult` only — 4 known changes, exact-reconstruction assert proves undoing them reproduces the fix7 base byte-for-byte):
1. The whole `_tim` button block: element, id `fpThisIsMe`, class `fp-this-is-me`, text `This is me — it's my name →`, and its click handler (localStorage `nayanet_smart_name` / `nayanet_smart_alias` + `walkthroughEntryUrl` routing) — plus the `<br>` that only spaced the button.
2. The WHOLE-SYSTEM CONNECTION comment describing the button (replaced by a CERT-FIX8 note recording the removal).
3. The button's mention in the `scrollIntoView` comment (the scroll call itself STAYS — it serves the green note).
4. The CSS comment above `#hubNote.fp-taken-green` naming the button as "the way back in" (the green-note rule STAYS).

Byte grep on the staged identity (build + staged verifier + probe):
`"This is me"` **0** · `"This-is-me"` **0** · `fpThisIsMe` **0** · `_tim` **0** · `"Jump back in"` **0** · `"my name"` **0**.

What stays: the green taken message ("That alias is already claimed on another device. Pick a different alias to continue."), `setAliasState('taken')`, `_unclaim()`, the `scrollIntoView({block:'nearest'})` call, and the **"Try again" retry button** in the unconfirmed branch (same `.fp-this-is-me` class — the class CSS is kept for it). `walkthroughEntryUrl` / `rawName` / `prettyName` are kept (still used by the created-alias path). Portal is UNTOUCHED — it still carries its own "Jump back in" / "This is me" strings, as the login page should.

Delta: 613,267 B → 612,478 B (−789 B).

## 2. CERTIFICATE SIZE — preserved, not changed

Full-size on desktop/laptop, collapsed on mobile — no CSS change to identity at all, so the sizing behaviour is preserved byte-for-byte. Probe re-proved the geometry against the r7 baseline (see §5).

## 3. AGREEMENT — phone frame around the edge (mobile only)

Shawn's order: the agreement is optimized for the mobile phone, so put the PHONE around the edge.

Construction (harvested, not invented — the certificate's phone slab: obsidian bezel, thin chrome rim, 28px radius, one light top-left):
- `.phone-frame` — fixed overlay, `pointer-events:none` (can never eat a tap or break the video/deck flow), 6px board-black `#050607` bezel, 1.5px chrome inner rim + top light, 28px radius, `z-index:46` (above the royal frame's 40 and the footer's 45).
- `::before` — 5px camera lens, centred in the top bezel band (clear of the winged N emblem, which now starts below the bezel).
- `::after` — 120×4px white home-indicator pill, centred in the bottom bezel band (clear of the footer, which ends 8px above the edge).
- Mobile only (`@media(max-width:640px)`). Desktop: the frame div exists but `display:none` and no rule applies — desktop behaves identically. No JS change anywhere in the agreement.

The royal frame stays WHOLE inside the phone — nothing sliced, nothing overlapped: on mobile the royal frame shifts inward by the bezel width (`.royal-frame{inset:6px}`) and the stage + footer margins grow to match (22px = 6 bezel + 16 royal band). The mobile stage loses 6px height + 12px width against the ~13px cover slack r9 proved; the probe re-proves the fit (see §5).

Delta: 23,410,606 B → 23,412,751 B (+2,145 B — the div + one CSS block; undoing those 2 changes reproduces the live r9 base byte-for-byte).

## 4. BUILD / GATE / STAGE — all green

- **Build** `build-fix8.mjs`: **65/65 PASS, 0 FAIL** (`evidence/build-fix8.log`). Includes the exact-reconstruction asserts (identity: undoing the 4 known changes reproduces fix7; agreement: undoing the 2 known changes reproduces live r9), vm.Script compile of both identity inline scripts, and all KEEP asserts (no clock/date/time, D1 line, fix7 aura, ENTER green, certificate standard).
- **Deploy gate** `deploy-gate-fix8.mjs`: **ALL PASS** (`evidence/deploy-gate-fix8.log`). Family fingerprint 436,400 B sha `8a25720d…` ✓; OFFICIAL N sha `9da7396c…` + bytes in identity ✓; breatheGlow byte-identical to Vault, exactly once ✓; hub-aura harvest diff empty outside the allowlist ✓; all six zero-hit markers ✓; retry + green message intact ✓; phone-frame markers ✓; portal FIX3 sha ✓.
- **Design laws** `check-design-laws.py`: identity **2 FAIL / 1 WARN — identical to the fix7 base** (lines 258, 880, 1404→1405 — the WARN line shifts by one because the CSS comment removal took a line; pre-existing only, zero new). Agreement **27 violations — identical to live r9** (same lines, same messages; only the filename differs). Zero new violations anywhere.
- **KV PUT** new key `agreement-v26-r10.html`: HTTP 200, read-back **MATCH** (23,412,751 B, sha `000f9c19…`). The r9 key is untouched.
- **Worker** `portal-frontpage-fix-20261125-r10-staging`: PUT HTTP 200 (deployment `4e029b63…`), workers.dev route enabled, KV binding `WELCOME_ASSETS` verified present. Worker file 14,617,017 B, sha `7594e0c4…`.
- **Staged verifier** `verify-fix8.mjs`: **23/23 PASS** (`evidence/verify-fix8-staged.txt`) — all four routes == lane bytes + all fix8 markers on the staged bytes.
- **Gate 3**: fresh link (r10); the old r9 worker was DELETED after r10 verified (HTTP 200, `evidence/delete-r9-worker.log`) — old link now **404, body "error code: 1042", 17 B**.

## 5. PROBE — real taps, phone first (Chromium via forwarder, fresh profiles)

Probe: `probe-fix8.py` + `probe-taken-retry.py`, full numbers in `evidence/probe-fix8.json` + `evidence/probe-taken-retry.json`, logs `evidence/probe-fix8.log` + `evidence/probe-taken-retry.log`, screenshots `evidence/fix8-*.png` + `evidence/fix7-*.png` (r7 baseline).

### Certificate — sizing preserved vs the r7 baseline (identical geometry)

| Check | Phone 390×844 | Desk 1440×900 |
|---|---|---|
| Rest proCard / plaque | 390×758 @ y50 — r10 == r7 exactly | 430×820 @ x505 y64, radius 28px — r10 == r7 exactly |
| Rest Enter height | 69 — both builds | 69 — both builds |
| Privacy panel (I tap) | opens, D1 line present, X closes | same |
| Broken images | [] | [] |

### Certificate — the button is gone in every state the probe could reach

After Enter (6 attempts total across both probes, both widths): the registry lookup hit the "connection dropped" (unconfirmed) branch **every time — the r7 baseline hit it too**, so it is the probe path (a forwarder flake window), not the fix8 change. In the unconfirmed state on r10, both widths: `#fpThisIsMe` **null**; "This is me" **0 in rendered text AND 0 in full HTML**; "Jump back in" **0 in both**; the "Try again →" retry button renders and its tap re-runs the claim (try2 shows the identical unconfirmed note — the retry handler is alive). Geometry in that state: seal **+13 phone / +19 desk** inside the plaque (r7 identical), face scrollTop 0, scrollH == clientH (756 phone, 818 desk).

**Taken-state tap: NOT established in this window** — the registry never answered, so no taken state was reached to tap. The byte-level proof stands for all states: the button-creation code is gone from the staged bytes, so the button cannot be created in the taken state either. Control: the r7 staged bytes DO contain "This is me" (`thisIsMeHTML=True`) while r10 has 0 — the removal is exactly the difference. The checker should re-probe the taken state when the registry path answers. (Note: the fix7 taken-state numbers — Enter 69→69, seal +17/+33, I gap 15px — were measured on bytes that included the button; with the button + its `<br>` removed the taken stack is shorter, so fit can only improve.)

Transient note: desk Enter measured 52 in the 'checking…' transient on r10 vs 67 on r7 at a different instant of the same async flow — rest-state Enter is 69 on both builds; the transient numbers are timing, not layout (no CSS and no Enter code was touched).

### Agreement — phone frame proven, fit kept

| Check | Phone 390×844 | Desk 1440×900 |
|---|---|---|
| Phone frame | display:block, 6px border rgb(5,6,7), radius 28px, pointer-events:none | display:none |
| Camera lens / home pill | ::before 5×5, ::after 120×4, both shown | — (hidden with the frame) |
| Royal frame | x=6, y=6 — shifted in whole | x=0, y=0 — unshifted |
| Stage | x=22, y=22, 346×759, margin-top 22px | 64px margins, unchanged |
| Fits, no scroll | scrollH 844 == innerH 844 | scrollH 900 == innerH 900 |
| Video | 308×173, ratio 1.778 (16:9) | 777×437, ratio 1.778 |
| LET'S GO bottom | 730, in viewport | 698, in viewport |
| Footer 'agreement' bottom | 830, in viewport | 886, in viewport |
| LET'S GO tap | → screen-slide, still 844/844 | → screen-slide, still 900/900 |

Seen with my own eyes in `fix8-phone-agreement-cover.png`: the phone bezel with rounded corners, camera dot at top centre and home pill at bottom centre around the edge; the royal frame whole inside it; the ticker mid-scroll; video, player, LET'S GO and the footer all inside the frame.

## 6. CARRIED, NOT FIXED IN THIS ROUND

(a) The 189px phone / 225px desk black band between Enter and the I (fix7) — measured and reported only; captain-eye decision.
(b) Fresh-alias live claim end-to-end still UNPROVEN — named, never claimed.
(c) Name renders in Newsreader, not Marcellus — open font question.
(d) Portal "Read the agreement" link is 14px, not 17px per law (pre-existing FIX3 bytes, untouched).
(e) One console 404 on identity cold load (single unidentified resource; page renders fully, zero broken images) — open observation, pre-existing.
(f) The phone frame's 28px rounded corners cover the outer tip of the royal frame's corner motifs on mobile (a few px at the very corner). Named, not hidden: the bezel curve necessarily overlaps the square gothic corner art. The corner motifs remain ~90% visible.
(g) In-player audio is not provable from headless Chromium (player state only — iframe + playing class + advancing clock + ON AIR, as in r9). Shawn's tap on a real device is the final proof on audio.
(h) The iconic N is NOT finalized (r9 §0) — the seal shipping here is the interim OFFICAL_N.png; no icon/N work is called settled in this round.
(i) **Taken-state tap proof is outstanding** — the registry lookup never answered through the forwarder in this window (6 attempts, r7 baseline included), so the taken state was never reached to tap. Byte-level proof (creation code gone) + fresh/unconfirmed-state tap proof stand; the checker should re-probe the taken state when the registry path answers.
(j) The other items from Shawn's same voice call (portal bottom bar / black balls / spinning N, Hub feed drop-down, Change cover → library, 28 day×time covers, date/time blocks in day colours) are NOT this round — they are separate lanes, not touched here. (Confirmed in the call record filed to MEMORY.md while this round was running.)

## 7. COMMIT / BRANCH

- Branch: `portal-frontpage-fix-20261125`
- Commit: TBD
- Staged: `https://portal-frontpage-fix-20261125-r10-staging.nayapower.workers.dev/`
- Old r9 worker: TBD (deletion receipt)

## 8. FILES (this round, all under `fix8/`)

- `identity.html`, `identity-base.html` (staged r7 refetch), `portal.html` (FIX3, byte-identical), `sw.js`
- `agreement-fix8.html`, `agreement-base.html` (live r9 fetch)
- `build-fix8.mjs`, `build-worker-fix8.mjs`, `verify-fix8.mjs`, `deploy-gate-fix8.mjs`, `kv-put-fix8.py`, `probe-fix8.py`, `commit-fix8.mjs`
- `worker-consolidated.js`, `worker-meta.json`
- `MAKER-REPORT-FIX8.md` (this file)
- `evidence/` — build/gate/KV/worker/verify logs, design-laws outputs, probe JSON + log + screenshots
