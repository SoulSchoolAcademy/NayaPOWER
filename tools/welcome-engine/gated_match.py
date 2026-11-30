#!/usr/bin/env python3
"""
The Gated Match Serving Path — the ONE sanctioned doorway between the
matcher and any citizen surface (Backend-Finish step 5, 2026-11-30).

    corpus / note -> THIS MODULE -> surface

Until this module existed, the pieces were all present and the doorway
was not: the engine (smart_match.py) is the source of truth for the
math, and the consent gate (consent_gate.py) enforces the privacy
boundaries — but the only production-reachable matcher was the SQL
twin (supabase/migrations/20261025040000_smart_match_v1_4.sql), which
has NO gate and produces NO reasons. Any surface wiring that RPC
directly would serve ungated, reason-less matches — the exact failure
the Master Directive forbids. This module composes the two existing
pieces into the single serving path, in this order, always:

  1. GATE FIRST. The consent gate's structural checks run before any
     scoring: the candidate must be findable to the viewer (the
     findability axis — an explicit non-findable flag always wins,
     unknown candidates fail closed), and a note offered for matching
     must not be private content (SN-0845: private content never feeds
     the matcher). A pair the gate refuses is refused STRUCTURALLY:
     the engine is never invoked and the result carries no score, no
     rank, no parts — a refused pair yields no score at all.
  2. CONTENT AXIS. Scoring runs on the vectors the gate allows: the
     viewer's own full vector (their private signals may drive their
     own suggestions), and the candidate's SCORING vector — full when
     content-public, the public projection when content-private, so
     private terms never move a score another citizen sees and never
     appear in reason text.
  3. ENGINE, UNCHANGED. smart_match.score does the math. This module
     wraps it; it never rewrites it. The gate changes WHO may surface,
     never the math (the parity test pins gated scores == raw engine
     scores across the Golden Set).
  4. REASONS OR NOTHING. A surfaced row must carry the engine's
     reasons — a % without reasons is a bug (the engine's published
     semantics). A surfaced row whose reasons are somehow empty is
     withheld here, not served.
  5. CONSENT LABELING + CALIBRATION HONESTY. Every served row is a
     CONNECT-OFFER and nothing more (action / consent_scope / grants
     == [], exactly the gate's labeling: a match is not messaging
     consent; reading is not contributing). And every output stamps
     the calibration state honestly: the engine's weights are
     validated against a SYNTHETIC golden set only — no real citizen
     has ever answered the top-5 feels-right check — so calibration
     is PROVISIONAL until real-citizen calibration exists. The
     engine's own "calibrated" key passes through untouched inside
     the row; the serving layer's stamp is what a surface may cite.

ENTRY POINTS:

  * serve_pair(viewer_entity, candidate_entity) — one gated pair.
  * serve_ranked(viewer_entity, candidate_entities) — the pair path
    composed over a candidate set: surfaced rows only, ranked by the
    engine's rank, alias order on ties (the gate's re-sort rule).
  * connect_suggestions_for_note(note, people, viewer_alias=None) —
    the note-to-people flow: a note's declared vector matched against
    candidate people, gated identically. Deterministic, no network,
    no writes.
  * serve_suggestions(corpus, viewer_alias) — the corpus path: the
    consent gate's own suggestions_for, stamped with this module's
    calibration honesty. Provided so a surface has exactly one import
    for every serving shape.

Entities are corpus-shaped dicts (corpus.py's contract: alias / name /
kind / vector / provenance / value, plus any gate overlay fields). A
note is {"alias": ..., "vector": {...}} with optional gate overlay
fields ("visibility", "findable", settings) resolved by the same gate
rules as any entity. Inputs are never mutated.

STATUS: built and proven in the lane (test_gated_match.py). NOTHING
here is deployed and nothing is switched on: production switch-on
requires Shawn's serving-chain ruling, and until a surface serves
these rows to a real citizen, citizen-visible matching is 0. The
serving contract lives beside this file:
GATED-MATCH-SERVING-CONTRACT.human.md / .ai.md.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import consent_gate as gate
from smart_match import score as _engine_score

ARTIFACT = "welcome-engine-gated-match/v1"

# The calibration stamp every served output carries. The engine's
# weights are validated against the synthetic Golden Set (12 labeled
# pairs + top-1 expectations, golden_set.py) and the lane's holdout —
# never against a real citizen. Until real-citizen calibration exists
# (the directive's top-5 feels-right check), this stamp must say so.
CALIBRATION = {
    "status": "provisional",
    "basis": "synthetic_golden_set",
    "real_citizen_calibration": False,
}


def _alias_of(entity):
    if isinstance(entity, dict):
        return entity.get("alias") or entity.get("name")
    return None


def _refusal(viewer_alias, candidate_alias, reason, axis):
    """A structural refusal: the gate's verdict, stated as data. It
    carries NO score-shaped keys at all — a refused pair yields no
    score, and a surface must never be able to render one from this."""
    return {"artifact": ARTIFACT,
            "served": False,
            "viewer": viewer_alias,
            "candidate": candidate_alias,
            "refusal": {"reason": reason, "axis": axis},
            "action": gate.ACTION,
            "consent_scope": gate.CONSENT_SCOPE,
            "grants": [],
            "calibration": dict(CALIBRATION)}


def _served_row(viewer_alias, candidate_alias, kind, engine_row):
    """The engine's row, passed through with the gate's consent
    labeling and this module's calibration stamp added — the engine
    contract itself is never rewritten."""
    out = {"artifact": ARTIFACT,
           "served": True,
           "viewer": viewer_alias,
           "candidate": candidate_alias,
           "kind": kind}
    out.update(engine_row)
    out["action"] = gate.ACTION
    out["consent_scope"] = gate.CONSENT_SCOPE
    out["grants"] = []
    out["calibration"] = dict(CALIBRATION)
    return out


def _gate_pair(viewer_entity, candidate_entity):
    """The gate, run BEFORE any scoring, for one pair. Returns a
    refusal dict, or (viewer_vector, candidate_scoring_vector).
    Order is the contract: candidate existence (fail closed) ->
    findability axis -> viewer honesty (no vector, no score)."""
    viewer_alias = _alias_of(viewer_entity)
    candidate_alias = _alias_of(candidate_entity)
    if not isinstance(candidate_entity, dict):
        return _refusal(viewer_alias, candidate_alias,
                        "candidate_unknown", "fail_closed")
    if not gate.may_surface_to(candidate_entity, viewer_alias,
                               alias=candidate_alias):
        return _refusal(viewer_alias, candidate_alias,
                        "candidate_not_findable", "findability")
    if not isinstance(viewer_entity, dict) or \
            not isinstance(viewer_entity.get("vector"), dict):
        return _refusal(viewer_alias, candidate_alias,
                        "viewer_unknown", "fail_closed")
    return (viewer_entity["vector"], gate.scoring_vector(candidate_entity))


def serve_pair(viewer_entity, candidate_entity):
    """One gated pair: gate first, engine second, reasons or nothing.
    A refused pair returns the refusal (no score keys anywhere). A
    scored pair returns the engine's full row, labeled; its "surface"
    flag is the engine's own — below-threshold pairs are scored, not
    refused, and callers that serve surfaces must honor it (the
    composed entry points below emit surfaced rows only)."""
    viewer_alias = _alias_of(viewer_entity)
    candidate_alias = _alias_of(candidate_entity)
    gated = _gate_pair(viewer_entity, candidate_entity)
    if isinstance(gated, dict):
        return gated
    viewer_vector, candidate_vector = gated
    row = _engine_score(viewer_vector, candidate_vector)
    if row["surface"] and not row["reasons"]:
        return _refusal(viewer_alias, candidate_alias,
                        "reasons_missing", "serving_invariant")
    return _served_row(viewer_alias, candidate_alias,
                       candidate_entity.get("kind"), row)


def serve_ranked(viewer_entity, candidate_entities):
    """Ranked Connect suggestions for one viewer over candidate
    entities (a {alias: entity} mapping or an iterable of entities).
    Surfaced rows only — refusals and below-threshold pairs are
    withheld, exactly as a surface must see them. Ordered by the
    engine's rank, alias on ties."""
    if isinstance(candidate_entities, dict):
        entities = list(candidate_entities.values())
    else:
        entities = list(candidate_entities or [])
    rows = []
    for ent in entities:
        if isinstance(ent, dict) and _alias_of(ent) is not None and \
                _alias_of(ent) == _alias_of(viewer_entity):
            continue  # an entity is never its own match (engine rule)
        served = serve_pair(viewer_entity, ent)
        if served["served"] and served["surface"]:
            rows.append(served)
    rows.sort(key=lambda r: (-r["rank"], r["candidate"] or ""))
    return rows


def connect_suggestions_for_note(note, people, viewer_alias=None):
    """Note-to-people: a note's declared vector matched against
    candidate people, through the identical gate. The note itself is
    gated on the content axis before anything is scored: a note whose
    effective visibility is private never feeds the matcher for other
    citizens (SN-0845) — refused structurally, no scores at all. The
    note's owner (viewer_alias == the note's alias) may always match
    their own note. Returns surfaced, ranked suggestion rows."""
    note_alias = _alias_of(note)
    if not isinstance(note, dict) or \
            not isinstance(note.get("vector"), dict):
        return [_refusal(viewer_alias, note_alias, "note_unknown",
                         "fail_closed")]
    if viewer_alias != note_alias and \
            gate.effective_visibility(note)["visibility"] != "public":
        return [_refusal(viewer_alias, note_alias, "note_not_public",
                         "content")]
    subject = {"alias": note_alias, "name": note_alias, "kind": "note",
               "vector": note["vector"]}
    return serve_ranked(subject, people)


def serve_suggestions(corpus, viewer_alias):
    """The corpus path, stamped: the consent gate's suggestions_for
    (the gate remains the enforcement point), with this module's
    calibration honesty added to the envelope and to every row, so a
    surface importing only this module still cannot cite the tuning
    as proven."""
    sections = gate.suggestions_for(corpus, viewer_alias)
    stamped = {}
    for label, rows in sections.items():
        out_rows = []
        for row in rows:
            out = dict(row)
            out["calibration"] = dict(CALIBRATION)
            out_rows.append(out)
        stamped[label] = out_rows
    return {"artifact": ARTIFACT,
            "viewer": viewer_alias,
            "sections": stamped,
            "grants": [],
            "calibration": dict(CALIBRATION)}
