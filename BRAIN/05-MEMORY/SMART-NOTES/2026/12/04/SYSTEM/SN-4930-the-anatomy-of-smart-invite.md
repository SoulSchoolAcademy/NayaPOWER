# SN-4930 — The Anatomy of Smart Invite

**Filed:** 2026-12-04 · **Source:** the official anatomy, locked in by Shawn's order 2026-12-04 · **Space:** `the-anatomy-of-smart-invite` · **Full document:** `~/workspace/team-nitro/engine-anatomies-20261204/THE-ANATOMY-OF-SMART-INVITE.md`

## In a Nutshell

- NayaNET is free for everyone, forever — the fee is only for Naya Power, plugging in your AI. Nobody is obligated to pay to belong.
- Your ambassador link is just there, the share button right beside it, or invite from your own email — and as an ambassador you are paid 50% for anybody who gets Naya Power.
- Honest state, 2026-12-04: the original Inviter live at invite.nayanet.app, restored by re-homing; Shawn corrected the interaction the same call (no plus build — the share button already does it); the send path remains unproven on record (SN-4551).

## Hook

NayaNET is free for everyone, forever.

## The Anatomy (the official document, whole)

# THE ANATOMY OF SMART INVITE

**A major component of the Smart App Network — locked in by Shawn's order, 2026-12-04.** Smart Invite gets its own anatomy and its own chapter in *The Anatomy of Naya*.

> **THE STANDING RULE:** **the Space is the record; the live page is where it runs.** Live today at **invite.nayanet.app** (the Smart Inviter, worker `naya-joinus`). Written for two audiences — the team, and the citizen. Built, partial, and not-built are stated plainly.

> **THE PUBLIC FRAMING (Shawn's words, for this anatomy and everywhere):** **nobody is obligated to pay to be part of NayaNET — NayaNET is free for everyone, forever. The fee is only for Naya Power, which is plugging in your AI.**

**Version 1.0 — 2026-12-04.**

## WHAT THIS MEANS FOR YOU

Inviting someone takes seconds, and it pays. Your link is just *there* — and beside it, the share button. Tap it and your link shares itself out to wherever you want. Or invite from your own email, in your own name. And when someone you brought in plugs in their AI, you — their ambassador — are paid **50%**. You never chase anyone. You just share, anywhere, and the system remembers whose door they came through.

## 1. WHAT IT IS

Smart Invite is the network's **front door in every citizen's hand**. Every citizen is an ambassador from the moment they enter their name: at that instant their ambassador link is created and tracked (it is a Smart Link — see that anatomy), and it lives on their Hub under the Naya Power button. Smart Invite is the room where that link works: the place a citizen goes to bring people in, by the two paths below. It began as Smart Growth and was renamed the Smart Inviter by Shawn (2026-11-10); the page live today is that original Inviter, restored by re-homing to its own address — not rebuilt.

## 2. HOW IT WORKS — THE TWO PATHS

Inside Smart Invite, the citizen's affiliate link is simply **there** — and the **share button is right beside it**. (Shawn's correction, 2026-12-04 ~10:58 MST, in his words: "we already have it — the share button does that already. My bad. Invite: leave it as is. Share button's right beside it." An earlier idea of a separate plus button was floated and withdrawn in the same call — the Inviter stays as it is.) Two paths, side by side:

- **The share button — social share.** It sits right beside the link and shares it out to wherever the citizen wants — their social media, anywhere — with their link in it. One refinement is law: **the share button is automatically synced to the citizen's affiliate URL**, so when they share, they get the credit.
- **Email.** Invite from the citizen's own email, auto set up — the invitation goes out in their name, from their address, carrying their link.

And the link is ruled to travel further than the Invite room: **the Naya Power button on a citizen's profile carries that citizen's affiliate link embedded in it** — anybody who clicks through someone's shared profile to order Naya Power pays *the profile owner*. Sharing your profile is sharing your door. **(Ruled 2026-12-04; an independent checker found this attribution NOT BUILT the same day — see §4. It is stated here as the law the build must meet, not as today's fact.)**

Whoever arrives through the link and joins is recorded against the ambassador from that second — the link is tracked in the Vault system from the moment of name entry, not from the first invite. And the reward is the ruled one: **as an ambassador you get paid 50% for anybody who gets Naya Power** — for anybody who plugs in their AI. Membership itself is free, forever, for everyone; there is nothing to sell anyone. What an ambassador earns on is the one paid thing: Naya Power.

## 3. HOW IT CONNECTS

Smart Invite stands on **Smart Links** (the ambassador link is one; every click and every join through it is counted), the **Smart Vault** (the link is issued into the citizen's record at name entry), and **Smart Stats** (where the ambassador reads what their sharing did). Its button on the Hub — Invite, one of the nine — clicks straight to invite.nayanet.app. And its share pattern is shared: the plus at the end of joining is the same plus, so a citizen learns it once and knows it everywhere.

## 4. THE HONEST STATE — 2026-12-04

- **Built and live:** invite.nayanet.app serves the original Smart Inviter (restored by re-homing, checker-confirmed; the Hub's Invite button clicks straight there). The ambassador link itself is issued instantly at name entry and lives under the Hub's Naya Power button.
- **Share sync — PROVEN today:** the share button is automatically synced to the citizen's own affiliate URL. Independent checker **PASS 9/10** (2026-12-04): two citizens, rendered — each shares only their own affiliate link, never the demo seat's.
- **Naya Power attribution — NOT BUILT:** the profile owner's affiliate link embedded on the order path from shared profiles was ruled today (2026-12-04 ~10:58 MST) and the same day's checker returned **FAIL — NOT BUILT**: clicking through a shared profile to order does not today pay the profile owner. The build is owed (Hub + pricing seams); until it lands, nobody may claim ambassadors are paid on profile-shared orders.
- **Unproven, on record:** the Inviter's live **send path** remains unproven (SN-4551) — the page and the link are proven; an invitation actually delivered end-to-end through it has not been proven. Named, not hidden.

## 5. WHERE IT LIVES

The page: Cloudflare worker `naya-joinus`, at invite.nayanet.app (build of record `inviter-base.html`). The link and its tracking: the citizen's Vault record and the Smart Links tables (`smart_links`, `smart_link_daily_stats`) in Supabase project `dahisasgpfvziswqvmvm`.

## 6. VERSION RECORD

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-04 | The official anatomy, locked in: the two paths (the share button beside the link, and email), the 50% ambassador rule, the free-forever framing, Shawn's same-call correction (no plus build — the share button already does it), and the honest state (send path unproven; the share-sync and embedded-link refinements ruled today, verification owed). |
| 1.1 | 2026-12-04 | Accuracy corrections (Anatomy Scorecard lane): the preface's "one plus button" removed (the plus was withdrawn by Shawn the same call it was floated); §4 updated to the day's checker verdicts — share sync PASS 9/10 (proven), Naya Power profile-order attribution FAIL / NOT BUILT (build owed); §2's attribution paragraph now carries its not-built marker in place. |

*NayaNET is free for everyone, forever. Bring people in — and when they plug in, you're paid.*

