# MAKER REPORT — Walkthrough-alignment FIX1, Portal + Certificate lane

**Round:** fix1-portal · **Date:** 2026-11-28 · **Maker:** subagent (depth 2)
**Scope:** Portal + Certificate files only. Dashboard untouched. Walkthrough
and Hub files untouched. Nothing live, nothing to Shawn. No test identity
deleted (eyewalk1128 / No. 000930 untouched — nothing in this round writes
to identity state at all).

## Read first (done before any design work)

- `~/workspace/team-nitro/THE-NAYA-DESIGN-LAWS.md` (§0–§16 + appendices)
- `~/workspace/team-nitro/THE-PLAYBOOK.md`
- `~/workspace/team-nitro/DESIGN-INTELLIGENCE-REPORT.md`
- `~/workspace/team-nitro/THE-ANATOMY-OF-A-SMART-APP-PAGE.md`
  (+ `THE-HEART-OF-THE-MACHINE.md`, head read)
- `~/workspace/team-nitro/AGENTS.md` (house rules)

## Staged URLs (deployed in place, same URLs, one link per page)

- Portal: https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev/
- Certificate: https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev/identity.html
- Staged agreement (unchanged route, KV file untouched):
  https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev/agreement

## Byte sizes + sha256 (verified staged == lane, see verify-fix1.mjs)

| Route / file | Bytes | sha256 |
|---|---|---|
| Portal staged `/` = `portal-fix1.html` | 13,889,724 | `3fbc641a2050c29c305d41e6eebc4d830201b9f8ef86fabb4e000272920d61b0` |
| Certificate staged `/identity.html` = `identity-base.html` (UNCHANGED) | 305,033 | `846c41c980804b124c68725bb8dd593634f74ea00b6aee2643345f287e0ba743` |
| `/sw.js` = `sw-base.js` (UNCHANGED) | 567 | `abac2ab507fc162788d9bdcd60f895049222e125d1445a4870be71342625d6a3` |
| `/agreement` (KV, UNCHANGED) | 22,939,256 | `48420f964efa21ee900e4d2b8ae59917b4a4519bb53c2759a15cce0753399fb7` |
| Worker script `worker-fix1.js` | 14,218,105 | `01a0e5066a491e61349a22c1918808217a114a68392bd2331d11c04cce6c4ec8` |

Pre-fix staged portal (base): 13,889,125 B,
sha `4249c7d5ae7053cbfb46700e3469bedc9115924141c0fa580341c8507397a417`
(delta +599 B). Pre-fix staged identity: 305,033 B, sha `846c41c9…`
(identical — this round changed no certificate byte).

## Base — READ THIS BEFORE TRUSTING THE R6f LANE FILES

The staged worker had **moved on since R6f**. Curl-fetched staged bytes
differ from the R6f lane files on every route:

- Portal staged (4249c7d5) carries **CERT-FIX1 (D5d)** and **WALKTHROUGH
  ALIGNMENT 2026-11-28 (ALIGN1: relative `/identity.html` links,
  official-walkthrough redirect)** — neither is in `round-6/maker/portal.html`
  (486a5bbb).
- Identity staged (846c41c9, 305,033 B) carries **CERT-FIX1 (D3)** live
  date/time digit tiles; the R6f lane identity (0c11fdb8, 315,409 B) is a
  different build (it still has the Install App popup the eye said is
  gone from the certificate).
- `/agreement` staged (48420f96) differs from the R6f lane agreement
  (cae1cf03) by +2,642 B.

Rebuilding from the R6f lane files would have **regressed** those passed
fixes. So the base for this round is the **curl-fetched staged bytes
themselves** (`portal-base.html`, `identity-base.html`, `sw-base.js`),
edited in place by `build-fix1.mjs` (22/22 assertions, all inline scripts
compile). The identity and sw.js are re-embedded byte-identical.

## Defect 1 — Portal leak to live: DONE

**Fix:** every agreement link in the staged portal now points at the
staged agreement on the same host — relative `/agreement` (the worker's
`/agreement` route serves the KV agreement file). 6 occurrences changed:
4 navigations `window.location.href='https://nayanet.app/agreement'`
(#fpChoiceLetter, #fpBridgeLetter, #fpNextBtn2 ×2), 1 orb navigation
`window.location.href = 'https://nayanet.app/agreement'` (#fpCircleN),
1 comment ("go STRAIGHT to …"). This reverses R6f D1, which had
repointed the 4 relative navigations TO the absolute live URL. Relative
is right in both environments: on staging it stays on staging; on live
it is the live agreement.

**Evidence:** `verify-fix1.mjs` 15/15 PASS, incl. "staged portal == lane
portal-fix1.html (bytes + sha)", "D1: zero live-agreement URLs in staged
portal", "D1: 4 relative navigations + orb on /agreement". Staged
`/agreement` itself verified UNCHANGED (48420f96) — the staged agreement
the links now land on already existed; no new agreement file was needed,
and none was invented.

**Deliberately NOT repointed (named, with reason):** the portal's
hub/dashboard/business/space menu links (`https://nayanet.app/hub`,
`/dashboard`, `/business`, `/space`, 1× each) and the certificate's
`HUB_APP_URL = 'https://nayanet.app/hub'` (Jump button). There is no
staged counterpart for them on this worker (the worker has no /hub,
/dashboard, /business or /space route — repointing them would 404), and
the eye PASSED the chain through them. The defect as briefed is the
agreement link; the Hub destination belongs to the Hub lane. The
certificate needed no change at all: 0 live-agreement URLs in it.

## Defect 5 — Agreement entry renders inconsistently: DONE

**What the eye saw, and the three root causes found in the base bytes:**

(a) **Returning-state branch hides the entry.** The portal's ONLY
agreement entry is the red-N orb (#fpCircleN in #fpDeedSentence, R6e
ONE ENTRY). The returning-citizen script set `_deed.hidden=true` on
#fpDeedSentence whenever `localStorage.nayanet_smart_alias` exists.
That alias is written by walking the very chain under test
(`?walk=1&alias=…` handoff, certificate claim), so the first loads show
the entry and later loads in the same profile do not — intermittent
across the eye's session, deterministic given the stored alias.
**Fix:** the deed sentence is never hidden now. The returning view is
otherwise untouched (form hidden, returning view shown, Jump back in,
new-account line all as settled) — the ball simply stays as the
agreement entry for returning citizens too, so the agreement stays
reachable. The stage-intro entry (#fpNextBtn2 "The agreement ◆") needed
no change: `updateChrome()` shows it on every intro view and
`enterStage()` always lands on intro (verified in code) — its
unreachability was (a), because the red N is the only front-page path
into the agreement.

(b) **Phone move script is dead.** It guards on `#fpDeedReader`, but no
element with that id exists in the markup (0 elements; only CSS/JS
refs). `place()` never ran, so at ≤480px the sentence never moved under
the portal as designed — it stayed inside the clipped circle.
**Fix:** the guard no longer requires the reader; both reader inserts
are null-guarded (`if (reader) …`).

(c) **No visible label exists.** "The Collective Agreement — the red N"
lived only as the button's aria-label (invisible). **Fix:** a visible
caption span under the ball with that exact text, white 17px (laws
§2.3), stacked under the button (flex-column at ≤480px so it does not
sit beside the ball). Aria-label kept.

**Evidence:** `build-fix1.mjs` 22/22 PASS (D5a/D5b/D5c assertions +
kept-behaviour assertions); `verify-fix1.mjs` 15/15 PASS on the staged
bytes (D5a/D5b/D5c + "stage intro still shows The agreement").
Full diff: `evidence/diff-base-fix1.txt` (+599 B, 9 changed regions).

## What I could not do (and why)

- **No live-browser tap proof.** I verified by curling the staged bytes
  (size + sha256), by re-reading the built file for each fix, by
  `vm.Script` compile of all 10 inline scripts, and by the design-laws
  checker (below). I ran **no live browser tap** — generic subagents
  cannot operate a live browser. The checker must tap: fresh profile
  (entry present), phone width ≤480px (entry under the portal, whole),
  returning profile with a stored alias (entry still present, Jump back
  in intact), red N tap → staged `/agreement` (same host, never live),
  stage intro → "The agreement ◆" present.
- **Eye-verdict wording:** the brief quotes the entry as "Read the
  agreement ◆"; that exact string occurs **0 times** in the staged
  portal (R6f D2 relabelled it "The agreement ◆"). I treated it as the
  #fpNextBtn2 / #fpChoiceLetter entry of that name and fixed its
  reachability; if the eye meant a different element, the checker
  should name it.
- **Commit:** filed by `commit-fix1.mjs` on branch
  `portal-frontpage-fix-20261125-r6` (new directory
  `TEAM-NITRO/walkthrough-alignment-20261128/fix1-portal/`, nothing
  already on the branch overwritten); the commit sha is printed by the
  commit run and carried in the round handoff to the parent agent.

## Design laws (§11 check)

- `check-design-laws.py`: **81 FAILs + 4 WARNs on portal-fix1.html —
  identical, normalized, to the base** (85/85, only-in-base [] and
  only-in-fix1 []). All pre-existing, all sub-17px text the R6f rounds
  also carried; my change adds zero new violations. My caption is white
  17px (§2.3). The pre-existing FAILs are named here, not fixed: fixing
  81 inherited text-size violations across the whole portal is out of
  this round's scope (laws §9/§12: don't touch what he didn't ask to
  touch) and would dwarf the two defects.
- **No law knowingly broken by this round.** D1/D5 changes are
  URL swaps, a hidden-flag removal, a null-guard fix, and one white
  17px caption — no flat/dead element added, no color-flow change, no
  unasked redesign, harvest-first (base = staged bytes, kept CERT-FIX1
  + ALIGN1 verbatim).
- Five gates (§11): right (staging only, no live, no identity touched);
  truly needed (the two eye defects); mine to do (staged worker, Portal
  + Certificate lane, no protected gate — no money, credentials,
  deletion, or live change); now (one-hour round, staged in place);
  provable (byte + sha verification above, 15/15).

## Files (work dir `~/workspace/team-nitro/walkthrough-alignment-20261128/fix1-portal/`)

- `MAKER-REPORT-FIX1.md` (this file)
- `build-fix1.mjs` (22/22) — the fix, base sha asserted
- `build-worker-fix1.mjs` — worker rebuild (portal-fix1 + identity-base + sw-base)
- `verify-fix1.mjs` (15/15 on staged bytes)
- `portal-base.html` (staged pre-fix, 4249c7d5), `portal-fix1.html` (3fbc641a)
- `identity-base.html` (staged, 846c41c9, unchanged), `sw-base.js` (abac2ab5, unchanged)
- `worker-fix1.js` (01a0e506), `worker-meta.json` (WELCOME_ASSETS KV binding, re-declared on PUT)
- `evidence/diff-base-fix1.txt`, `evidence/design-laws-base.txt`,
  `evidence/design-laws-fix1.txt`, `evidence/verify-fix1.txt`,
  `evidence/defect5-contexts.txt`, `evidence/portal-stripped.html`

## Deploy notes (for the checker)

- Worker PUT via `~/workspace/project-intelligence/cf-worker.py`
  put-script, account `b5e2a51b3e883f7722287c5f51b1196b`, script
  `portal-frontpage-fix-20261125-r6-staging`, `--meta worker-meta.json`
  (KV binding re-declared; secrets survive omission per TOOLS.md).
  First PUT attempt failed HTTP 400 (10021) — my worker rebuild had
  doubled the backslashes in the asset-route regex (copied from the
  .mjs source with one escaping too many); fixed by splicing the exact
  R6f regex line, `node --check` clean, re-PUT HTTP 200,
  `modified_on 2026-11-28T22:05:59Z`, deployment
  `5605d6fea0da4d10a841e6a7078ea947`. The failed PUT changed nothing
  (the old worker kept serving until the good PUT landed).
- One subtlety the checker should know: `get-bindings` before the PUT
  showed exactly one binding (WELCOME_ASSETS KV) — the PUT metadata
  declares exactly that binding, so no binding was lost.
