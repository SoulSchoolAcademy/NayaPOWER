# SN-4938 — The Anatomy of the Smart Vault

SN-4938 · ANATOMY / SMART VAULT

**Created:** 2026-12-04T20:05:00Z

## Hook

The Smart Vault is the citizen's brain — everything they do is kept in one record, in their name, locked to them alone, and recallable in seconds.

## In a Nutshell

The Smart Vault is the citizen's brain — everything they do is kept in one record, in their name, locked to them alone, and recallable in seconds. It is an engine, not a page: there is no Vault screen and there never will be; the citizen looks at pages, and the pages look at the Vault. In Shawn's own framing, the Vault is your mini-Naya node — your own nano-Naya: like your own mini computer, your smart memory, but more than memory — an active intelligence system, your own personal intelligence living inside the NayaNET intelligent network. Your own vault, working for you. Every intake — the name typed at the door, every walk answer, every setting, every saved note, their photo, their links, their package — lands as one row per thing in one table, `hub_smart_notes`, under one save contract: save, then verify by read-back.

## Human

Think of everything the system knows about you living in exactly one place, written the moment it happens. You change your story in Settings and your About page shows the new words, because both read the same record. You quit the walk halfway and your 37 answers are still there, because the Enter key is a save point. That is the Vault working — and on 2026-12-04 it gained an enforced server-side door, `naya_vault_save`, so saves follow the contract instead of hoping for it.

## Child Note

The Vault is like your own treasure box with your name on it, and only you have the key. Everything you put in stays in, in its own little spot, so you can always find it again fast. Nobody else can peek inside — not even the people who built the box.

## Grandma Note

It's the family Bible and the deed box in one, dear — the place where the important things are written down properly, once, and kept safe. You don't visit the box to admire it; you visit it when you need the thing it holds, and it's always there, in your name, exactly as you left it.

## Naya Note

Storage shape, verified live 2026-12-04: one main shelf, `hub_smart_notes` in project `dahisasgpfvziswqvmvm`, citizen rows keyed `IB-VAULT-<alias>-F-<field>`. About, Skills, Settings, and the Hub all read this one record; the package choice now writes its row at the moment of choice (checker PASS 9/10). The schema packet of the same day gave the table its topic column and three section columns, so a note's organization now has a home in the store. Graded 85% — the strongest engine; what remains is wiring: the Organizer reading citizens' own Vault rows, and citizen-made tabs saving here instead of on the device.

## What It Means

It means there is one truth per citizen. No page keeps its own copy of your story, so pages can never disagree about you. It also means privacy is structural, not a promise: mail and messages are never read, saved notes stay locked in the citizen's Vault, and identity is sealed — Settings shows name fields; it does not offer them as edit boxes.

## What's In It For You

You never lose work, never re-answer a question the walk already asked, and never wonder where something went. Anything you have ever put in can be brought back in seconds. And your record follows you across every surface — set it once, and it is set everywhere.

## What It's Not

It is not an interface, not a feature, and not Project Intelligence — PI is the workspace where a citizen puts project intelligence in; the Vault is the engine that holds it. It is not a pile, either: everything stored is structured and organized, because a brain you cannot recall from is not a brain.

## Why It Matters

Every other engine works out of the Vault: the Organizer files what it holds, Match reads the world it holds, the Ledger keys its book to the citizen it names. If the Vault's contract broke — saves without read-back, copies drifting apart — every surface built on it would be lying politely. The 85% grade is the system's foundation being sound.

## How It Connects

The Vault feeds the Organizer (SN-4939) its contents and Match (SN-4940) its world records; Settings (SN-4947) is the window with the pen into it; the Feed (SN-4941) carries its notes to the Hub; and the Calendar (SN-4944) reads its records by day. The walk writes it; the whole network reads it.

## How to Apply

Save through the contract, always: write, then read back, then claim saved. Put every new kind of citizen data here first and let surfaces read it — never let a page grow its own private store. When a fact about a citizen is needed, the Vault is the only place to ask.
