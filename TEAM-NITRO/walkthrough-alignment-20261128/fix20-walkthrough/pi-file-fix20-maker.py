#!/usr/bin/env python3
"""Fix20 maker rebase — single seat row into work_items + GET read-back.

Uses the lane's own req() helper from publish-to-project.py (anon key
already embedded there). Idempotent: GET first on (project_id, item_key);
insert only if absent; then GET read-back and print the row.
State is `verifying` — a doer cannot file done_proven.
"""
import importlib.util
import json
from datetime import datetime, timezone

PI = "/home/hatch/workspace/project-intelligence"
spec = importlib.util.spec_from_file_location(
    "publish_to_project", PI + "/publish-to-project.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
req = mod.req

PROJECT_ID = "a554e536-66a6-4808-8c36-988f13d9f394"
KEY = "team3-fix20-maker-rebase"

existing = req("GET", f"/work_items?project_id=eq.{PROJECT_ID}&item_key=eq.{KEY}")
print("existing rows:", len(existing))
if not existing:
    now = datetime.now(timezone.utc).isoformat()
    row = {
        "project_id": PROJECT_ID,
        "item_key": KEY,
        "title": "FIX20 Maker — REBASE on fix19t3, staged and probed (9/9/9, no PASS claim)",
        "detail": "Maker, Team 3 fix20 Walkthrough. Staged https://official-walkthrough-fix20.nayapower.workers.dev/ — portal 47,004,272 B sha 4efaa14b12ea5a2ab0334b47ed972ebf303c25d7dfd1223a92ec18cd546e82fe; worker 47,345,399 B sha 1c5a90aac53f95c58287affe7482e06a6645ef3f76c9c582e2fc22d3afdef65b. Base fix19t3 (47,002,490 B sha be30354c). Rebase answers the coordinator's base finding and the fix20 scorer GOES BACK 8.5/9.0/9.0 on the living-orb L1 bytes (D-20-1 clipped entrance, R-20-1 guard+nudge regression): R44 door x3, D-A clamp floor 17px, D-A FIT (N 110->95px, Enter tracking .18em->.06em), D-C X z-index, D-19-1 face gate. Full verify probe (identity fix20chk2t3, 60 events, PROBE_ALL_DONE): entrance whole at 390 (17px/17px, clearance 23px) and 1440 (17px/17.6px, clearance 158px); guard navigates, no fallthrough; X closes 1s/3s/5s; face hidden on connect+motto; favorites Rock+Jazz saved; walk 26/26, city Toronto, skills Technology->AI; end screen two buttons; W-5 scroll-to-reach at 751; pricing + R44 Hub land; Vault 23 rows IB-VAULT-fix20chk2t3-0..22 one burst 23:01:07-23:01:09Z; 0 JS pageerrors. Section 11: 0 FAILs, 7 pre-existing warnings. Vault SB-2173. Parallel fix21 rebase in flight by another seat (different bytes) — captain's ruling owed on which rebase lands.",
        "state": "verifying",
        "evidence_url": "https://official-walkthrough-fix20.nayapower.workers.dev/",
        "priority": 1000,
        "owner_seat": "team3-maker-fix20",
        "maker_seat": "team3-maker-fix20",
        "prover_seat": None,
        "next_action": "Scorer verdict on the rebase bytes, then captain's eye walk (phone 390 first)",
        "blocker": None,
        "notes": "Staged only, nothing live, nothing to Shawn. Maker 9/9/9 — below the 9.5+ preferred bar; scorer decides.",
        "last_actor_seat": "team3-maker-fix20",
        "updated_at": now,
    }
    req("POST", "/work_items?on_conflict=project_id,item_key",
        body=[row], prefer="resolution=merge-duplicates")
    print("inserted")

readback = req("GET", f"/work_items?project_id=eq.{PROJECT_ID}&item_key=eq.{KEY}")
print("read-back rows:", len(readback))
for r in readback:
    print(json.dumps({k: r.get(k) for k in
                      ("id", "item_key", "title", "state",
                       "next_action", "last_actor_seat", "updated_at")},
                     indent=2))
