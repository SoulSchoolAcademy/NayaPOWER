# MAKER-REPORT-FIX2 — Walkthrough-alignment FIX2, Lane 1: Portal + Certificate

Maker: Naya Nitro Narzan (subagent, session 2c93e13d-612a-4961-be25-9dc58101a584).
Parent orchestrator: b0137485-41bf-452a-bf52-82797ce387b8. Staged only. Nothing live. Nothing sent to Shawn. No test identity deleted. Dashboard untouched. Walkthrough and Hub files untouched.

## Staged URLs

- Portal: https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev/
- Certificate: https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev/identity.html
- Agreement (video page): https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev/agreement
- Staged Hub R23 (Jump destination): https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fhub-unified-20261124%2Fr23%2Fhub-unified-R23-CANDIDATE.html&ref=hub-unified-20261124-r23&cb=5a1dfdec45ec66a704fe324b7d8a1ba8986304cd

## Bytes + sha256 (all verified against live staged bytes)

| File | Bytes | sha256 |
|---|---|---|
| portal-base.html (FIX1 staged) | 13,889,724 | `3fbc641a2050c29c305d41e6eebc4d830201b9f8ef86fabb4e000272920d61b0` |
| portal-fix2.html (FIX2 defects) | 13,891,808 | `3ad4ef89af7fc31f03e0a9c65007afe3811b7560d37f367ee09d0005dc3ae72e` |
| portal-fix2.html (FIX2b: family + link) | 13,978,847 | `e35336327ccfbd44c2c1c4ec1537c99165898cbffeab8f8379ccdd3643ad7d35` |
| identity-base.html (FIX1 staged) | 305,033 | `846c41c980804b124c68725bb8dd593634f74ea00b6aee2643345f287e0ba743` |
| identity-fix2.html (FIX2 7a) | 306,695 | `924fa4a2315a705d30348253ee07ec6d07c313b695d04f9c038465d5342f09b6` |
| identity-fix2.html (FIX2b: family) | 392,603 | `ccecbd705d6c4de280c2d1f516117099663890e367c296a092fde97658808610` |
| sw-base.js | 567 | `abac2ab507fc162788d9bdcd60f895049222e125d1445a4870be71342625d6a3` |
| agreement-base.html (R6f KV) | 22,939,256 | `48420f964efa21ee900e4d2b8ae59917b4a4519bb53c2759a15cce0753399fb7` |
| agreement-fix2.html (FIX2 video page) | 22,941,242 | `1e154f5a3a35c7070854fbac117a5cfd5031eb4b29b538d3346f1208788103e7` |
| worker-fix2.js (deployed) | 14,397,988 | `9549caf9c2b3a1baefbbf65904f871df2f6faea13adf0444a29f7e6aaf37564a` |

- Branch: `portal-frontpage-fix-20261125-r6`. FIX1 commit `da1ca2f1badbf3e7a490e491978b5a2801cb2db3`.
- Worker: `portal-frontpage-fix-20261125-r6-staging`, account `b5e2a51b3e883f7722287c5f51b1196b`. KV binding re-declared and verified: exactly one binding, `WELCOME_ASSETS` → namespace `1cf80db6183245d19dd5296645a12bd0`.
- Worker PUT HTTP 200; read-back via git-style multipart parse: the `worker.js` part is byte-identical to `worker-fix2.js` (14,397,988 B, sha `9549caf9…`).
- Agreement KV PUT HTTP 200 (key `agreement-v25-r6f.html`, namespace `1cf80db6183245d19dd5296645a12bd0`); KV read-back 22,941,242 B, sha `1e154f5a…` — matches the lane file. Restore path: re-PUT `agreement-base.html` to the same key.
- Eye test identity (not deleted): eyewalk1129, cert Nº 000932, eyewalk1129.nayanet.app.
- `verify-fix2b.mjs`: **21/21 PASS** on live staged bytes — staged == lane on `/`, `/identity.html`, `/sw.js`, `/agreement` (bytes + sha).

## What changed

### FIX2 defect pass (build-fix2.mjs, 31/31 PASS)

**Portal — Defect 1 ("Jump back in" exits staging to live).** `fpJumpToHub()` reworked: new `STAGED_HUB_R23_URL` const + `fpStagedHubUrl(name, alias, cert)` builder; reads `nayanet_smart_alias` / `nayanet_smart_name` / `nayanet_smart_cert` from localStorage, writes `naya_walkthrough_identity` JSON (`{name, alias, cert, answers:{}}`), navigates to the staged R23 URL. `#fpWalkHub` (walk-end Hub button) and the other-identity Jump route through the same builder (other-identity Jump passes its own `{alias, name}` with NO cert — never the current identity's cert under another name).

**Portal — caption OFF (Shawn's call, supersedes FIX1).** Visible `<span class="fp-circle-n-label">The Collective Agreement — the red N</span>` + its CSS rule removed. The red N stays; the button `aria-label` keeps the name for screen readers (1 invisible occurrence remains).

**Portal — Defect 8 + greeting (Shawn's call).** Greeting fills from `name || alias`, so it can never be bare/blank while an identity is stored. Face is the Marcellus the laws require (§2.1), gold name — already on `.returning-greet`.

**Portal — buttons pushed off.** `.ncorner` changed from `top:50%; transform:translateY(-50%)` to `bottom:8px; transform:none` (hover → `translateY(-3px) scale(1.08)`, active → `scale(.97)`). The 44px/56px circles were centred on a footer shorter than the circle (4px off at 390, 10px off at desktop).

**Certificate — Defect 7a (cert number does not travel).** `walkthroughEntryUrl(name, alias, cert)` appends `&cert=` when known (explicit arg, else stored `nayanet_smart_cert` fallback). New `storeCertNo(n)` stores the six-digit form to localStorage key `nayanet_smart_cert`; called in `renderCertRegalia` (own restore), `stampCertificate` (claim, direct + registry re-read fallback). The "This is me" hardcoded walkthrough URL now routes through `walkthroughEntryUrl`. Claim-flow and re-entry call sites pass the cert explicitly. `HUB_APP_URL` NOT repointed — dead config (defined, never called; the certificate has no Jump-to-Hub button).

### FIX2b — Element Family, literally (harvest-family.mjs + build-fix2b.mjs, all PASS)

Source of truth: `workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html` (436,400 B, sha `8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971`). Nothing created, only taken.

Harvest proof (`family-harvest-proof.txt`, 78 lines): every piece is a byte-exact slice of the vault, recorded with vault offset + length + sha256, and the harvested copy hashes to the same sha. Harvested:
- Fonts links (3 tags: preconnect ×2 + Cinzel/Manrope/Marcellus stylesheet), 308 B.
- `:root` vars (orb material: `--accent/--glow/--core-hi/mid/lo/--glyph-ink/--rim-*/--under`), 604 B.
- 64 component CSS rules (54 orb-anatomy rules incl. the 52,796 B `.orb .marble` webp texture, `.n-letter`, 4 keyframes `spinCW/spinCCW/breatheGlow/rippleOut`, `.btn-obs` + hover/active + `.orb`, `.enter-btn` + `.orb`), 73,627 B.
- Factory JS (GLYPHS, svgFor, orbHTML, fillOrb, makeOrb, bindTilt, surge, bindSurge, hexA, paintOrb, COLOR_FOR, data-orb fill loop), 10,612 B, compiles clean (`vm.Script`).

Applied:
- **Portal red N → family orb.** Built at runtime by the harvested `makeOrb` — Crimson, 56px, Marcellus N-letter, `bindSurge` + `bindTilt`. The old `<img id="fpCircleNImg">` stays in the DOM (hidden) so the page's src-copy code still runs untouched.
- **Portal two `.enter` buttons → family obsidian buttons.** `btn-obs` class + leading `<span class="orb" data-orb="enter">` (filled by the harvested fill loop: enter glyph, `COLOR_FOR.enter #a78bfa`). Submit ("Enter NayaNET →") and `#jumpBackIn` ("Jump back in →").
- **Certificate ENTER → family enter-btn.** `enter-btn` class + leading `<span class="orb" data-orb="enter">` as a direct child of the button (before `.ab-content`; `.ab-face` is absolute, out of the flex flow).
- Placement (so the family renders as the family, and the pages keep their own values): vault `:root` vars go BEFORE the page's first `<style>` (page values win duplicates); component rules go AFTER the page's last `</style>`; factory JS goes last in `<body>`.
- Glue (mine, minimal, composition only — not family pieces): `#entryForm .enter.btn-obs{display:flex;margin-left:auto;margin-right:auto}` (the family button is inline-flex; margin:auto needs a block box to centre it in the plain block form; the Jump button needs none — its parent `.returning` is flex-column `align-items:center`); `#enterBtn.enter-btn{justify-content:center}` + `#enterBtn.enter-btn .ab-face{border-radius:999px}` (the door is full-width, so its orb+ENTER group is centred; the gloss face follows the pill radius).
- Deliberate non-applications (sense-checked): cert clock digits (`.dtile`, 26px) NOT converted to family `.tile` (52×64) — that would double the clock row and break the live-time line; the cert's digit tiles are its own settled law. Cert plaque / `.cert-line` rows NOT re-skinned as family `.board`/`.panel` — the plaque is an already-established page piece (FIX1 passed it); the literal-use law keeps it.

### FIX2b — "Read the agreement ✦" bottom link (build-fix2b.mjs)

Shawn's screenshot (`workspace/user/media_library/image/4e/4efcfd40914469e47f88d817bea20e1f022a6013234f3d04d20574fe0222b12d.png`, read first) shows the link at the very bottom of the Portal returning page, under "Create. Connect. Grow with us." On the staged Portal it was GONE — removed in an earlier round (B2: "the bottom agreement button is gone") while it still shows on the live Portal. Restored in the botbar as a plain link: `<a class="fp-read-agreement" href="/agreement">Read the agreement ✦</a>` — link only, nothing embedded, click → staged `/agreement` (the video page). The hold on this item (wait for the screenshot) was honoured; the screenshot arrived 16:11 MST and lifted it.

### FIX2 — agreement video page (build-agreement-fix2.mjs, 11/11 PASS)

The staged `/agreement` ALREADY opens on the PROMAX PLAYER video page — no bridge page: "Let's begin with trust" ×0, "Begin the visual story" ×0 (the bridge page lives only in the Portal's in-page stage `#fpAgreement`, which the walk depends on: agreement → certificate → walkthrough — deliberately kept; see Gaps). What Shawn asked to fix on the video page itself:
- **(a) Video + audio cut off.** Measured before: desktop 1280×800 `.promax` 159–969 (169px below the fold; video column ran to 987); mobile 390×844 `.promax` 137–851 (7px below). Fix, same technique as the file's own ROUND 6f D5a phone compact: desktop (≥641px) art frame max-height 260, saying 28px, cover-N 56px, orb-wrap 140px, tighter paddings (~240px saved); mobile (≤640px) bottom-padding trim (~8px saved). LET'S GO and the deck untouched.
- **(b) Footer links.** The 12 legal buttons (Terms, Privacy, Cookie, Refund, Acceptable Use, Community Guidelines, Copyright/DMCA, Ambassador Terms, Membership & Billing, Young Citizens, Accessibility, Disclaimer) no longer all show. ONE link shows — "agreement" (reuses `.fp-legal-link`, `aria-expanded` tracked) — click to see all 12. The 12 buttons and their `data-legal-open` handlers are untouched; the nav starts `hidden`, with an explicit `.legalbar .fp-legal-links[hidden]{display:none}` rule (the nav's own `display:flex` would override `hidden`).
- **(c) LET'S GO** still enters the deck at slide 0 (`current = 0; renderSlide(); show('slide')`), first station "THE OLD WAY".

## What was proved and how

### Byte proof (curl, size + sha)

`verify-fix2b.mjs` **21/21 PASS** on live staged bytes (see table above; staged == lane on all four routes). Design-laws checker (`check-design-laws.py`): portal 83 FAIL + 5 WARN, identity 3 FAIL + 1 WARN, agreement 28 FAIL + 0 WARN. Normalised against the bases (line numbers stripped): agreement sets IDENTICAL (27 = 27, zero new); portal +2 (one new SIZE FAIL — the restored "Read the agreement" link at 14px, footer microcopy in the page's established 12px footer scale, matching Shawn's screenshot; one new WARN — `color:transparent` from the vault's own `.n-letter` gradient-text technique, renders correctly); identity +1 (the same `.n-letter` WARN, no new FAIL). All other violations are pre-existing (sub-17px text throughout the bases).

### Render proof (Playwright Chromium via the localhost forwarder, real renders)

`proof-fix2c.py` + `proof-cert6.py`; raw JSON in `evidence/proof-fix2b.json`, `evidence/proof-cert-fresh.json`, `evidence/proof-cert-claim.json`. Screenshots in `evidence/fix2b-*.png`.

**Portal returning, 390×844** (`fix2b-portal-390-returning.png`): greeting "Welcome back, eyewalk1129." in Marcellus, Georgia, serif (gold name); caption absent (`captionVisible: false`); red N is the family orb — 20 spans, `.n-letter` present, 56px, old `<img>` hidden (its src-copy still ran: `data:image/webp…`); both `.enter.btn-obs` buttons carry filled enter orbs (19 spans, SVG glyph); submit button border `rgba(240,238,248,.55)` — the family border wins; Jump button keeps the page's green go-border (`rgb(47,232,158)`) from its `#jumpBackIn` ID rule (specificity 1,0,0 beats `.btn-obs`) — family pill shape, padding, font and orb apply, green go-treatment retained; corners on-page (792–836); "Read the agreement ✦" visible (809–832, `href="/agreement"`); `scrollH` 844 = viewport, no scroll. Desktop 1280×800: identical (greeting Marcellus, orb 56px, corners 736–792 on-page, read-agreement link 765–788 visible).

**"Read the agreement ✦" tap → video page (390):** lands on staged `/agreement`; `.promax` 137–843 (1px to spare in 844), LET'S GO 784–836, poster loaded (`naturalWidth` 1000); ONE footer link shows ("agreement", `aria-expanded: false`), 0 of the 12 legal links visible, all 12 present but hidden (`navHidden: true`). Desktop 1280×800: `.promax` 173–744, LET'S GO 676–728, ticker fully visible ("NAYA'S WELCOME — THE COLLECTIVE AGREEMENT · WELCOME HOME: MEET NAYA, YOUR GUIDE TO A NEW INTERNET!"), audio panel 0:00/4:18 with controls. Note: at both sizes the single "agreement" footer link sits exactly at the fold edge (mobile 844–889, desktop 800–845 — visible after a ~45px / ~61px scroll). The video + audio themselves are fully in frame; pulling the footer link into the first screen would need the header/chrome restructured (the file's own ROUND 6f note names that out of scope) — recorded, not faked.
**Footer toggle tap:** "agreement" click → all 12 links show (`navHidden: false`, 12 visible, `aria-expanded: true`).
**LET'S GO tap (390):** cover hides, slide shows (`slideActive: true`, `display: flex`), first station "THE OLD WAY". (An earlier tap in the first proof run fired before the 23 MB file's media script had executed and stayed on the cover — a probe-timing artifact, not a page defect: after waiting for the poster to load, the tap works, zero page errors.)
**Jump back in tap (390):** lands on `https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fhub-unified-20261124%2Fr23%2Fhub-unified-R23-CANDIDATE.html&ref=hub-unified-20261124-r23&cb=5a1dfdec45ec66a704fe324b7d8a1ba8986304cd&name=eyewalk1129&alias=eyewalk1129&cert=000932` — the exact staged R23 URL, identity + cert carried. Not live.

**Certificate claim, real flow (390, fresh alias fix2b7c):** Supabase POST 201 (claim created) + GET 200; redirect to `https://official-walkthrough-staging.nayapower.workers.dev/?walk=1&name=fix2b7c&alias=fix2b7c&cert=936` — cert in the URL. Same device, back on the certificate origin: `localStorage nayanet_smart_cert = "000936"`, cert shown "Nº 000936", regalia visible, hero name painted; `walkthroughEntryUrl('fix2b7c','fix2b7c')` returns `…?walk=1&name=fix2b7c&alias=fix2b7c&cert=000936`. ENTER button renders as the family enter-btn (pill, purple border, enter orb with → glyph). Probe note: this VM's Chromium rejects the Supabase TLS cert (`ERR_CERT_AUTHORITY_INVALID` — the egress proxy intercepts TLS), so the claim proof ran with `--ignore-certificate-errors` (probe flag only; page code untouched). Without it the page correctly refuses to claim: "We couldn't certify your name just now — the connection dropped. Nothing is lost…" with a "Try again →" retry — the verify-before-proceed behaviour working as designed. The checker should re-prove the claim in the cloud browser. Fresh probe identities created in the shared registry and NOT deleted: fix2b7a (cert 933), fix2b7c (cert 936). The eye identity eyewalk1129 (cert 000932) untouched.

## Alignment — the chain and the Dashboard (Shawn's law, 2026-11-28 ~16:49–16:50 MST)

**The source.** The file Shawn saved, uploaded and shared — `~/workspace/user/files/NayaNET_Element_Family__1.html` — is byte-identical to the Vault lock-in `~/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html`: both 436,400 B, sha256 `8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971` (verified this round). Every family piece in this lane was harvested from that file, never from the live elements page, never from memory, never invented. The gate — *is what I created aligned with what we already created?* — was applied to every change before it was accepted:

| Change | Source | Aligned? |
|---|---|---|
| Portal red N → family orb (Crimson, 56px, N-letter, surge + tilt, built by harvested `makeOrb`) | Vault file, byte-exact (`family-harvest-proof.txt`) | Yes — the same orb the family defines; the page's own red N image stays hidden in the DOM so the established src-copy code still runs. |
| Both Portal `.enter` buttons → family `btn-obs` + enter orb | Vault file, byte-exact | Yes — submit is full family; Jump keeps the page's established green go-border from its `#jumpBackIn` ID rule (recorded in gaps, not forced). |
| Certificate ENTER → family `enter-btn` + enter orb | Vault file, byte-exact | Yes — same button family as the Portal's, same orb glyph. |
| Vault fonts (Cinzel/Manrope/Marcellus) + `:root` vars + factory JS | Vault file, byte-exact | Yes — the returning greeting is Marcellus, the family's display face, per the design laws. |
| Jump → staged Hub R23 + cert travel | Established contracts (Hub reads `?name=&alias=&cert=` + `naya_walkthrough_identity`; Walkthrough already carries `&cert=`) | Yes — no new shape invented; the params and the storage shape are exactly what the receiving pages already read. |
| "Read the agreement ✦" restored in the botbar | Established page piece (removed in B2; Shawn's screenshot) | Yes — link only, no embedding, to the staged video page. |
| Agreement video-page fit + one footer link | The agreement page's own ROUND 6f compact technique + its own 12 buttons/handlers untouched | Yes — fit by the page's own method; nothing redesigned. |

**Not accepted (the gate said no):** a 17px "Read the agreement" link (would dominate the motto and break the footer proportion — kept the page's 14px footer scale); converting the 26px clock digits to the family's 52×64 `.tile` (would double the clock row); re-skinning the certificate plaque as a family board (the plaque is an established piece); embedding the agreement page in the Portal (Shawn: link only); landing on the bridge page (superseded target); restating family declarations under a stronger selector to force the Jump border (would duplicate the family instead of taking it).

**How this lane aligns with the rest of the chain.** Portal and Certificate now carry the *same literal pieces* — the same orb anatomy, the same `btn-obs` / `enter-btn`, the same fonts and `:root` vars, the same factory JS — so the two pages in this lane match each other piece for piece. Portal → Walkthrough and Portal → Hub align at the contract: the Jump URL and the certificate's walkthrough URL carry `&name=&alias=&cert=` in the exact shape those pages already read, and the identity is written to localStorage in the Hub's contract shape (`naya_walkthrough_identity`). What this lane does NOT claim: the Walkthrough and Hub pages themselves carrying the family treatment — those are their lanes' work, untouched here; the alignment this lane guarantees is that the pieces it hands across the chain boundary are the family's literal pieces in the contracts those pages already speak.

**Dashboard.** Not touched by this lane — separate round, and the last Dashboard maker was fired by Shawn's eye (voice call 2026-11-28 ~16:44 MST). I did not redesign the Dashboard and did not invent a Dashboard look. The alignment with the Dashboard is by the shared literal source: the pieces this lane applied (orb anatomy, `btn-obs`, `enter-btn`, `:root` vars, factory JS) are the same pieces the Dashboard redo is ordered to take from the same file. When that round lands the same pieces literally, the Portal, Certificate and Dashboard will share identical components — that is the mechanism, and this lane's half of it is done and proved.

## Honest gaps

1. **Portal in-page stage intro kept.** The bridge page ("Welcome. Let's begin with trust." / "Begin the visual story" / "Read the agreement") exists ONLY as the Portal's login-walk stage (`#fpAgreement`) — the staged `/agreement` itself has no bridge page (0 occurrences + tap proof). The stage was NOT removed: the walk depends on it (agreement → certificate → walkthrough). This is a judgement call for the parent / Shawn to confirm, not a settled instruction.
2. **Live-browser proof beyond Playwright.** No live-browser (cloud browser) tap proof in this round; the checker must re-tap: red N → staged `/agreement`; "Read the agreement ✦" → video page; LET'S GO → deck; Jump back in → staged Hub R23; certificate claim → `&cert=000932`.
3. **"This is me" hidden in the returning view — staged rule, live differs.** On staged, `body.fp-returning #thisIsMeLine{display:none!important}` hides "This is me — it's my name →" in the returning view (by the page's own rule, pre-existing, not changed here). Shawn's live screenshot shows it visible under "Jump back in". Staged-vs-live difference, flagged for the parent/captain — not changed in this round (it is the page's established returning-view rule, and none of my defects cover it).
4. **Jump button keeps the green go-border.** The family `.btn-obs` border loses to the page's `#jumpBackIn` ID rule (green border + green radial background); the button still gets the family pill shape, padding, Manrope font and enter orb. Submit ("Enter NayaNET →") is full family. Recorded, not forced — forcing it would mean restating family declarations under a stronger selector.
5. **Certificate hero name overlaps the live-clock digits.** On the claimed certificate the big hero name paints over the clock-digit row (digits visible behind the name). Pre-existing layout (my change touched nothing there); the FIX1 eye passed the certificate. Noted for the captain, not fixed here.
6. **Jump landing on the Hub itself.** The Jump URL carries `&name=&alias=&cert=` and the identity is written to localStorage in the Hub's contract shape; whether the Hub R23 renders the named greeting from those params is the Hub lane's proof (the Hub file was not touched here).
7. **Smart Vault alignment (eye walk #2 defect #2).** Walkthrough answers → Smart Vault → Skills / About / Settings populated on first Hub entry is a chain-level acceptance test (Shawn, voice call 2026-11-28 ~16:16 MST). It is NOT closed by this lane: the certificate passes `&cert=` and the Portal Jump passes the identity, but the answers themselves travel through the Walkthrough lane.
8. **Hub → Intel Today → Daily Intelligence Report, and Smart Notes auto-organise/save-to-category.** Chain-level items from Shawn's 16:17 and 16:19 MST words. Out of this lane (Hub / Intel / Lists lanes); noted here so they are not claimed done by this round.

## Live-ready package (for Shawn's tap — deploy NOTHING yet)

Shawn asked (voice call 2026-11-28 ~16:15 MST) whether Portal + Certificate + Walkthrough can go live on the main domain so he can test it functioning. Answer recorded: finish chain FIX2 first, captain eye-walk staged, then HE taps it live. This package is the preparation; nothing here deploys anything.
- **Files (staged, verified):** portal 13,978,847 B sha `e3533632…`, identity 392,603 B sha `ccecbd70…`, agreement (KV) 22,941,242 B sha `1e154f5a…`, worker 14,397,988 B sha `9549caf9…`, sw.js 567 B sha `abac2ab5…`.
- **Branch:** `portal-frontpage-fix-20261125-r6` (FIX2 commit to be filed by `commit-fix2.mjs`; FIX1 commit `da1ca2f1…`). GitHub dir: `TEAM-NITRO/walkthrough-alignment-20261128/fix2-portal/`.
- **Deployment steps (when he taps):** (1) worker PUT of `worker-fix2.js` with `worker-meta.json` (KV binding `WELCOME_ASSETS` → `1cf80db6183245d19dd5296645a12bd0`) to the LIVE portal worker; (2) KV PUT of `agreement-fix2.html` to key `agreement-v25-r6f.html` in the same namespace (live worker must serve `/agreement` from that key); (3) verify live bytes by size+sha against the table above; (4) eye-walk from the login page at phone width.
- **Still unproven (do not claim):** the Jump landing rendering the named greeting on the Hub itself; the certificate claim in the LIVE environment (Supabase registry); the walkthrough answers reaching the Hub (Walkthrough lane); the full chain eye walk #2 (answers → Vault → Skills/About/Settings).

## Files in this lane

`~/workspace/team-nitro/walkthrough-alignment-20261128/fix2-portal/` — `portal-base.html`, `portal-fix2.html`, `identity-base.html`, `identity-fix2.html`, `sw-base.js`, `agreement-base.html`, `agreement-fix2.html`, `hub-r23.html`, `build-fix2.mjs`, `build-fix2b.mjs`, `build-agreement-fix2.mjs`, `build-worker-fix2.mjs`, `verify-fix2.mjs`, `verify-fix2b.mjs`, `harvest-family.mjs`, `family-vars.css`, `family-components.css`, `family-harvest.js`, `family-harvest-proof.txt`, `kv-put.py`, `worker-fix2.js`, `worker-meta.json`, `render-returning.py`, `render-portal-390.py`, `tap-redn.py`, `inspect-agreement.py`, `measure-agreement.py`, `measure-agreement-inner.py`, `find-read-agree.py`, `proof-fix2b.py`, `proof-fix2c.py`, `proof-cert.py`, `commit-fix2.mjs`, `MAKER-REPORT-FIX2.md`, `evidence/`.
