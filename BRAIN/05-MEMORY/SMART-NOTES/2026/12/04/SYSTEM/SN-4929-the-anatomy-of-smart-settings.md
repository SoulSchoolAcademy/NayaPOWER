# SN-4929 — The Anatomy of Smart Settings

**Filed:** 2026-12-04 · **Source:** the official anatomy, locked in by Shawn's order 2026-12-04 · **Space:** `the-anatomy-of-smart-settings` · **Full document:** `~/workspace/team-nitro/engine-anatomies-20261204/THE-ANATOMY-OF-SMART-SETTINGS.md`

## In a Nutshell

- Settings is the walkthrough itself: your walk answers sit here as the set values, changeable in place — and About, Skills and the Hub follow, because it is one record with many windows.
- Here you decide who connects with you and who doesn't, which pages are public, and — on a member package — you connect your AI.
- Honest state, 2026-12-04: fix31 + fx32 + fx33 live and proven at settings.nayanet.app; the per-skill editor is display-only, named not hidden.

## Hook

Settings is the walkthrough itself: your walk answers sit here as the set values, changeable in place.

## The Anatomy (the official document, whole)

# THE ANATOMY OF SMART SETTINGS

**A major component of the Smart App Network — locked in by Shawn's order, 2026-12-04.** Smart Settings gets its own anatomy and its own chapter in *The Anatomy of Naya*.

> **THE STANDING RULE:** **the Space is the record; the live page is where it runs.** Live today at **settings.nayanet.app/\<your name\>** (fix31 + fx32 + fx33). Written for two audiences — the team, and the citizen. Built, partial, and not-built are stated plainly.

**Version 1.0 — 2026-12-04.**

## WHAT THIS MEANS FOR YOU

This is where you decide. Who can connect with you, and who can't. Who finds you on a topic, and who doesn't. What of yours is public, and what stays private. Change anything here and your whole world — your About, your Skills, your Hub — follows, because Settings isn't a copy of your choices: it *is* your choices, in the one place they live.

## 1. WHAT IT IS

Smart Settings is **the citizen's control room — and it is the walkthrough itself.** The settled law: Settings is not a second questionnaire and never re-asks what the walk already asked. The answers a citizen gave walking in sit here *as* the set values — their story, their motto, their benefit, their city, their package — and every one of them can be changed here, in place. A change saves into the same Vault record the walk wrote, verified by read-back, and the pages that show it (About, Skills, the Hub) show the new value cold. One record, many windows; Settings is the window with the pen.

## 2. HOW IT WORKS — WHAT A CITIZEN DECIDES HERE

- **Their story, editable.** The walk's answers as set values, plus the board "Your Story — From Your Walkthrough" carrying the story fields; anything skipped in the walk shows **"Fill it in"** here — a skipped answer is never lost, it waits here to be completed, and completing it lands on the page it belongs to (proven: a benefit filled in here appeared on Skills, cold).
- **Who connects with you.** Your findability and connection choices live here: decide who you want connecting with you and who you don't; want people connecting with you on a topic — change your settings, and Smart Match honours it through its privacy gate. Set yourself unfindable and you simply do not appear.
- **Page privacy.** A board of jewel toggles, one per page — Personal · Business · Space · About · Skills — public or private, per page, in the citizen's hand.
- **Your AI connection.** The "Connect Your AI — Membership Feature" board lives here (not in Connections — Connections stays people only): a membership feature, gated on the citizen's package — locked for Free, open for member packages, both proven.
- **Your Hub's furniture.** The Connect-sidebar show/hide toggle lives here, saved in the same Vault contract, and the Hub honours it (proven both directions).
- **Install.** The "Install on your phone" control lives here, always available.

## 3. HOW IT CONNECTS

Settings reads and writes the citizen's **Smart Vault** record (`hub_smart_notes`, the `IB-VAULT-<alias>-F-*` rows) — the same rows the walk writes and About/Skills/the Hub read, which is why a change here is a change everywhere. Identity fields (name, Smart Name) are display-only: they belong to the sealed identity, not to an edit box. The package row Settings displays is written by the pricing page at the moment of choice (proven 2026-12-04, independent checker PASS 9/10) — Settings shows it; it does not invent it.

## 4. THE HONEST STATE — 2026-12-04

- **Built, live, and proven:** fix31 (Settings = the walk, values editable in place, read-back-verified saves; a fresh citizen's motto changed here showed on About cold; a skipped benefit filled here showed on Skills cold) · fx32 (the Connect-sidebar toggle, proven honoured by the Hub in both directions) · fx33 (the Connect-Your-AI board, package-gated, proven locked and unlocked).
- **Named remainders:** the per-skill editor is display-only (skills show as a composite row; editing individual skills in place is not built) · name/Smart Name and package are display-only by design (sealed identity; the pricing page's write) · long unbroken strings can wrap mid-word (an inherited style trait, named not hidden).

## 5. WHERE IT LIVES

Supabase project `dahisasgpfvziswqvmvm`, table `hub_smart_notes` — the citizen's Vault rows, including `-F-connect_sidebar` (the toggle) and `-F-package` (written by pricing, displayed here). The page's lineage: the settings-2 build (`business-settings2.html`, settings-fix14 line), served at settings.nayanet.app.

## 6. VERSION RECORD

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-04 | The official anatomy, locked in: Settings = the walkthrough itself; connection choices, page privacy, the AI board, and the honest remainders. |

*You decide who connects with you here — and the whole network honours it.*

