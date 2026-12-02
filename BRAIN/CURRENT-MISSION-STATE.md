# CURRENT MISSION STATE — pointer (main no longer carries the snapshot)

> **RETIRED SURFACE — do not read state from this file.**
> This file fossilized: 9,712,753 bytes / 14,595 lines, last refreshed
> 2026-11-24 05:45 PST (commit 764022f8, a fold of 187 blocks). The
> director-pass refresh that fed it stopped that day. The Option C
> snapshot it fed was retired 2026-10-26 (board comment 6409001863);
> its twin `BRAIN/MISSION-STATE.json` is stale since 2026-10-22
> (commit 4f5ffc26).
>
> **Canonical state lives on branch `naya/mission-state`** — rebuilt
> every tick from the live plan, one current block, no append history
> (16,369 bytes / 29 lines at 2026-12-02 05:08 PST, tip 09a59d0d;
> branch head fe486566 at 2026-12-02 13:42 UTC).
>
> **Do NOT copy the branch file onto main.** Its form fails the twin
> parser (`tools/build_mission_state.py`) on all six required elements
> — no `**Last verified:**` header, no TIP MOVED/STATIC, no KEY
> NUMBERS, no TOP-10, no team-status table, no WHERE TO GO — so a copy
> would land a still-unparseable file. (Main's fossil fails the same
> parser: TOP-10 0, team-status table 0, WHERE TO GO 0.)
>
> **The Nov 7–24 record survives** at
> `BRAIN/99-ARCHIVE/CURRENT-MISSION-STATE-20261124.md` — byte-identical
> to the fossil (blob 63bb52a3f2664f475ac9bcf9a200a3d2793ab5a3).
>
> **Owed next:** a snapshot in the parser's accepted form (TOP-10
> director-stated from live-plan.md, team-status table, WHERE TO GO)
> with a regenerated twin — snapshot lane + dock. Until that lands,
> read state from the branch, not from this file.
