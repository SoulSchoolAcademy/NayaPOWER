# MAKER REPORT — SETTINGS FIX22 (end-flow fix round, D8 / Gap C-7)
**Seat:** Settings reader maker · **Date:** 2026-12-02 · **Local only — no GitHub filing, no deploy, nothing live.**
**Build:** `settings-fix22.html` — 3,858,247 B, sha256 `59eb5cf3876ac54b7b439b17ce70ee58e4c6bacb6070fdc06aa7ad7630e507c4`
**Base:** `about-skills-settings-lane/settings/settings-fix21.html` — 3,845,080 B, sha256 `3ea74ed8898afb58e965b9ce2d31b43f3052a973dc92d90d26f5ed3ac1e66b2c` (copied by reference, never edited; fix22 = base + ONE appended seam, +13,167 B; strip-the-seam reproduces the base byte-for-byte — `build-fix22.cjs`, `build-fix22-results.json`).

---

## 1. AUDIT FIRST — what fix21 already reads (the packet's "ZERO Vault references" is stale)

The ENDFLOW packet's Settings verdict describes an older build. fix21 (fix19→fix20→fix21 lineage) already contains THREE appended seams; grep of fix21: `hub_smart_notes` ×6, `supabase` ×2.

**Already there before this round (NOT my work):**
- **fix19 bridge** (`seam-fix19-bridge.js`): read-only GET on `hub_smart_notes` (`author=eq.<alias>&source=eq.vault-citizen-save`, anon key scraped from the origin's `/identity.html` — no key baked in), filling the page's own answer store `naya_welcome_right_v1` **fill-only-empty** (a local answer always wins): per-field `country→nationality`, `city→city`, `language→language`, `gender`, `ethnicity`, `hobby→interests`, `skill1–5→skills` (+ side keys), `connect/cats/connectown→connect_with`, `industry` side key; by title: gift→`offers`, thing→`thing`, mission→`mission`, **"What do you want to use Naya for?"→`needs`**. Alias order there: `?alias=` → `naya.walk.v1` → `nayanet_alias`. Deliberate non-bridges, named in its header: age (vocabulary mismatch), love→love_about (SHARED QUESTIONS LAW), identity (seen only — no name control).
- **fix20 privacy seam**: PAGE PRIVACY board (localStorage `naya.pageprivacy.v1`) — a Settings-local feature, not Vault data.
- **fix21 align seam**: joins `F-hobby/F-brand/F-loveelse` into `interests` under the same fill discipline.
- Settings' own question set is exactly 14 keys (extracted from the build): nationality, city, language, gender, age, ethnicity, thing, interests, mission, skills, love_about, offers, needs, connect_with. **There is NO province control, NO package control, and NO name/identity control in fix21's anatomy**, and the `age` control's choices are exactly Young child / Teen / Adult / Grandma.

**Added this round (mine — the FX22 seam, `seam-fix22-vault-read.js`):** only the named fields that had no honest home above — province, age group, identity name/alias, package, and the location/use-for display — via the About FX23 read pattern (below). The fix19/20/21 seams are byte-untouched.

## 2. THE FX22 SEAM — pattern harvested from About FX23 (`about/seam-fix23.js`)

- **Alias resolution, FX23 order, system carriers only** (Shawn's acceptance sharpening, 2026-12-02 ~16:20 MST): (1) URL/hash param `alias`/`smart-name` — as carried by walk/Hub links; (2) `localStorage['nayanet_smart_alias']` — the key the identity claim itself sets; (3) `naya.walk.v1` store alias; (4) `naya.settings.v1` store alias. The seam records WHICH carrier resolved (`url-param` / `identity-claim-localstorage` / `naya.walk.v1-store` / `naya.settings.v1-store`) in its report. **Fully alias-generic — no citizen is named anywhere in the seam; no test-specific code paths.**
- **Read:** ONE GET through the Hub's shipped `window.NayaLiveFeedConfig` {url, key} (About seam's fallback values verbatim — fix21 carried NO `NayaLiveFeedConfig`, count 0, so this pattern is new to Settings): `GET <url>/rest/v1/hub_smart_notes?select=ib_id,title,nutshell,author&author=eq.<alias>`, apikey + Authorization headers. This replaces nothing in fix19/21 (they keep their `/identity.html` scrape path); it is the additional reader for the display fields.
- **Mapping:** `-F-<field>` rows win; labelled lines inside the composite summary rows are the fallback (summary-only walk lines); use-for is mapped **by title** ("What do you want to use Naya for?") — summary suffixes never trusted (field map C-2). `-F-package` is read if present.
- **Display:** a read-only board **"From Your Walkthrough"** on the Settings HOME view, cloned from the page's own FX20 privacy-board construction (`.ib-layer` board, `.sr-kicker` label, flex rows, inserted before `.sr-q-foot`, MutationObserver re-injection — the same pattern fix20 uses; no new section style invented). Rows are text-only (`textContent`); the board contains **no controls**, so nothing in it can be tapped into a save. Rows: Name · Smart Name · Location (country · province · city, absent parts omitted) · Age group (exactly as set — the `age` control is NOT written, per the vocabulary gap) · Language · Package · What you want to use Naya for. Any field with no Vault value shows **"Not set yet"** — never a fabricated default. 0 rows → nothing rendered, page stays as shipped.
- **Read/show ONLY:** the seam never writes the Vault and never writes the page's answer store. Its only localStorage write is its own diagnostic report key (`naya_settings_vault_read_fix22`), the same report-persistence pattern the fix21 seam uses. **No write-back built — the Settings→walk direction remains Shawn's open gate.**

## 3. PER-FIELD VERDICTS (harness-proven, §4)

| Field | Source in Vault | fix21 before | fix22 | wtset20261201x1 (43 rows) | wtfix1796158005 (49 rows) |
|---|---|---|---|---|---|
| Country | `-F-country` | filled → `nationality` (fix19) | displayed in Location | Canada — PASS | Canada — PASS |
| Province | `-F-province` | **no control exists** (named gap) | displayed as set | absent in Vault (walk answered country only) → omitted from Location, honestly — PASS | Ontario — PASS |
| City | `-F-city` | filled → `city` (fix19) | displayed in Location | absent in Vault → omitted, honestly — PASS | Toronto — PASS |
| Age group | `-F-age` | **not fillable** (walk group ≠ page's life-stage words) | displayed exactly as set; control untouched | 35–44 — PASS | Under 18 — PASS |
| Language | `-F-language` | filled → `language` (fix19) | displayed | English — PASS | English — PASS |
| Identity | `-F-identity` JSON | seen only (no name control) | Name + Smart Name displayed | WTSet Test / wtset20261201x1 — PASS | Wtfix Probe / wtfix1796158005 — PASS |
| Package | `-F-package` | no row exists for ANY citizen; no control | read if present; else honest unset | absent → "Not set yet" — PASS (honest) | absent → "Not set yet" — PASS (honest) |
| Use-for (D5) | summary row, title-mapped | filled → `needs` (fix19) | also displayed as set | "To build my world, share my photography, and meet people who love what I love." — PASS | "WT-FIX-FIX work" — PASS |

**Package remains a data-path FAIL by construction, not a reader fail:** the walk never writes `-F-package` (Gap A-7; a sibling seat is adding that row to the walk's save this round). The moment such a row exists, this seam displays it with no further change — the mapping is already in place and generic.

## 4. PROOF — Node harness (no live browser available to this seat)

`harness-fix22.cjs` extracts the seam **from the built fix22 HTML** (not from the source file) and runs it in a stubbed browser env against the REAL Vault rows in `evidence/wtset-rows.json` (43) and `evidence/wtfix-rows.json` (49), fetched read-only this session via `custom.supabase/bin/sb-api` (`GET /rest/v1/hub_smart_notes?author=eq.<alias>&select=ib_id,title,nutshell,author&order=ib_id`). Fetch is stubbed to serve the rows of whichever alias the seam itself resolves and to record every call.

Scenarios per citizen (alias NEVER handed to the seam — it arrives only through a simulated system carrier):
- **A — identity-claim carrier:** `localStorage['nayanet_smart_alias']` set (the key the walk's identity claim sets) → carrier reported `identity-claim-localstorage`.
- **B — walk/Hub link carrier:** `?alias=` in `location.search` → carrier reported `url-param`.
- **C — canonical store carrier:** `naya.walk.v1` alias field → carrier reported `naya.walk.v1-store`.
- **Negative:** no carrier present → stage `no-alias`, **zero** fetch calls.

Result: **111 PASS / 0 FAIL** (`harness-fix22-output.txt`) — per scenario: alias + carrier correct, stage `applied`, row count exact (43/49), exactly ONE fetch, GET-shaped (no method override), target `hub_smart_notes` for the resolved alias, every field in §3 matching the real rows, package display "Not set yet", and localStorage writes limited to the seam's own report key.

**Zero-write verification (grep, whole build):** write-method fetch count in `settings-fix22.html` = **0** (`method:'POST|PUT|PATCH|DELETE'` regex); in the FX22 seam span: POST/PUT/PATCH/DELETE tokens = 0, `method:` = 0; runtime harness confirms exactly one GET fetch per run and no answer-store writes. The pre-existing fix19/21 seams in the base are likewise GET-only (their `hub_smart_notes` URLs are `?author=eq.…&source=eq.…` reads).

**Discipline:** named span only (one appended `<script>` before the last `</body>`); strip test reproduces base byte-for-byte (`build-fix22-results.json`: stripEqualsBase true); `node --check` passes on the seam; sizes/sha recorded above and in `build-fix22-results.json`.

## 5. NOT PROVEN / OWED
- **Rendered display** of the FX22 board in a real browser (this seat has no live browser): the mapping + display model are harness-proven and the board uses the page's proven FX20 injection pattern, but a checker with a browser should confirm the board paints on the home view at 390px for a fresh citizen whose alias arrives via a real walk/Hub link or the identity-claim key — never hand-appended.
- **Package end-to-end** waits on the walk lane's `-F-package` save (sibling seat, this round) plus a fresh walk.
- The fix19 semantic caveat stands unchanged: `country→nationality` fills where the citizen *lives* into a question asking where they are *from* (fill-only-empty; the citizen's own answer always wins).
