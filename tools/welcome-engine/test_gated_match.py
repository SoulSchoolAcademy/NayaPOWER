#!/usr/bin/env python3
"""Gated Match Serving Path tests (Backend-Finish step 5, 2026-11-30).
Run: python3 test_gated_match.py (stdlib only), or under pytest.

The serving path's worth is its ORDER and its HONESTY, so the tests
are: (a) a refused pair is refused BEFORE scoring — the engine is
provably never invoked and the refusal carries no score at all;
(b) every surfaced match carries reasons (a % without reasons is a
bug) and the connect-offer labeling that grants nothing; (c) parity —
gated scores equal the raw engine's scores across the Golden Set,
because the gate changes WHO may surface, never the math; (d)
note-to-people ranks by % with reasons, gated identically; (e) the
calibration stamp says PROVISIONAL / synthetic on every output shape,
because no real citizen has ever calibrated this engine.
"""
import copy

import consent_gate as gate
import gated_match as gm
import golden_set as G
from smart_match import FIELDS, score

SCORE_KEYS = {"score", "rank", "parts", "signals", "signal_coverage_percent"}


def _entity(alias, kind, vector, **extra):
    ent = {"alias": alias, "name": alias, "kind": kind, "vector": vector,
           "provenance": {f: [] for f in FIELDS}, "value": None}
    ent.update(extra)
    return ent


def _public(alias, kind, vector):
    return _entity(alias, kind, vector, visibility="public", findable=True)


def _counting_engine():
    """Swap the module's engine reference for a counting proxy.
    Returns (calls, restore). The serving path must call the engine
    only through gm._engine_score, so a zero count after a refusal
    proves the engine never ran."""
    calls = {"n": 0}
    real = gm._engine_score

    def counting(a, b, **kw):
        calls["n"] += 1
        return real(a, b, **kw)

    gm._engine_score = counting
    return calls, lambda: setattr(gm, "_engine_score", real)


def _vec(term="chess"):
    return {f: [term] for f in FIELDS}


# (a) refusal BEFORE scoring -------------------------------------------

def test_unlisted_candidate_refused_before_scoring():
    viewer = _public("viewer-a", "citizen", _vec())
    hidden = _entity("hidden-h", "citizen", _vec(),
                     visibility="public", findable=False)
    assert score(viewer["vector"], hidden["vector"])["score"] == 100
    calls, restore = _counting_engine()
    try:
        out = gm.serve_pair(viewer, hidden)
    finally:
        restore()
    assert calls["n"] == 0                       # engine never invoked
    assert out["served"] is False
    assert out["refusal"]["reason"] == "candidate_not_findable"
    assert not (SCORE_KEYS & set(out))            # no score at all


def test_unknown_candidate_refused_before_scoring():
    viewer = _public("viewer-a", "citizen", _vec())
    calls, restore = _counting_engine()
    try:
        out = gm.serve_pair(viewer, None)
    finally:
        restore()
    assert calls["n"] == 0
    assert out["served"] is False
    assert out["refusal"]["reason"] == "candidate_unknown"
    assert not (SCORE_KEYS & set(out))


def test_private_note_refused_before_scoring():
    note = {"alias": "note-secret", "visibility": "private",
            "vector": _vec()}
    people = {"gardener": _public("gardener", "citizen", _vec())}
    calls, restore = _counting_engine()
    try:
        out = gm.connect_suggestions_for_note(note, people,
                                              viewer_alias="someone-else")
    finally:
        restore()
    assert calls["n"] == 0
    assert len(out) == 1 and out[0]["served"] is False
    assert out[0]["refusal"]["reason"] == "note_not_public"
    assert not (SCORE_KEYS & set(out[0]))


# (b) reasons + labeling on every surfaced match -----------------------

def test_every_surfaced_match_carries_reasons_and_labels():
    viewer = _public("maya", "citizen", G.MAYA)
    candidates = {name: _public(name, "space", vec)
                  for name, vec in G.PROJECTS.items()}
    candidates["Green Thumbs Circle (space)"] = _public(
        "Green Thumbs Circle (space)", "space", G.GARDEN_SPACE)
    rows = gm.serve_ranked(viewer, candidates)
    assert rows, "the garden space must surface for Maya"
    for row in rows:
        assert row["surface"] is True
        assert isinstance(row["reasons"], list) and row["reasons"]
        assert all(isinstance(r, str) and r.strip() for r in row["reasons"])
        assert row["action"] == "connect_offer"
        assert row["consent_scope"] == "connect_offer_only"
        assert row["grants"] == []


def test_private_candidate_scored_on_public_projection_only():
    viewer = _public("viewer-a", "citizen",
                     {"topics": ["gardening", "underwater basket weaving"],
                      "goals": ["grow food together"], "offers": [],
                      "needs": [], "wants": []})
    full = {"topics": ["gardening", "underwater basket weaving",
                        "chess", "astronomy"],
            "goals": ["grow food together"], "offers": [], "needs": [],
            "wants": []}
    secret = _entity("secret-g", "citizen", full,
                     private_terms=["underwater basket weaving"])
    twin = _public("twin-g", "citizen", gate.public_vector(secret))
    got = gm.serve_pair(viewer, secret)
    twin_row = gm.serve_pair(viewer, twin)
    assert got["served"] and got["surface"]
    assert got["score"] == twin_row["score"]     # the projection's math
    assert got["score"] != score(viewer["vector"], full)["score"]
    assert all("underwater" not in r and "basket" not in r
               for r in got["reasons"])           # never cited


# (c) parity — the gate never changes the math --------------------------

def test_parity_golden_set_pairs():
    for _label, a, b, _expect in G.PAIRS:
        ea = _public("a", "citizen", a)
        eb = _public("b", "space", b)
        got = gm.serve_pair(ea, eb)
        raw = score(a, b)
        assert got["served"] is True
        assert got["score"] == raw["score"]
        assert got["rank"] == raw["rank"]
        assert got["surface"] == raw["surface"]
        assert got["reasons"] == raw["reasons"]


def test_parity_golden_set_ranking():
    import smart_match as m
    for _label, entity, corpus, expected in G.TOP1:
        viewer = _public("viewer", "citizen", entity)
        candidates = {name: _public(name, "space", vec)
                      for name, vec in corpus.items()}
        rows = gm.serve_ranked(viewer, candidates)
        raw = m.rank_matches(entity, corpus)
        assert [r["candidate"] for r in rows] == [r["name"] for r in raw]
        assert [r["score"] for r in rows] == [r["score"] for r in raw]
        assert rows[0]["candidate"] == expected


# (d) note-to-people ----------------------------------------------------

def test_note_to_people_ranked_with_reasons():
    note = {"alias": "note-garden", "visibility": "public",
            "vector": {"topics": ["gardening", "composting"],
                       "goals": ["grow food together"],
                       "offers": ["workshops"], "needs": ["garden design"],
                       "wants": []}}
    gardener = _public("gardener", "citizen",
                       {"topics": ["urban gardening", "composting"],
                        "goals": ["start a community garden"],
                        "offers": ["garden design"], "needs": [],
                        "wants": []})
    chess_fan = _public("chess-fan", "citizen",
                        {"topics": ["chess"], "goals": ["play better chess"],
                         "offers": [], "needs": [], "wants": []})
    hidden_gardener = _entity("hidden-g", "citizen", gardener["vector"],
                              visibility="public", findable=False)
    rows = gm.connect_suggestions_for_note(
        note, {"gardener": gardener, "chess-fan": chess_fan,
               "hidden-g": hidden_gardener}, viewer_alias="note-owner")
    aliases = [r["candidate"] for r in rows]
    assert "gardener" in aliases
    assert "hidden-g" not in aliases              # gate applies identically
    ranks = [r["rank"] for r in rows]
    assert ranks == sorted(ranks, reverse=True)   # ordered by %
    for row in rows:
        assert row["reasons"] and row["grants"] == []
        assert row["action"] == "connect_offer"


# (e) calibration honesty ------------------------------------------------

def test_calibration_marked_provisional_everywhere():
    stamp = {"status": "provisional", "basis": "synthetic_golden_set",
             "real_citizen_calibration": False}
    viewer = _public("viewer-a", "citizen", _vec())
    served = gm.serve_pair(viewer, _public("open-b", "citizen", _vec()))
    assert served["calibration"] == stamp
    refused = gm.serve_pair(viewer, None)
    assert refused["calibration"] == stamp
    corpus = {"entities": {
        "viewer-a": viewer,
        "open-b": _public("open-b", "citizen", _vec())}}
    envelope = gm.serve_suggestions(corpus, "viewer-a")
    assert envelope["calibration"] == stamp
    for rows in envelope["sections"].values():
        for row in rows:
            assert row["calibration"] == stamp
            assert row["calibration"]["real_citizen_calibration"] is False


def test_inputs_never_mutated():
    viewer = _public("viewer-a", "citizen", _vec())
    candidate = _entity("secret-g", "citizen", _vec(),
                        private_terms=["chess"])
    snapshot = copy.deepcopy([viewer, candidate])
    gm.serve_pair(viewer, candidate)
    gm.serve_ranked(viewer, {"secret-g": candidate})
    assert [viewer, candidate] == snapshot


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn(); print("PASS", fn.__name__)
    print(f"{len(fns)}/{len(fns)} tests passed")
