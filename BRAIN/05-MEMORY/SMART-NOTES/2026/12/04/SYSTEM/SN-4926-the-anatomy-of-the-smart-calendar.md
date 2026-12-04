# SN-4926 — The Anatomy of the Smart Calendar

**Filed:** 2026-12-04 · **Source:** the official anatomy, locked in by Shawn's order 2026-12-04 · **Space:** `the-anatomy-of-the-smart-calendar` · **Full document:** `~/workspace/team-nitro/engine-anatomies-20261204/THE-ANATOMY-OF-THE-SMART-CALENDAR.md`

## In a Nutshell

- The day aligns everything — the Calendar is a time lens over the whole network: stand in any day and that day's feeds, mail, messages, connections, stats, projects, news, intel and reports are all there, organized.
- Inside a day: daily wisdom, Intel Today, your Daily Intelligence Report, Daily Projects, Daily Notes — plus appointments, your journal, and any of your worlds or feeds from any previous day.
- Honest state, 2026-12-04: fix28 live with the four frames inside the day; the full day-alignment, per-day stats, appointments and journal are the ruled design still coming — the live Calendar carries no citizen identity yet, and the anatomy says so.

## Hook

The day aligns everything.

## The Anatomy (the official document, whole)

# THE ANATOMY OF THE SMART CALENDAR

**A major component of the Smart App Network — locked in by Shawn's order, 2026-12-04 (full content spec, same call).** The Calendar gets its own anatomy and its own chapter in *The Anatomy of Naya*.

> **THE STANDING RULE:** **the Space is the record; the live page is where it runs.** Live today at **calendar.nayanet.app** (fix28). Written for two audiences — the team, and the citizen who wonders how it works. What is built, partial, or still coming is stated plainly, in those words.

**Version 1.2 — 2026-12-04** (v1.0 written earlier the same day; v1.1 carries Shawn's full content spec and the day-alignment mechanic, ruled ~11:02 MST; v1.2 adds his ~11:04 confirmation — all of the day's Smart Notes named explicitly, and the Calendar named as he names it).

## WHAT THIS MEANS FOR YOU

Your whole life in NayaNET is kept day by day — and any day can be opened again. Pick a day and everything aligns to it: where you were at, what you earned, what you made, who you connected with, what the news was. Nothing scrolls away and gets lost. The Calendar isn't a date grid — it's a lens you point at any day of your life in the network, and the whole network shows you that day.

## 1. WHAT IT IS — THE TIME LENS

The Smart Calendar is **where your life lives, day by day** — in Shawn's words, it is **a smart organizational system: day by day, everything, all in one system.** Its core mechanic is this: **the day aligns everything.** When you go through the Calendar you are looking at a *specific day*, and everything aligns to that day. All the links inside the Calendar work that way: click one and — boom — you're in **that day's** personal feed, that day's business feed, that day's world, that day's Smart Mail, that day's messages, the connections you made that day. The same holds for the **News Hub**: go to any day and see what was going on *that day*.

That is what makes it a Smart Calendar rather than a calendar widget: it is a **time lens over the whole network**. Every other part of NayaNET hangs its work on the day it happened — a note filed, a report written, a project moved, a connection made — and the Calendar is where those days live, in order, openable one by one. It is the ultimate timeline: your life in the system, kept whole.

## 2. WHAT A DAY HOLDS

*(This section is the ruled design — what a day holds when the Calendar is complete. §4 states plainly what of it is live today: the day view with Intel Today, Daily Reports, Daily Projects and Daily Notes is built and live; the day-scoped links, per-day stats read from the Calendar, appointments and the journal are design, waiting on the citizen-identity root named in §4. Read this section as the destination, §4 as the map of where the road has reached.)*

- **Daily wisdom.** You get daily wisdom there — the day opens with what the day has to teach.
- **Go back to any day and see where you were at:** your **stats for that day** · your **projects** from previous days · the **news** from previous days · your **daily intel** · your **daily reports** from previous days. It keeps everything organized — nothing about a day is scattered across the system; the day gathers it.
- **Inside a day, there's a spot for each of these:** **Intel Today** (that day's Smart Notes in the N format) · your **Daily Intelligence Report** · your **Daily Projects** (enter a project from a calendar day and everything from that day is there) · your **Daily Notes**. And to name it explicitly, as Shawn confirmed it (~11:04 MST): **inside a day you can see ALL your Smart Notes and notes for that day** — the day's complete record, not a sample of it.
- **Your stats, right from the Calendar** — from your Dashboard: sales, clicks and views from any of your sites — personal, business, your worlds, your Smart Notes — read for the day you're standing in.
- **Appointments.** People can book appointments with you; you can check your appointments — in the day they belong to.
- **Journal.** You can journal if you want — and share your daily journal.
- **Your worlds from any day.** Access any of your worlds in NayaNET — personal, business, or a world — and any of those feeds **from any previous day**: the feed as it stood that day, not just as it stands now.
- **And from that day's spot:** your **mail** from that previous day · your **messages** from that specific day · the **connections you connected with** on that previous day.

Three lives, one calendar: the days belong to whichever life you're looking at — personal, business, or a world — the same construction in each.

## 3. HOW IT CONNECTS

The Calendar reads what the other engines produce, scoped by day: the **Vault's** notes and records by day, the **Organizer's** filings, the **Feed** as it stood on that day, the reports the system distills each night, the projects' day-by-day record, and — for the day's numbers — the **Smart Ledger's** book, pictured through **Smart Stats**. Its Intel Today and Daily Reports frames are the same reader the Intel Today and Reports surfaces use: one reader, the day as its axis — and that reader is already **day-addressable** today (`?view=intel|reports&day=YYYY-MM-DD`): name a day, get that day.

## 4. THE HONEST STATE — 2026-12-04

- **Built and live:** fix28 at calendar.nayanet.app, confirmed live by the fleet sweep of 2026-12-03 (19:00 MST) with Intel Today, Daily Reports, Daily Projects and Daily Notes inside the day view; day-stepping in the day view; Daily Notes reads the day's notes store where a read path exists and otherwise shows its proper empty state — never fake data. The Intel/Reports reader's day-addressing is built and checker-proven (fix25, staged for promotion).
- **The design, still coming — stated plainly:** the full day-alignment — every link inside the Calendar scoped to the day (that day's feeds, mail, messages and connections), per-day stats read from the Calendar, appointments booking, and the journal — is the Calendar's ruled design, and parts of it run ahead of the current live build. The Dashboard+Calendar audit found the live Calendar **carries no citizen identity yet**, which is the root those features wait on: a calendar that doesn't know whose day it's showing can't scope a day to *you*. So: **per-day Smart Link stats inside the Calendar are not built yet — coming.** Appointments and the day-scoped mail/messages/feeds are **design, named here so nobody claims them live before they are.**
- **Still being built:** the Ledger as one book under the day's numbers — the points layer landed in the Ledger engine today; surfaces reading live points from it ride the wiring frontier.

## 5. WHERE IT LIVES

The page: calendar.nayanet.app (fix28). Its contents read from the same store as everything else — Supabase project `dahisasgpfvziswqvmvm`: `hub_smart_notes` (the day's notes and reports), the projects record, and — when the wiring lands — the Ledger and `smart_link_daily_stats` for the day's numbers.

## 6. VERSION RECORD

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-04 | The official anatomy, locked in: the day as the unit of a citizen's life in the network, the four frames inside a day, and the honest gaps. |
| 1.1 | 2026-12-04 | Shawn's full content spec + the day-alignment mechanic: the day aligns everything (feeds, mail, messages, connections, News Hub — all day-scoped); daily wisdom, appointments, journal, worlds and feeds from any previous day; honest state per item — the live build vs the design, with the no-citizen-identity root named. |
| 1.2 | 2026-12-04 | Shawn's confirmation, same call: inside a day you see ALL your Smart Notes and notes for that day, named explicitly; and his name for the whole thing carried into §1 — a smart organizational system: day by day, everything, all in one system. |
| 1.3 | 2026-12-04 | Cold-wake correction (Anatomy Scorecard lane): §2 now opens with a design-vs-state marker, so a reader cannot mistake the ruled day (appointments, journal, day-scoped everything) for the live build; §4 remains the state of record. No wording of the design itself changed. |

*Point the lens at any day — and the whole network shows you that day.*

