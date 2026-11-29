# MAKER REPORT — Certificate lane, FIX3 (2026-11-29)

**NOT live-ready.** Independent checker + captain's eye walk still required.
Staged only. Nothing live. Nothing sent to Shawn.

## Staged build

| File | Size | sha256 |
|---|---|---|
| Certificate `identity-fix3.html` | 403,325 B | `1b0d84e25456e73a6c4de48447a074d6202c38966303f3ee9e791a1e85b2c3d0` |
| Portal `portal-fix3.html` | 13,978,933 B | `6284d8bac7b5454cb31d4848ba2361c57d30750d30de20f7b9805433e5dd8489` |
| `sw-base.js` (byte-identical re-embed) | 567 B | `abac2ab507fc162788d9bdcd60f895049222e125d1445a4870be71342625d6a3` |
| Agreement (KV, unchanged) | 22,941,242 B | `1e154f5a3a35c7070854fbac117a5cfd5031eb4b29b538d3346f1208788103e7` |
| Worker `worker-fix3.js` | 14,408,393 B | `c38804dcaf0e7c1635f36896bd79d96e988d77c3e8cf3533cf117b44a2659dde` |

- **Staged URLs:** Portal `https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev/` · Certificate `…/identity.html` · Agreement `…/agreement`
- **Branch:** `portal-frontpage-fix-20261125-r6` (base head `ae367648`, fix2 — re-verified size + sha before touching; all three base files matched)
- **Source of truth:** `element-family-vault/NayaNET-Element-Family-Locked-20261128.html` (436,400 B, sha `8a25720d…a4a8971`) — harvest only, no new icons, no redesigns
- **Deploy:** `cf-worker.py put-script b5e2a51b… portal-frontpage-fix-20261125-r6-staging worker-fix3.js` → HTTP 200; KV binding `WELCOME_ASSETS` (exactly one) re-verified
- **Byte verification:** `verify-fix3.mjs` **16/16 PASS** on live staged bytes (`evidence/verify-fix3c.txt`): staged == lane on `/`, `/identity.html`, `/sw.js`, `/agreement`; FIX3 markers present; fix2 keeps intact (staged Hub R23 + builder, family orb/factory JS, ENTER enter-btn + orb, `&cert=`, no Jump/INSTALL APP on identity)

## The defect, and the measured root cause

Shawn's screenshot: huge "Shawn" overlaps and covers the date/time digit tiles; bottom privacy line clipped ("private by d...t."). The brief's preliminary diagnosis (echo clearance ~3.7px; taken-state foot outgrows the card) was **wrong in mechanism**. Baseline measurement on fix2 staged bytes (`evidence/base-measure.json`): the head band's content (~345px at 1440×900, ~300px at 390×844) **exceeds its 1fr track**, and `.face-zone{min-height:0}` lets it spill down over the centre band — so the plaque covers the echo **and** the certified name alike (name∩plaque 19,859 sq px at 1440×900 taken, 14,541 at 390×844 taken, 6,260 certified). The foot then overflows the card and the frame-stone + corner crests sit on the privacy line.

## What fix3 changes (three passes in one round)

All changes are one appended FIX3 CSS block (last `<style>` in `<head>`) plus `fitCertEcho` JS; heading and name font untouched (open questions, see below). Build is deterministic from the verified base (`build-fix3.mjs`; `diff-identity-base-fix3.txt` 13,796 B / 139 lines, `diff-portal-base-fix3.txt` 1,119 B / 4 lines).

- **fix3:** seal steps to 72px whenever the Smart Link/Mail panels show (phone cure extended to desktop, composing + certified); head rhythm tightens in panels state; echo steps down under 900px heights; v2.11.1 desktop foot rhythm extended to the TAKEN state; phone panels foot compresses; 600–700px heights fit the grid instead of scrolling the face. Portal: the `body.fp-returning #thisIsMeLine{display:none!important}` rule deleted (fix2 checker defect 2).
- **fix3b (regression repair):** fix3's `@media (max-height: 900px)` echo rule sat in the last style block and beat the phone echo rule at equal specificity — phone echo measured 38.4px (base 52.65px). Scoped the echo step-down to desktop only (`min-width: 641px`), restored the phone echo, and compensated the phone head (seal 72→64, tighter head rhythm). Desktop composing foot tightened (ENTER 52, line padding 5/6, margins). 600–700 band: seal 40, echo 1.9rem, face padding 8/0. **Also fixed in fix3b:** the band's claim font was 1.05rem = 16.8px, below the §2.3 17px minimum — now 1.12rem.
- **fix3c (the button discovery):** the ENTER button measured 69px tall at every viewport, and `min-height` cuts (58→52→48→44→40) changed **nothing** — the driver is `.ab-content`'s 14px vertical padding + the 1.34rem title. At ≤800px heights the button steps down the way the seal does (`.ab-content` padding 14→8, button 69→57, title untouched at 1.34rem), plus desktop ≤800 margin/line cuts. This is what fixed 1440×800 available.

JS: `fitCertEcho(el)` shrinks a long typed name to one line (step down 2px to a 20px floor); certified painters clear the inline fit so it never leaks into the certified document.

## Proof — 24 runs, Playwright Chromium via localhost forwarder

`evidence/fix3c-measure.json` (+ `fix3c-*.png`). Six viewports × taken / available / certified / taken-long. **Name∩plaque = 0.0 and name∩tiles = 0.0 on all 24 runs.** Phone echo restored to 52.65px. Link/mail overflow False everywhere.

| Viewport / state | name∩plaque | pb→name | privacy inside card | stone | crests | face overflow |
|---|---|---|---|---|---|---|
| 390×844 taken | 0 | +19.8 | 84.4 | 0 | 0 | 0 |
| 390×844 available | 0 | +19.8 | 43.9 | 0 | 671.2* | 0 |
| 390×844 certified | 0 | +4.6 | — | 0 | 0 | 0 |
| 390×844 taken-long (`alexanderthegreat`, echo fit to 42.65px) | 0 | +29.6 | 84.4 | 0 | 0 | 0 |
| 1440×900 taken / available / certified / taken-long | 0 | +34.9 / +50.9 | 92.7 / 34 | 0 | 0 | 0 |
| 1440×800 taken | 0 | +39.6 | 74.2 | 0 | 0 | 0 |
| **1440×800 available** | **0** | **+39.6** | **27.8** | **0** | **0** | **0** |
| 1440×800 certified | 0 | +49.5 | — | 0 | 0 | 0 |
| 1868×900 all four | 0 | +34.9 / +50.9 | 92.7 / 34 | 0 | 0 | 0 |
| 390×700 taken / taken-long | 0 | +28.9 | 36.4 | 0 | 1190.2* | 0 |
| 390×700 certified | 0 | +6.2 | — | 0 | 0 | 0 |
| 390×700 available | 0 | +28.9 | **−2.1** | **484** | 2332 | 3 |
| 1440×750 taken | 0 | +15.2 | 49.2 | 0 | 0 | 0 |
| 1440×750 available | 0 | +15.2 | 2.8 | **592.5** | 0 | 0 |
| 1440×750 certified | 0 | +28.5 | — | 0 | 0 | 0 |

\* Crest numbers are rect-vs-ornament-box intersections: the privacy element's box is full card width with centred text, the corner crests are rotated boxes. The screenshots show the glyphs clear of the ornaments (`fix3c-390x844-available.png`, `fix3c-390x700-taken.png` — privacy reads whole). Judge by glyphs, not by these two numbers.

**Screenshots to look at first:** `evidence/fix3c-390x844-taken.png`, `fix3c-390x844-available.png`, `fix3c-390x844-certified.png`, then `fix3c-1440x900-taken.png`, `fix3c-1440x900-available.png`. The fix3c win: `fix3c-1440x800-available.png` — privacy reads whole ("…private by default." clear of the frame-stone). The remaining failure: `fix3c-390x700-available.png` — the stone sits on "private".

## Real claim end-to-end (certified state, not simulated)

`proof-claim-fix3.py`, `evidence/proof-claim-fix3.json`, `evidence/fix3c-cert-390-claimed.png`. Fresh alias **`fix3claim1` → cert Nº 000949**: ENTER redirected to `official-walkthrough-staging…/?walk=1&name=fix3claim1&alias=fix3claim1&cert=949`; back on the identity page, stored cert `000949`, certNo shown `000949`, regalia visible, hero name `fix3claim1`. **Real certified layout: name∩plaque 0, name∩tiles 0/0/0/0/0/0** (name y 285.6, plaque bottom 281 — 4.6px clearance). No page errors. Do NOT delete `fix3claim1` (000949). Other probe identities, typed but not claimed by this maker: `shawn`, `fix3probe1`, `alexanderthegreat`. Eye identities untouched: eyewalk1129 (000932), fix2b7a (933), fix2b7c (936), fix2chk1 (937).

## Portal returning view (fix2 checker defect 2 — fixed)

`measure-portal-returning.py`, `evidence/portal-returning-390.log`, `evidence/portal-returning-1440.log`, screenshots `fix3c-portal-{390x844,1440x900}-returning.png`. Seeded eyewalk1129 / 000932, reloaded: **scrollH == viewport at both sizes** (844/844, 900/900); greeting "Welcome back, eyewalk1129." visible; **"This is me — it's my name →" visible** (390: 91,427 208×28; 1440: 616,524 208×28); Jump visible; "Read the agreement ✦" visible → staged `/agreement`; **tap "This is me" lands on staged `/identity.html`** at both sizes. No page errors.

## Design-laws checker delta — zero new

`check-design-laws.py`: identity base 2 FAIL + 1 WARN → fix3c 2 FAIL + 1 WARN (identical, both pre-existing border-color GRAY flags). Portal base 82 FAIL + 5 WARN → fix3c 82 FAIL + 5 WARN (identical). Evidence: `evidence/design-laws-{base,fix3c}-{identity,portal}.txt`.

## What remains — numbered defects

1. **390×700 available — privacy line still covered (REAL, in the brief's must-list).** Privacy 2.1px past the card bottom; the frame-stone covers "private" in the last line and the corner crests touch the first line's ends; face overflow 3px. ~27px short of stone clearance. Law-compliant levers are exhausted: button padding (−12), line padding, margins, face padding (8→0) all applied; the card already fills viewport − 52px header − 50px footer exactly, so there is no chrome spacing left to take; and a grid shift head→foot is blocked by the echo — `0.95fr/auto/1.05fr` would still leave the privacy ~19px short of stone clearance while cutting the name clearance to ~2.7px. The remaining options are design decisions, not mine: shorten the available foot's copy, restore scrolling at ≤700px heights (the pre-fix3 fallback — against the brief's "no scrolling down"), or accept this viewport. **Needs a captain decision.**
2. **1440×750 available — same class (extra probe, NOT in the brief's must-list).** Privacy inside 2.8px but the stone covers its tail (592.5 sq px); ~22px short. Same decision as #1.
3. **Jump keeps the green go-border, not the family border (fix2 checker defect 1, captain decision).** Not changed — needs a ruling, not a hack.
4. **"Read the agreement" link is 14px vs §2.3 17px minimum (fix2 checker defect 6, captain decision).** Not changed — needs a ruling or a re-proportioned footer.
5. **Agreement file, out of lane (fix2 checker defects 5 + 7).** Footer "agreement" link at/below the fold edge (needs header/chrome restructure); cold-load first paint reads as broken for seconds on the 23 MB agreement with no loading state.
6. **Open questions — NOT decided, heading + font left as-is.** Certificate name font: Marcellus vs Newsreader (current `--serif` is Newsreader). Heading: "CERTIFICATE OF THE COLLECTIVE AGREEMENT" is the visible heading; "CERTIFICATE OF SMART IDENTITY" exists only as a comment.
7. **Portal in-page bridge stage ("Begin the visual story") kept.** The walk depends on it; judgement call for the parent / Shawn, not settled.

## How to reproduce

Build: `node build-fix3.mjs` (asserts base shas, writes `identity-fix3.html` + `portal-fix3.html`) → `node build-worker-fix3.mjs` (asserts lane shas) → `cf-worker.py put-script … portal-frontpage-fix-20261125-r6-staging worker-fix3.js --meta worker-meta.json` → `node verify-fix3.mjs` (16/16). Measure: `measure-fix3c.py` (Playwright Chromium via `~/workspace/project-intelligence/proof/pi-h1-evidence/h1-proxy-forwarder.py` on 127.0.0.1:18080, `--ignore-certificate-errors` — probe flag only; Supabase TLS fails in this VM without it, a seat artifact, not a page defect). Claim: `proof-claim-fix3.py`. Portal returning: `measure-portal-returning.py <w> <h>`.
