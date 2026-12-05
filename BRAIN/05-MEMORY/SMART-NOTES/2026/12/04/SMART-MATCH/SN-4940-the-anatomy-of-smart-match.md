# SN-4940 — The Anatomy of Smart Match

SN-4940 · ANATOMY / SMART MATCH

**Created:** 2026-12-04T20:05:00Z

## Hook

Smart Match plays a master game of match — it reads your world, finds the people who belong in it, and shows you the percentage and the reasons, never a match in the dark.

## In a Nutshell

Smart Match plays a master game of match — it reads your world, finds the people who belong in it, and shows you the percentage and the reasons, never a match in the dark. It is the third engine: the Vault remembers, the Organizer files, and Match finds what — and who — goes together. It is privacy-gated by law: set yourself unfindable in Settings and you simply do not appear, and nobody is ever matched against their will.

## Human

You never have to hunt for your people. The moment your world exists — your walk answers, your topics, what you are building and what you are looking for — Match scores the other citizens against it and puts the best fits in front of you with a percentage and the reasons underneath. Connection then happens by action: message someone, click Connect on their profile, or join their world, and you are connected, categorized by where the connection came from.

## Child Note

Match is the friend who knows everybody at the party. She listens to what you like and what you're making, and then she says, "You should meet this person — you both love the same things." And if you tell her you don't want to meet anyone today, she doesn't introduce you to anybody. That's Match.

## Grandma Note

It's the good matchmaker of the old village, dear — the one who knew everyone's trade, everyone's family, everyone's hopes, and made introductions that made sense. Only this one shows her working: here's the match, here's the percentage, here's why. No whispers, no pressure, and if you've said you want to be left alone, she leaves you alone.

## Naya Note

Live shape, verified 2026-12-04: the gated path runs in worker `naya-welcome` (`gatedMatchesFor`) with the `sm_*` SQL family in the schema, parity-proven against the Python source of truth; switched on since 2026-12-02 — a test citizen drew 12 matches through the gate, top 80%, with refusals proven both directions. Two of three tuning defects were fixed and re-verified live today (the empty-field crash now returns a clean 0; the two-letter blindness is cured — the topic "AI" scores). Graded 60%: calibration is provisional, the pool is mostly test records, and matches do not yet appear inside the Hub feed — that presence, connection-on-action triggers, and category filing at connect time are the builds owed.

## What It Means

Matching is a reading of the citizen's own Vault record — their words about themselves — not a scrape of their behaviour. The percentage is a promise with its reasons attached, so a citizen can judge the match instead of trusting it. And the Connection Law governs the whole engine: people find you by likeness, the higher the percentage the more you surface in their feeds and sidebars, and search stays open by topic or location, by alias only — never a public real profile.

## What's In It For You

The right people are already there when you arrive — no hunting, no cold outreach, no shouting into a crowd. You see why each person is suggested, and you choose. Your privacy choices are honoured by the gate itself, not by a policy page: unfindable means unfindable.

## What It's Not

It is not the mail system's sender matching (`smart_mail_thread_sender_match` is a separate, sealed function), not the applicability matcher for intelligent blocks, and not a dating mechanic — it matches citizens to citizens, and by design citizens to content. It is also not finished: it does not yet order the feed, and claiming otherwise would be inventing a mechanism that is still law, not code.

## Why It Matters

A network's value is who it brings together. Match is the reason a citizen's world fills with the right people instead of random ones, and the reason contribution compounds: the more honestly a citizen describes their world, the better the introductions. It is also a trust engine — reasons shown, refusals honoured — in a system that asks citizens to be findable.

## How It Connects

Match reads the Vault (SN-4938) and honours the gates set in Settings (SN-4947); its percentages ride the person cards in the Hub feed (SN-4941) and the contacts panel in Mail (SN-4943); the connections it causes are filed by the Organizer (SN-4939) into Smart Lists; and its engine-room view is shared with the Vault and Organizer in the Three Engines (SN-4951).

## How to Apply

Score from the citizen's own words, show the percentage with its reasons, and let the gate refuse cleanly in both directions. Never surface a person their settings have hidden. When a match leads to action — a message, a Connect, a join — that action is the connection, and it gets filed at that moment, not later.
