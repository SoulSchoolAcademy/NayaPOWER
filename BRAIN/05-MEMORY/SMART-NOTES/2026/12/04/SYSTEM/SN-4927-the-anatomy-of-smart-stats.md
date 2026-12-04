# SN-4927 — The Anatomy of Smart Stats — The Smart Dashboard

**Filed:** 2026-12-04 · **Source:** the official anatomy, locked in by Shawn's order 2026-12-04 · **Space:** `the-anatomy-of-smart-stats` · **Full document:** `~/workspace/team-nitro/engine-anatomies-20261204/THE-ANATOMY-OF-SMART-STATS.md`

## In a Nutshell

- The Ledger is the data, the Stats are the picture — Smart Stats (the Smart Dashboard, both names the same thing) is where a citizen sees their numbers: the gauge, their points, their links' clicks and joins, their standing. Money means joins only.
- The own-numbers fix is live (2026-12-04): the page reads the alias in its own address — a fresh citizen sees their true 0 / 0 / 0, never another record's numbers.
- Honest state, 2026-12-04: fix35 live and checker-passed; a Leaderboard board was built today on the Dashboard side while the live database still holds no leaderboard object — its numbers are computed from the source tables, exactly as the board itself states.

## Hook

The Ledger is the data, the Stats are the picture.

## The Anatomy (the official document, whole)

# THE ANATOMY OF SMART STATS — THE SMART DASHBOARD

**A major component of the Smart App Network — locked in by Shawn's order, 2026-12-04.** The Smart Dashboard — **"Smart Stats" for short; both names, the same thing** — gets its own anatomy and its own chapter in *The Anatomy of Naya*.

> **THE STANDING RULE:** **the Space is the record; the live page is where it runs.** Live today at **dashboard.nayanet.app/\<your name\>** (fix35, plus the own-numbers fix of 2026-12-04). The law that governs it (SN-3726): **the Ledger is the data, the Stats are the picture.** Written for two audiences — the team, and the citizen. Built, partial, and not-built are stated plainly.

**Version 1.0 — 2026-12-04.**

## WHAT THIS MEANS FOR YOU

This is where you see your numbers — yours, nobody else's. The gauge and the figures that say what your world is doing: your points, your links' clicks, your standing. Open it and the picture is just true. That's Smart Stats: your numbers, pictured honestly.

## 1. WHAT IT IS

Smart Stats is the **picture of the Ledger**. The Smart Ledger keeps the book — every action, every point, every click, written and sealed. Smart Stats is where that book becomes something a person can *see*: the gauge front and centre, big; your numbers from the Ledger; your Smart Link stats; and the Leaderboard, the Ledger's face, ranked by the points the system can prove today (computed from the source tables until the Ledger's wiring lands — §4 states it plainly). One rule governs every figure on it: **money means joins only** — the money numbers count people who joined, nothing else dressed up as money.

## 2. HOW IT WORKS

- **The gauge** sits front and centre — the citizen's standing at a glance, a real object, not a chart pasted on a page.
- **Your numbers, from the book.** The page reads the alias in its own address and shows *that* citizen's record: since the own-numbers fix of 2026-12-04, a fresh citizen sees their true **0 / 0 / 0**, and a citizen with history sees their own — the page no longer shows anyone the flagship record's numbers (the defect that fix removed, at the root: the page had never read its own address).
- **Smart Link stats.** Every Smart Link's clicks — per link, per day — are counted in `smart_link_daily_stats` and pictured here, including the board where a citizen creates and reads their own Smart Link.
- **The Leaderboard** — one button; top 5, 10 or 25, the citizen's choice; by area or topic; always opening on where *that* citizen scores highest. **Built and live in the Dashboard today** (fix37; independent checker PASS for function, 2026-12-04); specified in full in the Ledger's anatomy. Its numbers are computed from the source tables until the Ledger's points wiring lands (§4).

## 3. HOW IT CONNECTS

Smart Stats reads three sources: the **Smart Ledger** (points and standing — its reason to exist), **Smart Links** (click stats, per link per day), and the citizen's own **Vault** record (the alias in the address keys everything). It writes nothing to the book; it is a picture, and a picture that edited its own numbers would be a lie — so it never does.

## 4. THE HONEST STATE — 2026-12-04

- **Built and live:** fix35 at dashboard.nayanet.app — real-object orbs, digit tiles inside their orbs, no collisions at phone or desktop (independent checker PASS 8/10 on the build). The **own-numbers fix is live** (2026-12-04): the page reads its own address's alias; a fresh citizen's true zeros render; the second leak found in the same path (a cache seeding visitors with the flagship's numbers) was sealed in the same fix.
- **Partial:** the Dashboard's settled numbers still come through a cache/snapshot path rather than reading the Ledger's live balance function (`naya_points_balance`, built today) — because **the Ledger as one book is still being built**: the points layer landed in the engine today, no citizen action writes points yet, and no live POINTS row exists. Smart Stats will read the live book when the wiring lands; until then it says so.
- **The Leaderboard:** specified in full in the Ledger anatomy (top 5/10/25, citizen's choice, opens showcasing where that citizen scores highest). A Leaderboard board was built today on the Dashboard side; in the live **database**, re-verified by this lane on 2026-12-04, there is still no leaderboard table or function — so its numbers are computed from the source tables, exactly as the board itself states. The two statements are both true: the board exists; the book underneath it is still being built.
- **Presentation:** the SAVES drill's pink (`#ff4fd8`) was killed in the fix38b seam — independent checker PASS on the rebase (fresh live bytes matched, seam-only diff, zero pink/magenta hits rendered at phone width). The corrected build is a staged candidate; **live promotion is Shawn's tap.** The same lane's other targets (a duplicated "40%" gauge label, a clipped Leaderboard search field) ride with it.

## 5. WHERE IT LIVES

Supabase project `dahisasgpfvziswqvmvm`: `smart_link_daily_stats` (clicks **and joins** counted per link per day — live and counting; the joins column is how Smart Stats honours "money means joins only"), the Ledger's `nayanet_smart_ledger` + `naya_points_balance` (the book it will read live), and the citizen's `hub_smart_notes` Vault rows (the alias's own record). The page itself is the Cloudflare worker `naya-dashboard-universal`.

## 6. VERSION RECORD

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-04 | The official anatomy, locked in: Smart Stats = the Smart Dashboard, the picture of the Ledger; the gauge, the own-numbers fix, link stats, and the honest gaps (live-Ledger reading; the Leaderboard). |
| 1.1 | 2026-12-04 | Accuracy corrections (Anatomy Scorecard lane): §1/§2 no longer present the Leaderboard as merely "specified" — it is built and live (fix37, checker PASS for function); its numbers are computed from source tables until the Ledger wiring lands. §4 gains the presentation state: the SAVES-pink kill (fix38b) checker-PASSED on the rebase, staged candidate, live promotion is Shawn's tap. |

*The Ledger is the data. The Stats are the picture. And the picture is yours.*

