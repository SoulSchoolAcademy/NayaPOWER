# SN-4942 — The Anatomy of the Smart Ledger

SN-4942 · ANATOMY / SMART LEDGER

**Created:** 2026-12-04T20:05:00Z

## Hook

The Smart Ledger is the book of the network — every action recorded the moment it happens, chained so it cannot be quietly rewritten, and rewarded by one locked table.

## In a Nutshell

The Smart Ledger is the book of the network — every action recorded the moment it happens, chained so it cannot be quietly rewritten, and rewarded by one locked table. Each citizen has one book: every entry carries its own fingerprint, the fingerprint of the entry before it, and its place in the chain, so nothing can be altered, removed, or inserted after the fact without breaking the chain visibly where it happened. Points live here and nowhere else: Smart Note 35, World, Business, or Personal 25, Share 20, Story, Page, or Project 15, Post 10, Note 5, Comment 5, Rate 5, Like 1.

## Human

Do something here — write a note, share a post, build a world — and it counts, immediately, in a book you can trust because the book itself proves it hasn't been tampered with. Your Dashboard shows you the picture of that book, and the Leaderboard shows your standing. On 2026-12-04 the Ledger wrote its first proven POINTS row: a test citizen's note earned 5 points through the new identity bridge, and the balance read back exactly right — the circuit works end to end, and what remains is wiring the other rewarded actions at their surfaces.

## Child Note

The Ledger is the scorebook that never lies. Every time you do something, the scorekeeper writes it down and puts a special stamp on it that links to the stamp before — so nobody can sneak in and change a page later. Your points are all in the scorebook, added up fair and square.

## Grandma Note

It's the household account book, dear, kept in ink, every entry dated and ruled off — the kind of book a family could trust for fifty years. Only this book seals each line to the one before it with mathematics, so a changed line would show like a torn page. What's written is written, and everyone can check.

## Naya Note

Live shape, verified 2026-12-04: table `nayanet_smart_ledger` — 442 rows, 22 per-owner chains, 0 link breaks, the hash recipe reproducing stored hashes exactly. The points layer is built and rehearsed: `naya_record_points`, `naya_points_balance`, `naya_record_action_points`, and the governed reward table `naya_reward_for` — read straight out of the live engine today (smart_note → 35, world → 25, share → 20, like → 1). The identity keying that blocked everything was ruled and built today: alias-first citizens now reach the book through `person_identities` and its alias bridge, checker-passed 9/10, and the first POINTS row landed with its balance read back. Graded 45% at scorecard time — the lowest of the twelve, because at grading, zero of the eleven rewarded actions fired from a surface; the first firing is now proven, and wiring the remaining actions is the build.

## What It Means

The Ledger is the data; the Stats are the picture. It does not guess and it does not forget. A movement of zero is refused — a ledger movement is never zero — and recording the same action twice lands it once. Every number a citizen sees anywhere can be traced back through this book to the real event that earned it.

## What's In It For You

Your contribution is recorded and rewarded the moment it happens, and your standing is provable — not a number someone typed, but a sum the book itself vouches for. When the wiring completes, you will watch your points climb live, in your pill and your Dashboard, from the one true balance.

## What It's Not

It is not a blockchain — Shawn's word-law (SN-2457) is explicit: an intelligent chain of actions in a network, a hub of ledgers, never that word on official surfaces. It is not a wallet and holds no money. And today it is not yet the live source of the Hub's points pill or the Dashboard's numbers — those still read computed or on-device figures until the balance wiring lands, and this note says so plainly.

## Why It Matters

Trust and reward are the same system here. A network that asks people to contribute must prove what their contribution earned, in a record nobody can quietly edit — including us. The Ledger is also the keystone of the wiring frontier: feed ranking by points, the pill, and the Dashboard all wait on this book being read, which is why its identity keying was the day's first unblocking tap.

## How It Connects

Every surface that rewards action will call the Ledger at the moment of action — the Hub composer and ADD menu, board actions, shares and likes. Its picture is drawn by Smart Stats (SN-4945), whose Leaderboard is the Ledger's face; its per-citizen books are keyed to the identities the Vault holds (SN-4938); and its record of the day is what the Calendar (SN-4944) will one day show standing in that day.

## How to Apply

Write points at the moment of action, through `naya_record_action_points` only — never let a surface hard-code its own numbers; the table is governed in the Ledger. Read balances from `naya_points_balance`, never from a device copy. And keep the chain checkable: if a proof cannot reproduce the hashes, the book is not proven, whatever the row count says.
