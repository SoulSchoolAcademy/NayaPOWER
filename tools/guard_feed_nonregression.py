#!/usr/bin/env python3
"""Guard: a Hub deploy must never shrink the live Smart Note wall.

Why this exists (measured 2026-12-30):
- 09:08 MST live feed-live.json: 4,257 cards, newest 2026-12-29.
- 15:08 MST live feed-live.json: 2,521 cards, newest 2026-11-24
  (a HUB/app/** deploy shipped the stale repo copy over the live feed).
- 21:08 MST live feed-live.json: 4,150 cards, newest 2026-12-30
  (restored off-repo), while the registry rebuild in this PR produces
  2,736 cards, newest 2026-12-22, because the registry itself lags
  the wall (notes past SN-5189 are not ACTIVE registry entries yet).

Regenerating from the registry is truthful but, until the registry
catches up, shipping that rebuild would regress the wall again.
So: compare the candidate feed against the live feed before deploy.
If the candidate would shrink the card count or move the newest
card backwards, preserve the live bytes instead and say so loudly.
If the live feed cannot be fetched or parsed, fail closed: a deploy
that cannot prove it will not regress the wall does not ship.
"""
import argparse
import json
import sys
import urllib.request
from pathlib import Path


def feed_stats(raw: bytes) -> tuple[int, str]:
    """Return (card count, newest created string) or raise ValueError."""
    data = json.loads(raw.decode("utf-8"))
    notes = data.get("notes")
    if not isinstance(notes, list) or not notes:
        raise ValueError("feed has no notes list")
    newest = max(str(n.get("created") or "") for n in notes)
    if not newest:
        raise ValueError("feed notes carry no created dates")
    return len(notes), newest


def fetch_live(url: str, timeout: int = 60) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "nayapower-feed-guard"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        if resp.status != 200:
            raise ValueError(f"live feed HTTP {resp.status}")
        return resp.read()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--candidate", default="HUB/app/feed-live.json")
    ap.add_argument("--live-url", default="https://nayanet.app/feed-live.json")
    ap.add_argument("--live-file", default=None,
                    help="read live feed bytes from a file instead of the URL (tests)")
    args = ap.parse_args(argv)

    candidate_path = Path(args.candidate)
    try:
        cand_count, cand_newest = feed_stats(candidate_path.read_bytes())
    except Exception as exc:
        print(f"FEED GUARD FAIL-CLOSED: candidate feed unreadable: {exc}")
        return 2

    try:
        live_raw = Path(args.live_file).read_bytes() if args.live_file else fetch_live(args.live_url)
        live_count, live_newest = feed_stats(live_raw)
    except Exception as exc:
        print(f"FEED GUARD FAIL-CLOSED: live feed unreadable, cannot prove "
              f"non-regression: {exc}")
        return 2

    print(f"candidate: {cand_count} cards, newest {cand_newest}")
    print(f"live:      {live_count} cards, newest {live_newest}")

    if cand_count >= live_count and cand_newest >= live_newest:
        print("FEED GUARD OK: candidate does not regress the wall; shipping candidate.")
        return 0

    candidate_path.write_bytes(live_raw)
    print("FEED GUARD PRESERVED LIVE WALL: candidate would regress "
          f"({cand_count} vs {live_count} cards, newest {cand_newest} vs "
          f"{live_newest}); live bytes kept for this deploy. Registry "
          "currency is the cure that lets the candidate win honestly.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
