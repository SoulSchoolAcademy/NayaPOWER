# SN-4939 — The Anatomy of the Auto Organizer

SN-4939 · ANATOMY / AUTO ORGANIZER

**Created:** 2026-12-04T20:05:00Z

## Hook

The Auto Organizer files everything by kind, by who already knows it, and by what its words suggest — so a hundred notes become ten tidy shelves instead of one endless scroll.

## In a Nutshell

The Auto Organizer files everything by kind, by who already knows it, and by what its words suggest — so a hundred notes become ten tidy shelves instead of one endless scroll. It is an engine with no screen: a citizen never opens it; they open their Hub or Mail and find their world already arranged. It organizes three things — content, people, and the inside of the Vault — by default, with a visible review shelf instead of invented drawers, and categories that are only ever born from a human's word or a human-confirmed pattern.

## Human

The first organizer, built in November, guessed categories out of a note's own words and filed nonsense — a heartbeat test under a category chewed from its own title. The Ultimate Organizer replaced it on 2026-12-04: it first asks what kind of thing it is holding, then who already knows about it, then what its words suggest, and only then files it — and a person can see, rename, or move anything it files. Its layered decider went live the same day, and its learning loop ran live for the first time since mid-November, learning 233 categories with zero drift.

## Child Note

Imagine a helper who puts every toy, book, and picture you bring home onto the right shelf without being asked — and if you don't like the shelf, you just say so and they move it. You never have to tidy up. That's the Organizer.

## Grandma Note

It's the good housekeeper, dear — the one who knows the linen goes in the linen press and the letters in the letter drawer, and keeps a list on the door so you can check her work. She learns how your house runs by watching how you file things yourself. And she never invents a drawer with a silly name just to have somewhere to put something.

## Naya Note

Live shape, verified 2026-12-04: the front door is `naya_organize_note(...)` with `naya_note_filing`, `naya_note_categories`, and `naya_category_prototypes` in the schema; filings land decided by `judgment` and `shared`; the deterministic fallback scores 47.9% top-choice and 65% top-two on hold-out, against 11.3% for the old approach. A real scorer defect — Postgres `least()` swallowing NULLs — was caught by the lane's own adversarial probe and fixed the same day. Graded 70%: the Layer-4 judgment layer is unexercised, the learn pass is not yet scheduled, and the Hub feed does not yet read its filings — the schema packet's topic column, landed today, is what unblocks that last one.

## What It Means

Organization is a default, not a chore the citizen performs. Category, then topic, then subtopic — vehicle is the category, Mercedes and Honda are topics, the models are subtopics — and a note gets one home plus honest links to its other shelves, because one thing can honestly belong in two places. Smart Tabs are simply this engine's face: a tab is a category holder, and tapping it pulls only that category.

## What's In It For You

You never file anything by hand unless you want to. Anything you have ever saved is findable in seconds, under a name you yourself would give it. And you are never stuck with the machine's choice: re-file a note, make your own category, or just tell Naya "put all these in this category" and she makes the tab and files them.

## What It's Not

It is not a page, not a folder tree you maintain, and not the old word-guessing organizer — that one is retired, and its failure is the reason categories here are governed: born from a human's word or a confirmed pattern, never invented from a title. It also does not yet organize everything it should: citizen-made content is barely categorized today, and that gap is named, not hidden.

## Why It Matters

Without the Organizer, the Feed is a scroll and the Vault is a pile; with it, both become shelves. It is also the engine that makes the collective smarter: one citizen's filing teaches the shelves for everyone, through prototypes learned from human filing. Every other surface's calm — tabs that make sense, lists that group people rightly — is this engine's work.

## How It Connects

It reads the Vault (SN-4938) and files back into it; its filings are the Feed's Smart Tabs (SN-4941); a connection's category in Mail and Smart Lists is its work (SN-4943); Match (SN-4940) surfaces people by the same categories; and its full design is anatomized separately as the Ultimate Organizer (SN-4952).

## How to Apply

File by the layers, in order: kind first, then who knows, then words — and when unsure, put it on the review shelf rather than inventing a drawer. Treat every citizen correction as training data. And when the algorithm changes, update its anatomy in the same pass; the document and the code are one thing in two forms.
