# SN-4928 — The Anatomy of Smart Links

**Filed:** 2026-12-04 · **Source:** the official anatomy, locked in by Shawn's order 2026-12-04 · **Space:** `the-anatomy-of-smart-links` · **Full document:** `~/workspace/team-nitro/engine-anatomies-20261204/THE-ANATOMY-OF-SMART-LINKS.md`

## In a Nutshell

- Paste any URL and it becomes a Smart Link: every click counted, per link, per day, read in Smart Stats. Know, don't guess.
- The ambassador link and the cover link buttons are Smart Links by birth — the ambassador link is created the instant a citizen enters their name.
- Honest state, 2026-12-04: tables live and clicks counting (1,912 on the flagship record); named break — the walk writes links to the Vault but not yet into smart_links, fix lane in flight.

## Hook

Paste any URL and it becomes a Smart Link: every click counted, per link, per day, read in Smart Stats. Know, don't guess..

## The Anatomy (the official document, whole)

# THE ANATOMY OF SMART LINKS

**A major component of the Smart App Network — locked in by Shawn's order, 2026-12-04.** Smart Links gets its own anatomy and its own chapter in *The Anatomy of Naya*.

> **THE STANDING RULE:** **the Space is the record; the live system is where it runs.** Written for two audiences — the team, and the citizen. Built, partial, and not-built are stated plainly.

**Version 1.0 — 2026-12-04.**

## WHAT THIS MEANS FOR YOU

Take any link — your website, your video, your page anywhere on the internet — and make it a Smart Link. From that moment, every click on it is counted: per link, per day, yours to read in Smart Stats. You stop guessing which of your links works. You *know*. That's Smart Links: stats on any URL.

## 1. WHAT IT IS

A Smart Link is **any URL, made countable**. Paste a URL anywhere the system takes one and it becomes a Smart Link: a link the network itself serves, so that when someone clicks it, the click is recorded against that link, that citizen, that day — and the visitor still lands exactly where the link always pointed. The link doesn't change where it goes. It changes what its owner learns.

Two of the network's most important links are Smart Links by birth:

- **Your ambassador link** — created the instant you enter your name, before anything else exists, and tracked from that second. It lives on your Hub under the Naya Power button; anyone who joins through it is yours, and as an ambassador you are paid for it (see the Smart Invite anatomy).
- **Your cover link buttons** — the up-to-five link buttons on your Hub, under "Change cover": each one is a Smart Link, labelled by you, counted like any other.

## 2. HOW IT WORKS

- **Minting.** A URL is pasted — in the walkthrough's Links step (slots pre-named Your Website · Facebook · Instagram · TikTok · YouTube · Other), or in the Dashboard's "My Smart Link" board — and the system creates the Smart Link and saves it to the citizen's record (`smart_links` in Supabase).
- **Clicking.** The Smart Link resolves through the network; the click is written into the daily count (`smart_link_daily_stats`: per link, per day) and the visitor is carried on to the real destination. A click-through seam on the Hub was closed and proven in the r88 round.
- **Reading.** The counts are pictured in **Smart Stats** (the Dashboard): every link, its clicks, by day. The Calendar showing per-day link stats is specified, not built (see the Calendar anatomy).

## 3. HOW IT CONNECTS

Smart Links is the network's bridge to the *rest* of the internet: everything a citizen has outside NayaNET — their site, their socials, their shop — becomes measurable inside it. It feeds Smart Stats its click numbers; it carries the ambassador system on its back (the Invite anatomy); and by the points law, links are part of how a citizen's world reaches people — though clicks themselves earn no points in Shawn's locked table; the table rewards *creation and sharing*, and the Smart Link is the instrument sharing travels on.

## 4. THE HONEST STATE — 2026-12-04

- **Built and proven:** the tables (`smart_links`, `smart_link_daily_stats`) exist in the live store; clicks are counted per link per day (the Dashboard's own record shows 1,912 real counted clicks); the ambassador link is issued at name entry; the cover link buttons render as one uniform unit in their ruled row.
- **Named break, fix in flight:** the walkthrough's Links step writes a citizen's links into their **Vault** record but does not yet write them into `smart_links` — so links entered on the walk don't appear as Smart Links and their clicks can't be counted until they do. The cause-and-effect audit of 2026-12-04 found it; the wiring lane (`links-wiring-20261204`) is in flight. Until it lands, this anatomy says plainly: **walk-entered links are saved, but not yet Smart.**
- **Not built:** per-day link stats inside the Calendar (Smart Stats only, today).

## 5. WHERE IT LIVES

Supabase project `dahisasgpfvziswqvmvm`: tables `smart_links` and `smart_link_daily_stats`; the citizen's Vault rows in `hub_smart_notes` (the walk's link answers, `-F-` link fields — the half of the wiring that exists today).

## 6. VERSION RECORD

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-04 | The official anatomy, locked in: any URL made countable; the ambassador link and the cover buttons as Smart Links by birth; the walk→`smart_links` break named with its fix lane in flight. |

*Paste any URL. Get stats on any URL. Know, don't guess.*

