# Intel Today Reads the Day Live — the Live-Fill Proof Note

SN-4966 · PROOF

**Created:** 2026-12-06T04:05:00Z

## Hook

A page that reads the store cannot go stale.

## Nutshell

Intel Today is not a page that notes are pasted into. It is where the day's Smart Notes go: the page reads the store when it opens, gathers the notes filed for that day, and presents them as the day's collection — pages behind pages, in and over, never a scrolling stack.

This note is the proof. It was filed through the standard path — GitHub, then the sync — after the rebuilt page was already staged. If you are reading it inside Intel Today, the live fill works: nothing was baked, nothing was pasted, and the page found this note on its own.

A note filed today lands today. That is the whole test, and this note is it.

## Human

The old Intel Today was a bake: eleven notes frozen into the page on the day it was built, and every note filed after that day invisible. The rebuild changes the source of truth. The store is the truth; the page is a reader. It asks the store for the day's Smart Notes, newest first, and builds each one as the real intelligent block — the same construction the Hub feed carries, cloned, not redrawn.

## Child

Imagine a bookshelf that fills itself. Every time someone writes a new page for today, the page flies to the shelf by itself and sits with today's other pages. You do not scroll down a long wall — you pick a cover, step in, read it, then step over to the next one, like turning through a stack of big cards.

## Grandma

It is like the morning newspaper, dear, except nobody has to print it. The day's notes arrive on their own, all day long, and the page simply shows you today's pile. You open the top one, read it, and move across to the next — across, not down, the way you would fan through letters on the kitchen table.

## Naya

The mechanism, plainly: at load, the page performs the Hub's own anon read (NayaLiveFeedConfig) against hub_smart_notes, filters to Smart Notes whose effective date is today in Edmonton time, sorts newest first, and clones the proven full-clone segment for each note, populating its sections from the row. Navigation is a state machine: the day view shows the deck (covers stacked, pages behind pages); opening a cover goes IN to that note; the OVER controls, arrow keys, and swipe move ACROSS to the next or previous note; THE DAY returns to the deck.

## What it means

1. THE STORE IS THE SOURCE OF TRUTH — a page that reads at load can never be a stale bake; what is filed is what shows.
2. THE DAY IS THE UNIT — Intel Today holds one day's notes as one collection, the way the calendar holds one day.
3. THE MOTION IS IN AND OVER — the Hub feed scrolls down through notes; Intel Today moves across the day's set, the same family with the opposite motion, because a day is a set, not a stream.

## Why it matters

1. A baked page silently lies by omission: every note filed after the bake is missing, and nobody can see the hole.
2. When filing a note is the only step between writing and reading, the daily intelligence habit stays alive — note it, and it is there.

## What it's not

It is not a feed, not a scroll, and not an archive. Yesterday's notes are not piled under today's; the day stands on its own, and other days are reached by their own doors.

## How it connects

It connects the filing path (GitHub to the store) to the reading surface with nothing in between: the same notes the Hub feed carries, wearing the day's presentation. It sits beside Daily Reports — Intel Today is organized by note within the day; Daily Reports are organized by the day itself.

## What changes now

1. FILE AND IT LANDS — from now on, a Smart Note filed today appears in today's Intel Today collection with no rebuild, no rebake, and no second step.
2. THIS NOTE STAYS UNTIL THE CAPTAIN'S HAND — SN-4966 is a test note filed for this proof; it is flagged in the maker's report and is removed only by the captain's decision, never silently.
