# SN-4923 — The Anatomy of the Smart Ledger

**Filed:** 2026-12-04 · **Source:** the official anatomy, locked in by Shawn's order 2026-12-04 · **Space:** `the-anatomy-of-the-smart-ledger` · **Full document:** `~/workspace/team-nitro/engine-anatomies-20261204/THE-ANATOMY-OF-THE-SMART-LEDGER.md`

## In a Nutshell

- Your contribution, recorded and rewarded — every action and every point is written the instant it happens into a sealed chain: Smart Note 35, a world 25, a share 20, a like 1, by Shawn's locked table.
- The chain is verified live: 442 rows, 22 per-owner chains, zero link breaks, and the points table read back from the engine itself today, exactly as locked.
- Honest state, 2026-12-04: points landing from real citizen actions is specified, not yet live — no surface is wired and one identity-keying ruling is owed; the Dashboard Leaderboard is built and live (fix37), its numbers computed from the source tables until the points wiring lands.

## Hook

Your contribution, recorded and rewarded.

## The Anatomy (the official document, whole)

# THE ANATOMY OF THE SMART LEDGER

**The official anatomy — locked in by Shawn's order, 2026-12-04.** The Smart Ledger is the fourth engine. This anatomy is a NEW write: the Ledger had chapters and notes before, never its own anatomy. It is published as a Space in the sidebar so it can always be referred back to and reviewed.

> **THE STANDING RULE:** **the Space is the record; Supabase is where the algorithm lives.** Everything below was grounded in the live system first, on 2026-12-04: the live schema of project `dahisasgpfvziswqvmvm` read through the OpenAPI spec via `sb-api`, this lane's own live executions of the Ledger's reward function today, and the algorithms-to-ten owner lane's Round 2 verification of the chain itself. Where the Ledger as designed and the Ledger as it stands today differ, this document says so in those words: **specified, not built.**

**Version 1.0 — 2026-12-04.**

---

## WHAT THIS MEANS FOR YOU

Every action you take here counts — and you can watch it count. Create something, share something, contribute something, and your points rise the moment you act, written into a book that can't be quietly rewritten. Your Dashboard shows you the picture of it, and the Leaderboard shows your standing. That's the Smart Ledger: your contribution, recorded and rewarded.

## 1. WHAT IT IS — THE BOOK OF THE NETWORK

The Smart Ledger is the book where **every action in the network and every point is recorded**. Nobody moves in or out of the network without a positive and a negative value against their name — that is how the whole system runs, and the Ledger is where it is written down.

It is what keeps the system **safe**: a record that cannot be quietly rewritten is a record that can be trusted. And it is what makes the network **rewarding**: every action a citizen takes is rewarded, the reward is written the instant it happens, and the citizen watches their points climb live-time.

One correction, because people ask — Shawn's word-law (SN-2457): **the Smart Ledger is NOT a blockchain.** It is a hub of intelligent blocks — a collective chain intelligent network with many ledgers of data going through one Smart Ledger, a hub of ledgers of information. It has some of the same functions — once written, a record stays written — but it is not a blockchain in the traditional sense, and the word is never used for it on official surfaces. Say it for what it actually is: **an intelligent chain of actions in a network.**

And the companion truth (SN-3726): **the Ledger is the data; the Stats are the picture.** The Ledger does not guess and it does not forget — it is the record. The Dashboard and the Calendar take that record and show it as gauges, charts and numbers a citizen can read at a glance. Every number they see can be traced back to the real event. Nothing invented, nothing hidden.

## 2. HOW IT WORKS

### 2.1 The chain — one book, per citizen, sealed by mathematics

The Ledger's table is **`nayanet_smart_ledger`**. Every entry is an intelligent block in a chain: each row carries its own fingerprint (`event_hash`), the fingerprint of the entry before it (`previous_chain_hash`), and its place in the chain (`chain_seq`) — so an entry cannot be altered, removed, or inserted after the fact without breaking the chain where it happened, visibly. Each entry also carries who acted (`actor_id`), whose book it lands in (`owner_id`), what happened (`event_type`), when (`event_at`), where it came from (`source_table`, `source_id`), its `value` and `outcome`, its evidence (`evidence_refs`, `verification`), and its privacy class.

**Verified live (owner lane, 2026-12-04, service-level probe):** the table holds **442 rows in 22 per-owner chains, with 0 link breaks** — and the hash recipe reproduces the stored hashes exactly, so the chain is not decoration; it is checkable, and it checks out. (An ordinary read through the public key returns no rows — the book is sealed to outsiders, which is correct behaviour for the network's record. The counts above come from the owner lane's verified probe, not from a public read.)

### 2.2 The points layer — new today

Until today, the Ledger's 442 rows were almost entirely the team's own execution receipts — proof-of-work records from building the system. **No points event existed. Points lived nowhere.** That changed on 2026-12-04 (owner lane, migration 04 + 06, under Shawn's tap):

- **`naya_record_points`** — the writer for signed point movements. It writes through the Ledger's own engine writer, as entries of type `POINTS` with the value `{points, reason}`. A movement of zero is refused — *a ledger movement is never zero.* Idempotency and chaining are inherited from the engine writer: record the same action twice and it lands once.
- **`naya_points_balance(p_owner_id)`** — the reader. A citizen's balance is the sum of their settled POINTS entries — entries in a settled state (recorded, verified, qualified) count; blocked, failed, or superseded entries never settle and never count. This is the function the Hub points pill and the Dashboard are to read from.
- **`naya_record_action_points(owner, action, source_table, source_id)`** — the one door a surface calls at the moment of an action. It looks the action up in the reward table and records it. Unknown actions are refused.
- **`naya_reward_for(p_action)`** — the governed reward table itself, living in the Ledger so no surface hard-codes its own numbers. **Verified live by this lane today (2026-12-04), executed through `sb-api`:** `smart_note` → **35**, `world` → **25**, `share` → **20**, `like` → **1** — the head, the middle, and the foot of Shawn's table, read straight out of the live engine.

Rehearsal proof (owner lane, rolled-back transaction, so no test points pollute a real book): recording +50 and −20 for an existing owner produced a balance of **30**; a duplicate re-record was idempotent; an unknown owner reads 0. Recording all eleven rewarded actions produced a balance of **151** — the full table, summed.

### 2.3 Shawn's points table — LOCKED, 2026-12-04

Every action is rewarded. These are the values, in the Ledger, governed in one place:

| Action | Points |
|---|---|
| Smart Note | **35** |
| Create a World / Business / Personal | **25** |
| Share | **20** |
| Create a Story | **15** |
| Create a Page | **15** |
| Create a Project | **15** |
| Create a Post | **10** |
| Create a Note | **5** |
| Comment | **5** |
| Rate the Intelligence | **5** |
| Like | **1** |

His logic, recorded with the table: a note is 5 because it is only for you; a post is 10 because it is for others. Creating — a world, a story, a page, a project — is worth the most after the Smart Note itself, because creating is what the network is for.

### 2.4 Live-time — the reward you can watch

The design law: when a citizen takes an action, their points go up **the moment they act** — not in a nightly batch, not on a refresh they have to ask for. The door (`naya_record_action_points`) is built to be called at the moment of the action, with the action's own source named, and the balance function reads the settled sum immediately. The engine side of live-time is complete. The surface side — each page actually calling the door when its action happens — is the remaining wiring, named honestly in §5.

## 3. THE LEADERBOARD — THE LEDGER'S FACE IN THE DASHBOARD

The Leaderboard is where the Ledger becomes visible as standing. Shawn's spec, ruled 2026-12-04:

- **One Leaderboard button in the Dashboard.** Click it, and the boards open.
- **Ranked by real Ledger points**, citizens shown **by alias only** — never a public profile, never an email, never anything private.
- **Top 5 / Top 10 / Top 25 — the citizen chooses.** Any area, any topic: Canada, Kelowna, AI, whatever they care about.
- **It always opens showcasing where that citizen scores highest.** A new citizen genuinely sees themself at the top somewhere — the board finds the area or topic where they stand highest and opens there, so everybody is showcased on their best podium first.
- **Lists can be saved** — a leaderboard list can be kept as a Smart List.

**Its state, corrected 2026-12-04 (System Scorecard audit): BUILT AND LIVE.** The Leaderboard board is built and live in the Dashboard (fix37), independently checker-passed for function on 2026-12-04. What does NOT exist is a leaderboard table in the database — the board's numbers are computed from the source tables, as the board itself states. The board does **not** read `naya_points_balance` today: no citizen points exist in the book yet to read (§5). When the surface wiring lands and points flow, the balance function becomes the board's source; until then it computes from the source tables and says so on its face. The honest limit stands: until points land in the Ledger from real actions (§5), it is a true picture of a book still mostly unwritten.

## 4. HOW IT CONNECTS

- **To every surface — the write side.** Every action in the network is a Ledger event waiting to be written: the Hub composer's Smart Note, Post and Note; the ADD menu's World, Story, Page and Project; the board actions — Share, Like, Comment, Rate the Intelligence. Each surface calls the one door at the moment of the action, with its source named. One door, one table of values, no surface inventing its own numbers.
- **To the Dashboard — the read side.** The Dashboard is the Ledger's picture window: the gauge, the stat orbs, the citizen's points. Its click and join numbers today come from `smart_link_daily_stats` — a different, working record, not Ledger rows — and its points are to read from `naya_points_balance` once the wiring lands. (Corrected today: the Dashboard now keys its numbers to the citizen in its own address — a fresh citizen sees their own true zeros, not a flagship record's numbers.)
- **To the Calendar.** The Calendar reads the same day-by-day numbers — the Ledger's entries are dated, so a citizen's actions and points walk day by day with everything else in their world.
- **To the Vault.** The Vault is the citizen's brain; the Ledger is the network's book. A citizen's actions are remembered in their Vault as their life, and recorded in the Ledger as value. The two never substitute for each other: the Vault answers "what is true about this citizen," the Ledger answers "what has this citizen done, and what is it worth."
- **To Smart Match and the feeds.** Points are authority: the standing law is that more points means more weight — a citizen's posts carry more in the feeds as their Ledger grows. That half is law, not yet mechanism (see the Smart Feed's anatomy): today no feed reads the Ledger.
- **To safety.** Because every movement in and out carries a signed value in a sealed chain, the Ledger is the system's audit trail: what happened, who did it, what it was worth, and proof the record was not rewritten. That is what "the Ledger keeps the system safe" means in practice.

## 5. WHAT IS BUILT, WHAT IS PARTIAL, WHAT IS NOT BUILT — THE HONEST STATE, 2026-12-04

**Built and verified:**
- The chain itself: `nayanet_smart_ledger`, 442 rows, 22 per-owner chains, 0 link breaks, hash recipe reproducing stored hashes exactly. Its writer (`nayanet_record_ledger_event`, and the by-alias door `nayanet_record_ledger_event_by_alias`) is sound — definer, idempotent, owner-guarded.
- The points layer (today): `naya_record_points`, `naya_points_balance`, `naya_record_action_points`, `naya_reward_for` — all live, the reward table verified by execution today, the record-and-balance circuit rehearsal-proven end to end.
- Shawn's points table: locked, governed in the engine, one lookup for every surface.

**Partial:**
- **No live POINTS row has been written yet.** The blocker is named exactly: **identity keying.** The Ledger keys its owners by the auth system's user IDs; walk citizens are alias-first — a sealed identity with no auth account. The owner lane's recommendation is on record: authorize one test auth identity so the first persistent POINTS row and balance read can be proven live end-to-end, then bridge alias → auth owner where one exists. Writing points against a real citizen's chain waits on that ruling. It is the one real blocker between the points layer and live points.
- The team's own execution chain (`ledger_entries`, 31 rows, latest 2026-10-22) is a separate, older book — the team's receipts, not citizens' points. It is named here so the two are never confused; it is not part of this engine's citizen function.

**Not built:**
- **Zero of the eleven rewarded actions fires a Ledger entry today.** No page or worker calls any points writer — the Ledger's only historical writers are the receipt bridges. The per-surface wiring is page-lane work, named for the captain: Hub composer (Smart Note / Post / Note), ADD menu (World / Story / Page / Project), board actions (Share / Like / Comment / Rate the Intelligence) — each firing `naya_record_action_points` at the moment of the action — and the Hub points pill and Dashboard reading `naya_points_balance`.
- **The points pill does not read the Ledger yet.** Its history is a browser-storage read (`naya.points.total.v1` on the device); a fresh device showed 0 for a citizen with history — proven in the backend audit. Until the pill reads the balance function, the number on the Hub is not the Ledger's number.
- **A checker pass on the points layer is still owed.** The owner lane's maker score for the Ledger is 7/10 — engine sound, points layer built and rehearsed, held below ten by the unwritten first row and the unwired surfaces.

## 6. WHERE IT LIVES — THE EXACT OBJECTS (verified live, 2026-12-04)

In Supabase, project `dahisasgpfvziswqvmvm`:

| Object | What it is |
|---|---|
| `nayanet_smart_ledger` (`ledger_event_id, owner_id, actor_id, event_type, event_at, source_table, source_id, parent_ledger_event_id, previous_chain_hash, event_hash, chain_seq, value, outcome, evidence_refs, verification, privacy_classification, status, …`) | The book itself — 442 rows, 22 per-owner hash chains |
| `nayanet_record_ledger_event(...)` · `nayanet_record_ledger_event_by_alias(...)` | The engine's writers — idempotent, owner-guarded |
| `nayanet_smart_ledger_hash` | The chain's fingerprint recipe — reproduces stored hashes exactly |
| `naya_record_points` | The points writer — signed movements, zero refused, type `POINTS` |
| `naya_record_action_points` | The one door surfaces call at the moment of an action |
| `naya_reward_for(p_action)` | The governed reward table — Shawn's values, in the engine (verified by execution today) |
| `naya_points_balance(p_owner_id)` | The balance reader — settled POINTS summed; what the pill and Dashboard will read |
| `smart_link_daily_stats` | A different, working record — clicks and joins by day; the Dashboard's non-points numbers today. Not Ledger rows. |
| `ledger_entries` | The team's own execution chain (31 rows, latest 2026-10-22) — named so it is never confused with citizens' points |

## 7. WHAT IT IS FOR

A network where value moves must be able to prove its movements. The Ledger exists so that **nothing is worth anything unless it is written, and everything written can be trusted**: a citizen's points are not a number a page made up, but the sum of a sealed chain of their own actions; a citizen's standing on the Leaderboard is not a ranking somebody arranged, but the book read aloud. It rewards the behaviour the network lives on — creating, sharing, contributing intelligence — the instant it happens, in the open, where the citizen can watch it climb. And it keeps the whole system safe, because a book that cannot be quietly rewritten is a book nobody has to take on faith.

**The Ledger is the data. The Stats are the picture. The citizen acts, and the book remembers.**

## 8. VERSION RECORD

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-04 | The official anatomy, written new and locked in: the chain verified (442 rows, 22 chains, 0 breaks), the points layer built the same day with Shawn's locked table verified live by execution, the Leaderboard specified in full — and the honest state stated in the ruled words: points landing in the Ledger from real actions is **specified and engine-ready, not yet live**, blocked on the identity-keying ruling and the per-surface wiring. |
| 1.1 | 2026-12-04 | Accuracy correction (System Scorecard audit): the Leaderboard board is built and live in the Dashboard (fix37, checker-passed 2026-12-04) — §3 and the honest state corrected. There is no leaderboard table; its numbers are computed from the source tables. |
| 1.2 | 2026-12-04 | Accuracy correction (Anatomy Scorecard lane): §3 carried a sentence claiming the board "reads `naya_points_balance` across citizens" — contradicting §3 itself, §4, and the Smart Stats anatomy. Corrected: the board does not read the balance function today; it computes from the source tables until the wiring lands. |

