# SN-4946 — The Anatomy of Smart Links

SN-4946 · ANATOMY / SMART LINKS

**Created:** 2026-12-04T20:05:00Z

## Hook

A Smart Link is any URL made countable — paste a link anywhere, and every click on it is counted per link, per day, yours to read in Smart Stats.

## In a Nutshell

A Smart Link is any URL made countable — paste a link anywhere, and every click on it is counted per link, per day, yours to read in Smart Stats. The link does not change where it goes; it changes what its owner learns. Two of the network's most important links are Smart Links by birth: your ambassador link, created the instant you enter your name, and the link buttons on your Hub cover — each one labelled by you, each one counted like any other.

## Human

You stop guessing which of your links works. Your website, your video, your page anywhere on the internet — make it a Smart Link and you know: this link, this many clicks, this day. The visitor still lands exactly where the link always pointed; the only difference is that you can see it happen. At the last checker read, 1,914 clicks stood counted across the flagship's links, reconciling exactly with the Dashboard's sum.

## Child Note

A Smart Link is a door with a counter over it. Every time someone walks through, click, the counter goes up by one — and at the end of the day you can see how many people came through each door. The doors still open to the same places; now you just know which doors people love.

## Grandma Note

It's the shop bell, dear — the little bell over the door that rings when a customer comes in. Only this bell keeps a tidy notebook beside it: which door, how many rings, which day. You always knew a busy day by feel; now you know it by count, and you can check the notebook any time.

## Naya Note

Live shape, verified 2026-12-04: `smart_links` and `smart_link_daily_stats` in the store, with the route reconciler keeping routes minted — and its watchdog restored today as a scheduled job on a 15-minute cadence, checker-passed 9/10 with kill-and-recovery proven inside one cycle. The chain passed its independent checker at 8/10: a fresh citizen's walked links landed in the Vault and in `smart_links`, rendered as her Hub buttons, a click landed and counted 1 to 2, and the Dashboard rendered the sum. Graded 85%. Named remainders: clearing a link slot does not yet remove its `smart_links` row (deletion is Shawn's gate), and per-day link stats inside the Calendar are specified, not built.

## What It Means

Smart Links is the network's bridge to the rest of the internet: everything a citizen has outside NayaNET — their site, their socials, their shop — becomes measurable inside it. Clicks themselves earn no points in the locked table; the table rewards creation and sharing, and the Smart Link is the instrument sharing travels on. The ambassador system rides on its back: attribution begins at name entry, not at the first invite.

## What's In It For You

You know what works. Share a link anywhere — a post, a profile, another platform — and its clicks are counted home. Your ambassador link is tracked from the second it exists, so the people you bring in are credited to you without you keeping any records at all.

## What It's Not

It is not a link shortener with vanity metrics, and it does not change a link's destination or wrap it in an interstitial. It is not yet self-healing in every corner: the claim worker's inline mint still fails on a stale secret, and the system works via the reconciler, as designed — the remainder is named, not smoothed over.

## Why It Matters

Links are how a citizen's world reaches people, and unmeasured reach is just hope. Smart Links turns hope into a count, per link per day, feeding the Dashboard's truth and the ambassador's credit. It is also a small proof of the system's character: a click is recorded against the right link, the right citizen, and the right day — or the count is not published.

## How It Connects

Minted in the walk's Links step and in the Dashboard's My Smart Link board (SN-4945); counted into `smart_link_daily_stats` and pictured in Smart Stats; carried on every cover and under the Hub's Naya Power button; and it is the instrument Smart Invite (SN-4948) shares by. The Calendar (SN-4944) will read its per-day stats when that build lands.

## How to Apply

Mint through the contract and let the reconciler keep the routes; never hand-count a click. When a surface shows a click figure, it must reconcile to `smart_link_daily_stats` or it does not ship. And respect the deletion gate: a cleared slot's row is removed only under Shawn's word, never as a side effect.
