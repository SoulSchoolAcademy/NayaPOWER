# MAKER REPORT — ABOUT/SKILLS READERS, end-flow fix round (2026-12-02)

**Outputs (local only — no filing, no deploy):**
- [about-fix32.html](sandbox://workspace/team-nitro/walkthrough-endflow-fix-20261202/readers/about-fix32.html) — 326,578 B, sha256 `506ecf8fe1d205ed068931dfbf1bde716f71010fe6e03b475c13308c42c88ce2`, from `about-fix31.html` (326,184 B, sha `b60b8cfa…`)
- [skills-fix28.html](sandbox://workspace/team-nitro/walkthrough-endflow-fix-20261202/readers/skills-fix28.html) — 327,241 B, sha256 `66b04d21c0bcbd7aeb2f86ffe75fc07de94f327cfa6431f27222aa9eefb3ea57`, from `skills-fix27.html` (326,735 B, sha `47605b3e…`)

**Discipline:** 12 named span replacements only (5 About, 7 Skills; listed in `scratch/edits.json`). Strip test: reversing the spans reproduces each base **byte-for-byte** (verified). `node --check`: all 6 script blocks in each output pass, 0 failures. Harness: `scratch/harness.cjs` extracts each page's **actual** seam script (the block defining `window.__fx23Report`) and its **actual** deck script (`STATIONS`/`CHAPTERS` + real `applyCitizen`), runs them in a vm against **real Vault rows** fetched read-only via `sb-api` (`wtset20261201x1` 43 rows, `wtfix1796158005` 49 rows; snapshots in `scratch/rows-*.json`, full output in `scratch/harness-output.txt`, structured results in `scratch/harness-results.json`). Nothing was written to the Vault.

## AUDIT FIRST — the field map was written against fix25; fix31/fix27 had already moved
Both current bases already carry the **full FX23 bridge seam** (not the fix25-era narrow readers):
- **About fix31** already: parses `-F-music` + composite `Favorite music`/`Example artists` labels into the Favourites line (fix31), and maps `-F-sport`/`-F-team` → named `sport-team` → Identity board line "Sport · Team" (fix29).
- **Skills fix27** already: carries the full bridge (fix26 — all nine stations fed from the Vault map, standalone) and the split-lines Connect station with connectown/cats (fix27); its `resolveAlias` already checks `nayanet_smart_alias` in About's order.
So several brief items were **verification + gap-closing**, not greenfield builds. The real remaining gaps, proven by the harness on the bases, are what the spans below close.

## Per-fix verdicts

### 1. D2 sport/team — PASS (closed the composite hole; `-F-` path was already rendering)
- Before: `-F-` rows mapped and rendered (Identity line `Sport · Team => Soccer · Toronto FC` / `Football · Toronto FC` for the two citizens), **but** the sport composite summary was parsed by no case in the summary loop — harness `compositeOnly` run (all `-F-` rows stripped, summary-only walk lineage): `named.sport-team = undefined`.
- Fix (both seams, one span each): summary case `what is your favourite sport — and your team?` → `parseLines(v, Flow)`, using the existing `sport`/`team` labels.
- After: `compositeOnly named.sport-team = "Soccer · Toronto FC"` on both pages; full-row runs unchanged (`Soccer · Toronto FC`, `Football · Toronto FC`, rendered on About's Identity board).

### 2. D3 music/artists — PASS
- Music: About already landed it via `-F-music` (before: Favourites `Apple · Pop, Rock · Travel · Coffee and hiking.`). Skills seam did **not** (before: `Apple · Travel · Coffee and hiking.` — music dropped from the shared mapping). Fix: ported About's exact LABEL_FIELD lines (`favorite music — pick all you love` → music, `example artists` → artists) + About's exact favourites join `[brand, music, artists, hobby, loveelse]` into the Skills seam. After: Skills favourites identical to About's for both citizens.
- Artists: **no `-F-artists` row exists for either citizen, and no real composite carries an artists line** — the composite is the only possible source, exactly as the brief suspected. About's label (`example artists`) + parse already handled it; proven with a synthetic composite line appended to the real wtset favourites summary: after (and before, on About) Favourites gains `SYNTH-Artist-One` in the correct position. Skills now parses it identically (after: `Apple · Pop, Rock · SYNTH-Artist-One · Travel · Coffee and hiking.`; before: absent). Also widened the favourites parse trigger in both seams from `favorite brand|favorite hobby` to include `favorite music|example artists`, so a music/artists-only composite is no longer skipped.

### 3. D4 connectown/cats — PASS
- Skills station was already landed in fix27 (harness before: Connect station = `People like me\nPeople who love photography and travel.\nMusic`; wtfix: `Builders\nWT-FIX-connectown-FIX\nMusic` — unchanged after, no regression).
- About seam gap: it parsed the `connectown` label but never emitted named `connectown`/`cats`, and had no cats composite label. Fix (About): added Skills' exact lines `if (F.connectown) setNamed('connectown', …); if (F.cats) setNamed('cats', …);` and (both seams) the composite label `categories — pick from the dropdown, again and again` → `cats`. After: About `named.connectown = "People who love photography and travel."`, `named.cats = "Music"` (wtfix: `WT-FIX-connectown-FIX` / `Music`) — these ride the shared `naya.settings.v1` store About writes. Isolated composite test (`scratch/connect-composite-test.cjs`, `-F-connectown`/`-F-cats` removed, labelled lines put in the connect summary): `named.connectown = "SYNTH-OWN-WORDS"`, `named.cats = "SYNTH-CATS"`, picker still → byWalk 22. Honest note: in both **real** citizens the connect composite is just the picker value — connectown/cats exist only as `-F-` rows, so on a summary-only walk lineage they remain unrecoverable (same class as field-map Gap A-6); the reader now takes them from every source that exists.

### 4. D5 usefor — RULING: destination is SETTINGS. No code landed on About/Skills (one destination, no duplication)
Evidence:
- The data exists: summary rows `IB-VAULT-wtset20261201x1-21` and `IB-VAULT-wtfix1796158005-22`, title `What do you want to use Naya for?`, values present for both citizens.
- Neither reader has anywhere to put it: `TITLE_WALK` in both seams has **no entry** for that title (harness, both citizens, before and after: `named.usefor = undefined`, `named.use-for = undefined` — the row is read and falls through unmapped); About's `CHAPTERS` (walk 8–17) and Skills' `STATIONS` (walk 18–26) contain no use-for station or key.
- The field map (§2 board 24, §5 Gap A-5) names it a **Settings candidate** ("Settings-shaped — intent/preferences"), and a sibling seat is building the Settings read this same round. Landing it on About/Skills as well would duplicate it across two destinations. **usefor → Settings, by the Settings seat; the readers deliberately do not map it.**

### 5. D7 Skills standalone bridge — PASS
- Audit: fix27's seam was already a full port of About's bridge (fix26), contrary to the fix25-era field map. The harness proves it standalone: localStorage seeded with **only** the alias carrier (below) — no `naya.walk.v1`/`naya.settings.v1` stores, nothing About writes — and the real Skills seam + real `applyCitizen` yield, for wtset: gift `My gift is photography…`, unique, work, connect (3 lines), industry `Technology\nPhotography\nWriting` (slot-23 split behaviour intact), experience, achievements, education — all from the Vault rows. wtfix likewise (`WT-FIX-FIX gift`, skills list on its own lines, etc.).
- Benefit: **no benefit row exists for either citizen** (walk defect D1 — the row is never written), so the station correctly keeps its example. The mapping itself is proven with a synthetic summary row titled `What's in it for you?` appended to the real wtset rows: Skills station benefit = `SYNTH-BENEFIT-VALUE`, `named.use-for = SYNTH-BENEFIT-VALUE`. When the walk fix lands, Skills renders benefit with no further reader change.
- Remaining divergence from About's mapping (music/artists labels, favourites join, sport-team) was ported verbatim from About's seam (see D3/D2) — after this round the two seams' `mapRows` differ only in comments. The mapping is fully title/`-F-`-driven; **no alias-specific code anywhere** — it works for any alias with Vault rows (the fetch is `author=eq.<resolved alias>`, the mapping is by title and field id only).

### 6. ALIAS — PASS (resolution order verified; persistence added)
- Resolution order in **both** bases already matched About's: URL/hash param (`alias`/`smart-name`) → `localStorage nayanet_smart_alias` → `naya.walk.v1` alias → `naya.settings.v1` alias (Skills fix27 carries the identical `resolveAlias`, including the `nayanet_smart_alias` step the fix25-era map said it lacked).
- **Persistence gap (both pages):** a URL-param alias was used for the fetch but never stored, so any in-page navigation that doesn't itself forward the param lost the citizen. Fix (both seams, one span each): when the param alias resolves, it is written to `localStorage nayanet_smart_alias` before returning — the same key the identity claim sets, so both system carriers converge.
- **Carriers simulated in the harness (per the acceptance sharpening — only carriers the system itself sets):**
  - **Carrier A — `nayanet_smart_alias`** (the key the walk's identity claim sets): seeded as the *only* localStorage entry, empty search/hash. All standalone proofs above run on this carrier.
  - **Carrier B — the `&alias=` param the pages' own end-board handlers generate** (About's End tap appends `&alias=<alias>` to `SKILLS_URL`; Skills' End tap does the same to `SETTINGS_URL`): harness ran Skills with a search string shaped exactly like that generated SKILLS_URL. Before: stage `applied` but `nayanet_smart_alias` stayed `null` (not persisted). After: stage `applied`, gift rendered, and **`nayanet_smart_alias = "wtset20261201x1"` persisted**, so subsequent in-page navigation keeps the citizen. About shows the same before(`null`)/after(persisted) contrast on its param run.
  - No proof relies on a hand-typed URL the system never generates: carrier B's shape is copied from the builds' own `SKILLS_URL` + handler, and carrier A is the identity claim's own key.

## What was NOT changed
- No station/board layout, no new board style: D2 renders through the pre-existing Identity "Sport · Team" line pattern (fix29); D4 through the pre-existing Connect split-lines pattern (fix27).
- usefor: deliberately unmapped on both readers (Settings ruling above).
- Industry/skills slot-23 behaviour: untouched and harness-verified unchanged.
- Originals untouched; work is in this subfolder only. No GitHub filing, no deploy, nothing live.
