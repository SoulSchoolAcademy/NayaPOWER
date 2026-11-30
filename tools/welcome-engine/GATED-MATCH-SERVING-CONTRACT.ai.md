# GATED MATCH SERVING CONTRACT — AI form (exact values, procedures, constraints)

**Artifact:** `welcome-engine-gated-match/v1` · **Module:** `tools/welcome-engine/gated_match.py` · **Tests:** `tools/welcome-engine/test_gated_match.py` · **Date:** 2026-11-30 · **Lane:** Resolve (Backend-Finish step 5 preparation)

## The rule

`gated_match.py` is the ONLY sanctioned serving path between the Smart Match engine and any citizen surface. Any code that serves a match %, a Connect suggestion, or a match reason to a citizen MUST route through one of its entry points. No exceptions, no direct engine calls from surfaces, no direct SQL-RPC calls from surfaces.

## Composition (order is invariant)

1. **Gate before scoring** — `consent_gate` structural checks first:
   - Candidate existence: a candidate with no entity dict FAILS CLOSED (`refusal.reason = "candidate_unknown"`).
   - Findability axis: `consent_gate.may_surface_to(candidate, viewer)` must pass; an explicit non-findable flag always wins (`"candidate_not_findable"`). Self-view passes.
   - Note content axis (note-to-people): a note whose `consent_gate.effective_visibility(note)["visibility"] != "public"` is refused for any viewer other than its owner (`"note_not_public"`) — SN-0845: private content never feeds the matcher.
   - Viewer honesty: a viewer entity without a `vector` dict cannot be scored for (`"viewer_unknown"`).
   - A refusal is a dict with `served: False` and a `refusal` block. It contains NO score-shaped keys (`score`, `rank`, `parts`, `signals`, `signal_coverage_percent` are absent). The engine is NEVER invoked for a refused pair (proven by test with a counting proxy on the module's engine reference).
2. **Content axis in scoring** — the engine scores the viewer's own full vector against `consent_gate.scoring_vector(candidate)`: the full vector when content-public, the public projection (`public_vector`: declared vector minus `private_vector`/`private_terms` marks) when content-private. Private terms never move a score another citizen sees and never appear in reason text (proven against a public twin carrying only the public terms).
3. **Engine unchanged** — `smart_match.score` (v1.5; weights topics .40 / goals .25 / offers↔needs .20 / wants .15; surface iff ≥2 independent signals). The gate changes WHO may surface, never the math: gated scores == raw engine scores on every Golden Set pair, and gated ranking == `rank_matches` ranking on the Golden Set top-1 cases (parity tests).
4. **Reasons invariant** — a surfaced row must carry non-empty `reasons`. A surfaced row with empty reasons is withheld as a refusal (`"reasons_missing"`, axis `"serving_invariant"`). A % without reasons is a bug.
5. **Labeling** — every served row carries `action: "connect_offer"`, `consent_scope: "connect_offer_only"`, `grants: []` (SN-0845/SN-0848: a match is not messaging consent; reading is not contributing). The word is Connect, never "follow".

## Entry points

| Function | Shape |
|---|---|
| `serve_pair(viewer_entity, candidate_entity)` | One gated pair: refusal dict, or the engine's full row + labeling + calibration stamp. Honor `surface` before serving. |
| `serve_ranked(viewer_entity, candidate_entities)` | Surfaced rows only (refusals and below-threshold pairs withheld), ordered by engine `rank` desc, alias asc on ties. An entity is never its own match. |
| `connect_suggestions_for_note(note, people, viewer_alias=None)` | Note-to-people: note gated on the content axis first, then `serve_ranked` over the people set. Deterministic; no network; no writes. |
| `serve_suggestions(corpus, viewer_alias)` | Corpus path: delegates enforcement to `consent_gate.suggestions_for`, stamps calibration on the envelope and every row. |

## Calibration honesty (mandatory stamp)

Every output (served rows, refusals, envelopes) carries:
```json
"calibration": {"status": "provisional", "basis": "synthetic_golden_set", "real_citizen_calibration": false}
```
The engine's weights are validated against the synthetic Golden Set (12 citizens, made-up) only. The four re-weight signals (topics, goals, offers/needs, wants) are re-weighted only from real citizens' top-5 feels-right answers. Until that exists, NO surface, report, or note may present match tuning as proven. The engine's own `calibrated` key passes through untouched inside rows; this stamp is the only calibration claim a surface may cite.

## The SQL twin (constraint on all lanes)

`supabase/migrations/20261025040000_smart_match_v1_4.sql` (`public.smart_match`) is DEPLOYED in production and answering, with four named divergences from the Python engine — including: **no consent gate** and **no reasons** in its output. Therefore:

- It MUST NOT be wired to any surface, feed, notification, or citizen-visible path.
- It may be used only as a math-parity check (`tools/welcome-engine/sql_parity.py`) until one of two dispositions lands: (a) it gains gate + reasons equivalent to this contract, or (b) it is formally demoted to math-check-only in the migration record.
- Its migration header ("FILE ONLY — NOT APPLIED") is stale; the function IS applied. Do not rely on the header.

## Gates that remain (not this module's to take)

- **Production switch-on = Shawn's serving-chain ruling.** This module is built and proven in the lane only. It is not deployed, no surface calls it, and citizen-visible matching is 0 until he rules. Reports must state exactly that.
- Real-citizen calibration requires real citizens + the top-5 feels-right check; threshold (score floor) stays provisional until then.
- Points law is untouched by this module: invite 25 / join 50 (locked Value Table); this module awards nothing.

## Proof

`test_gated_match.py`: 10/10 (refusal-before-scoring ×3 with engine-invocation counting, reasons+labeling, projection-only scoring, Golden Set parity ×2, note-to-people ranking, calibration stamp, input immutability). Family suite after this landing: 159 passed / 0 failed (149 pre-existing + 10 new). Golden Set standalone: 12 passed, 0 failed.
