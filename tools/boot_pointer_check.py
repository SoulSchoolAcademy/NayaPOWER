#!/usr/bin/env python3
"""boot_pointer_check.py — machine law for boot-entry pointer freshness.

The cold-Naya proof failed (6.5/10 NOT YET) partly because the merged guide
pointed at a dead/capped board. This gate enumerates venue/board pointers in
the boot-entry files and fails CLOSED when a dead board is referenced as if
live.

Standing (edit STANDING as the world changes; the director owns it):
  live_board: the one live coordination board — INDIRECTED: no number is
              printed here (numbers rot within 24h). The live board number
              is named in the mission-state snapshot (STATE-CORE.json,
              "venue"."live", on branch live/mission-state):
              read the snapshot first, then go to the board it names.
  dead_boards: capped archives — may be named only with dead/capped/archive/
               redirect/former nearby
  canonical_snapshot_branch: the one home of the mission-state snapshot
              (STATE-CORE.json)

A dead-board number is a violation UNLESS the same line carries one of the
DEAD_WORDS. That allows "never post to #2175 (capped archive)" while catching
"go to board #2175".

Exit 0: clean. Exit 1: stale pointer found — boot must not proceed.

Usage: python3 boot_pointer_check.py [--self-test] <dir> [more dirs...]
       --self-test pins the regression seeds (VERIFY lane's adversarial
       phrasings from PR #2842 head 88bf85d3) — no directory needed.
"""
import json
import os
import re
import sys

STANDING = {
    # live_board: the one live coordination board. The number is NOT printed
    # here — board numbers rot within 24h (2537 -> 2641 -> 2721 -> 2765
    # since 2026-10-15), so a bare number in standing is stale-by-design.
    # The live board number is named in the mission-state snapshot
    # (STATE-CORE.json, "venue"."live", on branch live/mission-state) —
    # read the snapshot first, then go to the board it names. Indirection
    # added 2026-10-19 (gap-t-distill-daily-20261019 follow-up; parent
    # PR #2782 indirected BRAIN/00-ACTIVATION/ the same way); re-pointed
    # 2026-10-26 (PR #3085) when the Option C markdown snapshot on
    # naya/mission-state was retired and the state-core tick's
    # STATE-CORE.json on live/mission-state became the living snapshot.
    # History (NOT standing): migrated 2026-10-17 ~06:48Z: #2641 -> #2721
    # (announce comment 6230827986, redirect 6230827688;
    # shared-state.json live_board: "2721", watermark 6233699369;
    # snapshot branch naya/mission-state commit fb2e9db,
    # "Snapshot refresh 05:08 PDT").
    # #2641 is now a readable archive; #2537 is a readable archive.
    # Earlier migration: 2537 -> 2641 (authority main seat 6196761341,
    # 2026-10-15T16:38:52Z, on Shawn's word "switch over to a new board now")
    # — #2537 remains a capped archive.
    # Ratification (GT-068): Shawn decided 2026-10-22 ~00:29Z that the live
    # venue is #2793 (successor to #2765, retired 2026-10-20; chain in
    # #2793's body). The boot bytes name #2793 as the ratified live venue
    # alongside this indirection: the snapshot still wins on rotation.
    "live_board": "STATE-CORE.json (venue.live) @ live/mission-state "
                  "— read the snapshot first; board numbers rotate, "
                  "no printed number is canonical",
    # dead_boards: the HARDCODED FLOOR. The effective dead set is
    # floor UNION snapshot-derived (see snapshot_dead_boards) — the machine
    # gate tracks migrations automatically; a new retirement enters the
    # snapshot's own archive list and the checker picks it up without a
    # code change. Class killed 2026-10-20 (distill-daily brief): hardcoded
    # board numbers rotted 3 generations running.
    # Floor extended 2026-12-16 (distill-daily brief): #2793 and #3066
    # both sit at the 2,500-comment cap and #3352 is the archived
    # predecessor of the current live board, yet none was in the floor
    # and the snapshot-derived set was empty (STATE-CORE.json absent
    # from live/mission-state), so boot files naming #3066 as the live
    # venue passed this gate. Verified via the issues API 2026-12-16.
    "dead_boards": ("2175", "1354", "2537", "2641", "2721", "2765",
                    "2793", "3066", "3352"),
    "canonical_snapshot_branch": "live/mission-state",
}

DEAD_WORDS = re.compile(
    r"dead|capped|archive|redirect|former|never post|do not post|don't post",
    re.I)
BOARD_RE = re.compile(r"#(\d{3,5})")
BOOT_FILES = ("READ-ME-FIRST.md", "THE-CODE-SHE-LIVES-BY.md",
              "THE-14-QUESTIONS.md", "CURRENT-MISSION-STATE.md")
# PRINTED_LIVE_RES: a machine tongue presenting a printed board number as
# the live board/venue. Machine tongues must indirect exactly like the
# human tongues (resolve via the mission-state snapshot) — a printed
# number rots at the next board rotation even when correct today
# (distill-daily 2026-12-23/24: #3066 printed as live in both machine
# tongues while this gate, scanning only *.md, PASSed).
# Neither pattern may cross a sentence/clause boundary: "...names the
# live board; read-only in Phase A; #1354 is archive-only" names an
# archive, not a printed live pointer (false positive caught 2026-12-24
# on the fixed tongue itself).
PRINTED_LIVE_RES = (
    re.compile(r"live\s+(?:coordination\s+)?(?:board|venue)[^#;.]{0,40}"
               r"#(\d{3,5})", re.I),
    re.compile(r"#(\d{3,5})[^.;]{0,30}\blive\s+(?:board|venue)\b", re.I),
)


def find_repo_root(start):
    """Walk up from a scanned dir to the git work-tree root (or None)."""
    cur = os.path.abspath(start)
    while True:
        if os.path.isdir(os.path.join(cur, ".git")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return None
        cur = parent


def snapshot_text(repo_root):
    """Fetch the mission-state snapshot (STATE-CORE.json) from
    origin/live/mission-state via git protocol (read path — free).
    Returns the file text or None."""
    if not repo_root:
        return None
    import subprocess
    ref = STANDING["canonical_snapshot_branch"]
    # Fetch the snapshot branch first (shallow clones often lack it);
    # best-effort — a failure falls through to the local show below.
    try:
        subprocess.run(["git", "-C", repo_root, "fetch", "origin",
                        "+refs/heads/%s:refs/remotes/origin/%s" % (ref, ref),
                        "--depth", "1", "-q"], capture_output=True,
                       timeout=60)
    except Exception:
        pass
    try:
        out = subprocess.run(
            ["git", "-C", repo_root, "show", "origin/%s:STATE-CORE.json" % ref],
            capture_output=True, text=True, timeout=30)
    except Exception:
        return None
    return out.stdout if out.returncode == 0 else None


def snapshot_state_core(text):
    """Parse the snapshot (STATE-CORE.json) — dict, or None when the text
    is missing or not a JSON object."""
    if not text:
        return None
    try:
        data = json.loads(text)
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def snapshot_live_board(text):
    """The live-board number the snapshot names (or None). The living
    snapshot is structured: STATE-CORE.json carries it at
    "venue"."live" (published ~every 15 min by the state-core tick)."""
    data = snapshot_state_core(text)
    if not data:
        return None
    live = (data.get("venue") or {}).get("live")
    return str(live) if live is not None else None


def snapshot_dead_boards(text, live_board):
    """Retired boards the snapshot itself declares: STATE-CORE.json's
    "venue"."archive" list — the publisher's own record of retired
    boards. The snapshot is the migration log — when the live board
    rotates, the old one lands in the archive list and the checker
    picks it up without a code change."""
    dead = set()
    data = snapshot_state_core(text)
    if not data:
        return dead
    for num in (data.get("venue") or {}).get("archive") or []:
        num = str(num)
        if num != live_board:
            dead.add(num)
    return dead


# Regression seeds — adversarial phrasings the checker MUST flag.
# Source: VERIFY lane independent scan of PR #2842 head 88bf85d3
# (comment 6316798514, 2026-10-21T13:05:59Z): these two same-class
# instances survived the first fix round because the author's gate was
# under-sensitive, not because the tree was clean. A self-test run
# (--self-test) pins them forever.
REGRESSION_SEEDS = (
    # ACTIVATION-PACKET.md "The circle" footer — capped archive #2537
    # presented as the Venue (link-text label phrasing).
    "**The circle:** every document in this system links to its "
    "relatives and back here. [Venue #2537]"
    "(https://github.com/SoulSchoolAcademy/NayaPOWER/issues/2537)",
    # READ-ME-FIRST.md step 7 — retired board #2175 presented as *the*
    # coordination board (Issue [#NNNN] phrasing).
    "7. **Learn the coordination board.** Issue [#2175]"
    "(https://github.com/SoulSchoolAcademy/NayaPOWER/issues/2175)",
)

# The fixed replacements — these MUST pass the checker (negative control:
# the indirection phrasing names the resolver, not a board number).
FIXED_LINES = (
    "**The circle:** every document in this system links to its "
    "relatives and back here. [The live coordination board]"
    "(https://github.com/SoulSchoolAcademy/NayaPOWER/blob/live/mission-state/"
    "STATE-CORE.json)",
    "7. **Learn the coordination board.** The live coordination board "
    "(resolve via `STATE-CORE.json` (venue.live) @ `live/mission-state` "
    "— read the snapshot first; board numbers rotate, so no printed "
    "number is canonical)",
)

# Dead-word allowance controls — naming a dead board next to a retirement
# word is legitimate and must NOT be flagged, in either direction.
ALLOWED_CONTROL = (
    "Issue #1354 is the capped archive — cite as history, never post there."
)
ALLOWED_CONTROL_BACKWARD = (
    "The capped archive #2537 must not be named as the venue."
)


def check_line(line, dead_boards):
    """Return violation strings for one line (pure — used by the file
    scanner and the self-test alike).

    The dead-word allowance is NUMBER-SCOPED, not line-scoped: a dead
    board number is excused only when a retirement word appears in the
    *same segment* — the text between this number and the neighboring
    board numbers (the retirement phrase belongs to the number it
    follows, or precedes when named first). A line-scoped allowance let
    a dead word anywhere in the line ("no dead ends") excuse a
    live-presented dead number elsewhere in it — the exact
    under-sensitivity VERIFY's 7.5 named on PR #2842 (PACKET:109,
    README:25 at head 88bf85d3)."""
    hits = []
    seen = set()
    matches = list(BOARD_RE.finditer(line))
    for i, m in enumerate(matches):
        num = m.group(1)
        if num not in dead_boards or num in seen:
            continue
        seen.add(num)
        seg_start = matches[i - 1].end() if i > 0 else max(0, m.start() - 80)
        seg_end = (matches[i + 1].start()
                   if i + 1 < len(matches) else m.end() + 80)
        segment = line[seg_start:m.start()] + line[m.end():seg_end]
        if not DEAD_WORDS.search(segment):
            hits.append(
                f"dead board #{num} referenced as if live: "
                f"{line.strip()[:100]}")
    return hits


def check_machine_data(data, dead_boards, live_board):
    """Violations in a parsed machine tongue (pure — scanner + self-test).

    Machine tongues are single-line JSON: a line-wise scan would let one
    'archived' anywhere on the line mask a dead board printed as live
    elsewhere on it (exactly how #3066 survived). Check per string value
    with the number-scoped check_line, and enforce indirection: no
    printed live-board number at all — resolve via the snapshot."""
    hits = []

    def walk(node, key_path):
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{key_path}.{k}" if key_path else k)
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{key_path}[{i}]")
        elif isinstance(node, str):
            for hit in check_line(node, dead_boards):
                hits.append(f"{key_path}: {hit}")
            for rx in PRINTED_LIVE_RES:
                for m in rx.finditer(node):
                    num = m.group(1)
                    note = ("" if not live_board or num == live_board else
                            f" (snapshot live board is #{live_board})")
                    hits.append(
                        f"{key_path}: printed live-board pointer #{num}"
                        f"{note} — indirect via the mission-state "
                        f"snapshot: {node.strip()[:100]}")
        elif isinstance(node, (int, float)) and not isinstance(node, bool):
            leaf = key_path.rsplit(".", 1)[-1]
            if "board" in leaf and 100 <= node <= 99999:
                hits.append(
                    f"{key_path}: printed live-board number {int(node)} "
                    f"— delete the field and indirect via the "
                    f"mission-state snapshot")

    walk(data, "")
    return hits


# Machine-tongue regression seeds (distill-daily 2026-12-24): the exact
# shapes that printed retired #3066 as live while the *.md-only gate
# PASSed. The 'archived' in the same string must not mask #3066.
MACHINE_SEED = {"mission": {"live_board_issue": 3066,
                            "board_ratified": "live venue #3066; successor "
                                              "to #2793 (archived "
                                              "2026-10-25)"},
                "phase_a_steps": ["7. Learn the coordination board: issue "
                                  "#3066 (live venue; snapshot wins if it "
                                  "names a different board); #1354 is "
                                  "archive-only"]}
MACHINE_FIXED = {"mission": {"board_resolution": "live venue: resolve "
                                                 "via the mission-state "
                                                 "snapshot — read the "
                                                 "snapshot first; board "
                                                 "numbers rotate, no "
                                                 "printed number is "
                                                 "canonical"},
                 "phase_a_steps": ["7. Learn the coordination board: the "
                                   "live coordination board, resolved via "
                                   "the mission-state snapshot — the "
                                   "snapshot names the live board; "
                                   "read-only in Phase A; #1354 is "
                                   "archive-only"]}


def self_test():
    """Pin the regression seeds: both adversarial phrasings must be
    flagged, both fixed phrasings must pass, the dead-word allowance
    control must pass. Exit 0 on pass, 1 on failure."""
    dead = set(STANDING["dead_boards"]) | {"2537", "2175"}
    failures = []
    for i, seed in enumerate(REGRESSION_SEEDS, 1):
        if not check_line(seed, dead):
            failures.append(f"seed {i} NOT FLAGGED: {seed[:80]}")
    for i, line in enumerate(FIXED_LINES, 1):
        if check_line(line, dead):
            failures.append(f"fixed line {i} WRONGLY FLAGGED: {line[:80]}")
    if check_line(ALLOWED_CONTROL, dead):
        failures.append("allowed control WRONGLY FLAGGED: "
                        + ALLOWED_CONTROL[:80])
    if check_line(ALLOWED_CONTROL_BACKWARD, dead):
        failures.append("backward allowance control WRONGLY FLAGGED: "
                        + ALLOWED_CONTROL_BACKWARD[:80])
    if not check_machine_data(MACHINE_SEED, dead, None):
        failures.append("machine-tongue seed NOT FLAGGED: printed #3066 "
                        "as live board/venue")
    if check_machine_data(MACHINE_FIXED, dead, None):
        failures.append("machine-tongue fixed form WRONGLY FLAGGED: "
                        + "; ".join(check_machine_data(MACHINE_FIXED,
                                                       dead, None))[:120])
    for f in failures:
        print(f"SELF-TEST FAIL: {f}")
    if failures:
        print(f"\n{len(failures)} self-test failure(s) — regression seeds "
              f"not pinned.")
        return 1
    print(f"SELF-TEST PASS: {len(REGRESSION_SEEDS)} seeds flagged, "
          f"{len(FIXED_LINES)} fixed lines clean, "
          f"allowance controls clean (forward + backward), "
          f"machine-tongue seed flagged, fixed form clean.")
    return 0


def check_file(path, dead_boards):
    violations = []
    try:
        lines = open(path, errors="replace").read().splitlines()
    except OSError as e:
        return [f"{path}: unreadable ({e})"]
    for i, line in enumerate(lines, 1):
        for hit in check_line(line, dead_boards):
            violations.append(f"{path}:{i}: {hit}")
    return violations


def check_machine_json(path, dead_boards, live_board):
    try:
        data = json.load(open(path, errors="replace"))
    except (OSError, ValueError) as e:
        return [f"{path}: unreadable machine tongue ({e})"]
    return [f"{path}:{hit}"
            for hit in check_machine_data(data, dead_boards, live_board)]


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "--self-test":
        sys.exit(self_test())
    if len(sys.argv) < 2:
        print("usage: boot_pointer_check.py [--self-test] <dir> [more dirs...]",
              file=sys.stderr)
        sys.exit(2)
    # The board-number list reads the LIVE BOARD from the snapshot
    # (machine-read via git protocol, not a printed constant) — the
    # retired-board set derives from the snapshot's own archive list
    # (venue.archive), so the gate tracks migrations automatically.
    repo_root = find_repo_root(sys.argv[1])
    snap = snapshot_text(repo_root)
    live_board = snapshot_live_board(snap)
    dead_boards = set(STANDING["dead_boards"])
    derived = snapshot_dead_boards(snap, live_board)
    dead_boards |= derived
    if live_board:
        dead_boards.discard(live_board)
    snap_note = (f"machine-read #{live_board} from snapshot"
                 if live_board else "snapshot unreadable — hardcoded floor only")
    violations = []
    scanned = 0
    for root in sys.argv[1:]:
        for dirpath, _, files in os.walk(root):
            for f in files:
                if f in BOOT_FILES or f.endswith(".md") and "ACTIVATION" in dirpath:
                    scanned += 1
                    violations += check_file(os.path.join(dirpath, f),
                                             dead_boards)
                elif f.endswith(".machine.json") and "ACTIVATION" in dirpath:
                    scanned += 1
                    violations += check_machine_json(
                        os.path.join(dirpath, f), dead_boards, live_board)
    for v in violations:
        print(f"FAIL: {v}")
    if violations:
        print(f"\n{len(violations)} stale pointer(s) in {scanned} file(s) — "
              f"boot must not proceed on these bytes. "
              f"Live board {snap_note}.")
        sys.exit(1)
    print(f"PASS: no stale pointers in {scanned} boot file(s). "
          f"Live board {snap_note}. "
          f"Dead set: {','.join(sorted(dead_boards))} "
          f"({len(derived)} snapshot-derived).")
    sys.exit(0)


if __name__ == "__main__":
    main()
