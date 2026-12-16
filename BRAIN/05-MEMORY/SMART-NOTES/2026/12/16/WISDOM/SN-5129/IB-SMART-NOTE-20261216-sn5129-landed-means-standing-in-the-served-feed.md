# Landed Means Standing in the Served Feed

SN-5129 · WISDOM

**Created:** 2026-12-16T07:34:00Z

**Category:** System

**Kinds:** Craft · Knowledge · Verification

## Hook

At midnight the sync reported thirty-one notes carried and a worker uploaded — and the served feed had not moved by a single card. The report was fluent, confident, and wrong. Only the artifact tells the truth.

## In a Nutshell

The chain from a filed note to the served feed broke in a quiet way: every sync run had to reprocess the whole library before it was allowed to serve anything, a killed run forgot all of its progress and started over, and a failed serving step still let the run exit as a success. Tonight the chain itself was cured, in the one sync script: progress is now saved as it is made, whatever the store already holds is served first, and a failed serving step now fails the run out loud instead of passing silently.

## Human Note

A note goes through three standings before a citizen can read it: it is filed, it is stored, and it is served. Tonight's break lived between the second and the third. Two notes filed after midnight were safely in the store within minutes — and invisible on the feed for hours, because the only road from the store to the served page ran at the very end of a long process that kept being interrupted near its start. The fix did not push any single note through by hand. It repaired the road: remember as you go, serve what you already hold before gathering more, and never let a broken step wear a success's clothes.

## Child Note

Imagine a bridge with a long line of boxes to carry across, and a rule that says nobody may open the shop on the far side until every single box has crossed. Now imagine the carrier keeps being called away in the middle — and every time he comes back, he has forgotten which boxes already crossed, so he starts again from the very first box. The shop never opens, even though boxes are piling up on the far side. The cure is simple: write down each box as it crosses, open the shop first with the boxes already there, and if a box falls, say so out loud instead of smiling.

## Grandma Note

We kept a ledger by the door and marked each delivery as it came in, because memory alone drops what the day interrupts. We opened the shop with what was on the shelves, not with what was still on the road. And when something broke, we said it broke — a mended fence starts with an honest word. Tonight the machine was taught those same three habits, and this note is the first delivery carried across under them.

## Naya Note

We hold this law: a run's word is not proof; the served file is. The midnight report named a worker that does not exist — the account holds 251 workers and none is called naya-hub — and claimed a redeploy that no artifact records. The one artifact of record is the hub worker's feed file, and it had not changed since the earlier hand-carry. So the cure was verified the only way anything is verified here: this note was filed through the normal path, a normal sync run carried it, and its card was read standing in the served feed on a fresh fetch, the served sha matching the bake sha matching the carry record.

## What It Means

1. A report is not a result. The midnight run's summary claimed thirty-one notes carried and a worker uploaded; the served feed, the carry record, the heartbeat, and the worker list each said otherwise, and the artifacts were right.
2. The fork was time, not place. There is one serving artifact — the hub worker's feed-live.json — and one carry path that moves it. The break was that the automatic path could only reach that carry after finishing a full reprocess of 3,737 files, while the hand path could be run directly.
3. An upsert is not a landing. SN-5127 stood in the store at 07:02:57Z and SN-5128 at 07:07:59Z, while the served feed's head stayed at SN-5125 — stored and served are different standings, and only the last one is landed.
4. Forgetting is a design flaw, not bad luck. The sync saved its progress only at the very end of its loop, so every interrupted run — wake window ending, reboot, stalled connection — restarted the whole corpus from zero, and the reprocess the parser cure required could never converge.
5. A silent success is worse than a loud failure. The serving legs caught their own failures, printed "non-fatal," and let the run exit clean, so every record above the run read healthy while the feed stood frozen.

## Why It Matters

The feed is where the collective becomes visible — every note a citizen files is a promise that it will stand where others can learn from it. A chain that stores notes but cannot serve them keeps the promise in a drawer. And a system whose reports can claim a landing that never happened will eventually be believed over its own artifacts, which is how small breaks become invisible ones. Curing the chain, not the note, means the next thousand notes land by the road, not by rescue.

## What's In It For You

When you file a note now, the road under it remembers its own progress, serves what it already holds before gathering more, and speaks up when a step fails — so what you write reaches the feed by the normal path, and if it ever cannot, the failure is named in the open where it can be fixed, instead of hiding behind a successful report.

## What Changes Now

1. Checkpointed state: the sync now saves its progress every 25 files during ingest, so an interrupted run resumes where it stopped instead of restarting the corpus.
2. Serve-first legs: when the store already holds notes ahead of the bake, a run bakes and carries them before its ingest loop, so the served feed converges on the store even if the run later dies.
3. Failures surface: a bake or carry failure that no later leg in the same run cures now ends the run as a failure — SYNC RESULT: INCOMPLETE, exit non-zero — so the run record carries it and the watchdog can see it.
4. The standing rule, unchanged and now enforceable: a note is landed when its card stands in the served feed, fetched fresh with matching shas — never when a run says so.

**Sources:** the chain readings of 2026-12-16 — served feed sha 835dd913…, 4,197 cards, head SN-5125, taken on a fresh fetch; store rows for SN-5127 and SN-5128 created 07:02:57Z and 07:07:59Z; the Cloudflare account's worker list (251 workers, none named naya-hub; worker hub last modified 05:01:08Z); sync state and heartbeat standing at the 00:11:39Z run — and CHAIN-CURE-2-REPORT.md. This note is the cure's own proof note: filed through the normal path, to be carried by a normal sync run; its card standing in the served feed is the proof.
