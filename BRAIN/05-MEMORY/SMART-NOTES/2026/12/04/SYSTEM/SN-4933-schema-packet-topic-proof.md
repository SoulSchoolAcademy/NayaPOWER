# SN-4933 — Schema Packet Topic Proof (SCHEMA TEST NOTE)

**Filed:** 2026-12-04 · **Kind:** schema-test note, filed on purpose by the schema-packet lane to prove the 2026-12-04 schema packet end to end. It carries no team knowledge and exists only as proof traffic.

## In a Nutshell

A note's topic now lands in the store beside the note itself, not only in the baked page.

- Shawn approved the schema packet on 2026-12-04: `hub_smart_notes` gained a `topic` column, plus the three spine columns the store could not carry before.
- This test note was filed through the normal GitHub filing path so the ordinary sync carries it.
- If this row reads back with its topic and its three sections populated, the packet is proven end to end.

## Hook

A note's topic now lands in the store beside the note itself, not only in the baked page.

## Human

This is a schema-test note. The schema packet of 2026-12-04 added four columns to the feed table — topic, what_its_not, why_it_matters, how_it_connects — because the sync parsed each note's topic and those three sections from its file and then dropped them at write, since the table had nowhere to put them. This note exercises every one of the new columns through the ordinary filing path.

## Child

This note is a test parcel. We gave the shelf four new labelled slots, and this parcel was posted the normal way to check it arrives sitting in the right slots.

## Grandma

Think of it as adding labelled drawers to a cabinet that used to force us to leave things on the floor. This little note is the first parcel posted through the usual mail slot to prove the drawers really hold what is put in them.

## Naya

Proof traffic only. The filing path is the point: GitHub file, ordinary sync, upsert through SB_COLUMNS, read-back from the store. No behaviour change is declared by this note.

## What It Means

The feed table can now carry a note's topic and its full spine. Any surface that reads the store — Mail, Calendar, a future app — can organize by topic without re-parsing files or reading the baked page.

## What It's Not

This note is not team knowledge, not a decision, and not a record to build on. It is not a backfill: notes already in the store keep a null topic until their file changes and the sync reprocesses them.

## Why It Matters

Until today the topic survived only inside the baked Hub page, so the store told an incomplete truth about every note it held. The three spine sections had the same defect: parsed, used at bake time, and dropped at write.

## How It Connects

It connects the filing path to the store: the sync derives the topic from the note's own filing (topic_for_path), attaches it at upsert, and SB_COLUMNS now carries topic, what_its_not, why_it_matters and how_it_connects — the columns the schema packet added under Shawn's tap.

## What Changes Now

Nothing changes for existing notes. New or changed notes land with their topic and spine sections populated from this filing onward.
