"""Tests for tools/guard_feed_nonregression.py (CONNECT, 2026-12-30).

The wall must never go backwards on a Hub deploy: a candidate feed
that shrinks the card count or moves the newest card back is replaced
by the live bytes; an unreadable live feed fails closed.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "guard_feed_nonregression.py"


def feed(cards):
    return json.dumps({
        "generated_from": "test",
        "count": len(cards),
        "notes": [{"id": i, "created": c} for i, c in cards],
    }).encode()


def run(tmp_path, candidate: bytes, live: bytes):
    cand = tmp_path / "feed-live.json"
    live_path = tmp_path / "live.json"
    cand.write_bytes(candidate)
    live_path.write_bytes(live)
    r = subprocess.run(
        [sys.executable, str(TOOL), "--candidate", str(cand),
         "--live-file", str(live_path)],
        capture_output=True, text=True, timeout=60,
    )
    return r, cand.read_bytes()


def test_candidate_ahead_ships(tmp_path):
    cand = feed([("a", "2026-12-30"), ("b", "2026-12-29")])
    live = feed([("a", "2026-12-29")])
    r, out = run(tmp_path, cand, live)
    assert r.returncode == 0
    assert out == cand
    assert "FEED GUARD OK" in r.stdout


def test_smaller_candidate_preserves_live(tmp_path):
    # The 2026-12-30 shape: registry rebuild behind the live wall.
    cand = feed([("a", "2026-12-22")])
    live = feed([("a", "2026-12-30"), ("b", "2026-12-29")])
    r, out = run(tmp_path, cand, live)
    assert r.returncode == 0
    assert out == live
    assert "PRESERVED LIVE WALL" in r.stdout


def test_older_newest_preserves_live_even_with_more_cards(tmp_path):
    cand = feed([("a", "2026-11-24"), ("b", "2026-11-23"), ("c", "2026-11-22")])
    live = feed([("a", "2026-12-30")])
    r, out = run(tmp_path, cand, live)
    assert r.returncode == 0
    assert out == live


def test_unreadable_live_fails_closed(tmp_path):
    cand = feed([("a", "2026-12-30")])
    r, out = run(tmp_path, cand, b"not json")
    assert r.returncode == 2
    assert out == cand
    assert "FAIL-CLOSED" in r.stdout


def test_unreadable_candidate_fails_closed(tmp_path):
    live = feed([("a", "2026-12-30")])
    r, out = run(tmp_path, b"{}", live)
    assert r.returncode == 2
    assert "FAIL-CLOSED" in r.stdout
