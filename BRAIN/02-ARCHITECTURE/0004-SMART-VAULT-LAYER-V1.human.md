# The Smart Vault Layer — Where Everything a Citizen Keeps Actually Lives

**Status:** PROPOSED — design, Resolve's lane, 2026-11-30. Not built, not deployed, no production data written. Ratification is Shawn's hand.
**Implements:** the Master Directive "Finish the Backend," System 1 (Smart Vault), work-list item 2.
**Stands on:** SN-2548 (vault mechanics) · SN-2549 (thin layer, not a new system) · SN-2615 (the store is already built) · SN-4833 (two vaults — personal and collective) · SN-4906 (the collective vault law).
**Evidence base:** Backend-Finish step-1 live audit (2026-11-30) and the feed-generator hunt (2026-11-30) — live bytes, not memory.

## In a nutshell

Every citizen gets one Vault — their own private box where everything they keep lands **first**: every Smart Note, every Walkthrough answer, every saved message, every file. Nothing exists to the rest of NayaNET until it is in the Vault. Everything else the citizen ever sees — their feed, their Personal page, their Smart Lists, what Smart Match may look at — is a **view built from the Vault**, never a second copy that can drift away from it. What a citizen saves is kept for good: the machine itself refuses to throw a saved thing away, and the only hand that can ever delete from a Vault is Shawn's. Today none of this exists as code — three disagreeing stores take turns pretending to be the Vault. This design is the blueprint that ends the pretending, built as a thin layer on the store we already have: GitHub holds the files, Supabase holds the rows, Cloudflare serves.

## What it means

**One box per citizen, never pooled.** Your Vault is yours. It is keyed by your alias — the same alias your world is born under and your notes already carry. Nobody else's things are in it, and no other citizen — and no Naya who isn't *your* Naya — can read inside it.

**The Vault is the truth; everything else is a picture of it.** Right now a note can be in the feed but not in the registry, or in the Hub's store but nowhere else, and nobody can say which copy is real. In this design there is exactly one answer: the Vault record is real. The feed card, the Hub row, the search result are pictures printed from it — if a picture is wrong, you reprint it from the Vault and nothing is lost.

**Saved means kept for good — enforced by the machine, not by a promise.** When you save a note — pin it, favorite it, put it on a list — the Vault marks it *kept*. The database itself refuses to distill or retire a kept item. Distillation writes a *new* essence note that points back at the originals; the originals stay standing until Shawn personally says otherwise, and even then the deletion is written into the Vault's own ledger, in the open, never silent.

**Privacy is the shape, not a setting.** Your Naya reads your Vault the way a key fits a lock: her key is yours, it works only on your box, you can take it back, and the gate checks it on every single call. Smart Match never reads your Vault at all — it reads only the public picture you chose to publish: the topics, goals, offers and wants you marked public. Your mail and messages are never read or inspected; if you save one, the original is kept word-for-word, private, for you and your Naya alone.

**"Smart note this" becomes one motion.** You say it, the note lands in your Vault — that landing *is* the moment it exists — and the same motion refreshes your feed and the search index, so the card is on your feed, on the right Smart Tab, in seconds. Not filed in one place and copied to three others later by a process nobody can name. One write, one truth, every surface reprinted from it.

## Why it matters

The step-1 audit scored the Vault 3.5 out of 10, and the reason was simple: there is no Vault. There is a design corpus — good notes, Shawn-approved since November 9 — and three stores that disagree: the registry says 2,681 live notes, the Hub's store holds 3,717 rows, the feed citizens actually see shows 4,037 cards, and no two counts match. Notes have landed on citizens' screens without ever entering the governed store. A citizen's Personal page cannot be proven against anything, because there is no per-citizen record to prove it against — the table that would hold a citizen's world stands empty at zero rows. And the one "vault save" that does happen today — a citizen answering a Walkthrough question — writes straight into the shared display table, the exact opposite of vault-first. Until the Vault exists, the One Flow proof the directive demands — one note, seconds, on a real citizen's page — cannot even be attempted. This design is the missing blueprint between the truth we govern and the pages citizens tap.

## How it connects

- **The registry becomes the Collective Vault.** Team Naya's 3,648 governed notes are not a citizen's vault — they are the team's shared library, and the notes already say so (SN-4833: two vaults; SN-4906: the collective vault is the book every Naya opens before she works). The registry's record shape maps onto the Vault's item shape almost field for field, so the collective corpus becomes the first Vault, not a migration casualty.
- **The Hub's note table becomes a projection.** `hub_smart_notes` already has the card shape the Hub displays. In this design it stops being a store things are written *to* and becomes what it always should have been: the printed picture of the Vault, rebuilt from the Vault whenever needed.
- **The Organizer and Match read the Vault, never around it.** The Organizer writes its placement (feed, tab, list) onto the Vault record itself. Match reads only public projections through the gated path already built and landed (step 5). The gate is the only door.
- **The two unnamed processes get named successors.** The hunt found the feed and the Hub store are produced by a local pipeline on Nitro's lane that reads files, not the registry. This design states plainly what changes there — the pipeline adopts the Vault-derived picture as its base — as a coordination requirement with Nitro's lane, not something Resolve lands alone.

## What is in it for you

For Shawn: the first citizen page that can be *proven* — open your Personal page, and what it shows is what your Vault holds, checked item by item. For every citizen after: a memory that cannot silently lose things, a privacy promise kept by the shape of the machine instead of by policy, and a feed that shows their notes in seconds because there is finally one place every note lands first. For the team: one blueprint, so the next seat builds the Vault instead of a fourth store.

## The honest edges

This is a design, not a build — nothing in production changes because this file exists. Six questions are named in the AI form as genuinely open — whose name the Collective Vault sits in, whether Naya Notes are items of that vault, the alias join, the freshness mechanism, the file store at citizen scale, and the Walkthrough re-homing — and they are Shawn's or Nitro's to answer, not decided silently here. The build plan's smallest first slice is deliberately tiny: one citizen (Shawn), one page, one note, timed. If that slice proves, the rest is repetition, not invention.
