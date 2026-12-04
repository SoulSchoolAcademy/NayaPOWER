# SN-4931 — The Anatomy of Smart Mail

**Filed:** 2026-12-04 · **Source:** the official anatomy, locked in by Shawn's order 2026-12-04 · **Space:** `the-anatomy-of-smart-mail-and-smart-messenger` · **Full document:** `~/workspace/team-nitro/engine-anatomies-20261204/THE-ANATOMY-OF-SMART-MAIL.md`

## In a Nutshell

- Every conversation you have, in one sealed home — mail and messenger as one thing at your own sealed address, never read by law, no exception.
- Inside it: Smart Messenger, your Connections, and Smart Lists — simply your connections, organized in lists, the ones you mail and the ones you instant-message. One tool at any scope you choose: worldwide, local, any topic, just your friends, private or public.
- Honest state, 2026-12-04: built, live and privacy-proven; the translation engine is proven but not wired into mail yet, and the feed-to-contacts coupling is partial — both stated plainly in the anatomy.

## Hook

Every conversation you have, in one sealed home.

## The Anatomy (the official document, whole)

# THE ANATOMY OF SMART MAIL

**A major component of the Smart App Network — locked in by Shawn's order, 2026-12-04.** Smart Mail's standalone home is the existing Space `the-anatomy-of-smart-mail-and-smart-messenger` (reconciled, never duplicated); this document is its single source text, and *The Anatomy of Naya* carries the same text as its Smart Mail chapter.

> **THE STANDING RULE:** **the Space is the record; the live system is where it runs.** Live today at **mail.nayanet.app/\<your name\>**. Written for two audiences — the team, and the citizen. Built, partial, and not-built are stated plainly.

**Version 1.0 — 2026-12-04.**

## WHAT THIS MEANS FOR YOU

One place for every conversation you have — letters, instant messages, voice, video — at your own sealed address, that nobody reads. Not us, not anyone. You don't juggle five apps and wonder which one a person wrote you on. You open Smart Mail, and everyone you talk to is there, organized into your lists. That's Smart Mail: every conversation, one home, sealed.

## 1. WHAT IT IS — ONE THING, AT YOUR SEALED ADDRESS

Smart Mail is **mail and messenger as one thing**. Not two apps, not two inboxes — one communication home at the citizen's own sealed address, **mail.nayanet.app/\<their name\>**, where the Hub's Message button and Mail button both land. A mail letter in Smart Mail is an intelligent board — a Smart Post: the full block, nutshell and depth, not a flat email. And the privacy law is absolute and simple: **mail and instant messages are never read — by law, no toggle, no exception.** The completion round of 2026-12-03 proved the seal three ways: conversations load for their owner, a wrong key is refused, an outsider sees nothing, a forged sender is refused — and the door that once let message bodies be read with the public key is closed.

## 2. THE FAMILY INSIDE IT

**Smart Messenger / instant messenger.** Inside the same interface, the instant side: where mail is the letter, Messenger is the conversation — instant, board-level messages, every message its own elevated graphite board with its rim in the sender's colour. Toggle to instant messenger and you're in it; toggle to mail and you're in the letters; it is the same room, the same people, the same composer. **Audio lives here too** — voice notes back and forth in the instant view — and **video opens on top of the chat, the chat continuing underneath**: calling never takes you out of the conversation.

**One composer.** By the ruling of 2026-12-03, there is ONE elite composer in the whole system: Smart Post, mail compose, and Messenger are the same instrument. A message *is* an intelligent board — composed once, understood everywhere.

**Connections.** Your connections live inside Smart Mail — it is part of the same presentation. Who are your connections? They got there by **action**: you messaged someone, you clicked Connect on their profile, or you joined their world, business page or group — and you were connected (the Connection Law, ruled 2026-12-04). The contacts panel is a preview — your highest-match people on top, searchable — and everyone lives in the lists.

**Smart Lists.** In Shawn's definition: **Smart Lists are simply your connections, organized in lists — the ones you mail and the ones you instant-message.** A connection's category *is* where it connected from, and the lists are how you reach a whole group at once: everyone you're connected to on a feed, a topic, a world — one list, one message. You can delete a connection, and you can re-categorize it into any list.

## 3. THE DIFFERENCE FROM OTHER SYSTEMS

Other systems split your communication across apps and force one mode on you: this app for strangers, that one for friends, another for your town, another for your hobby — each with its own list, its own rules, its own silence. **Smart Mail is one communication tool that works at any scope the citizen chooses:**

**worldwide · local · any topic · just you and your friends · private or public**

One tool, every scope, your choice — because the lists, the connections and the feeds are one system, the same conversation home stretches from a note to one friend to a message to everyone you're connected with in Canada, without changing rooms.

## 4. THE LANGUAGE PROMISE — STATED HONESTLY

By the ruled behaviour, communication converts to the **receiver's** language automatically — typed, voice, live audio, and mail: you write in yours, they read in theirs. The state, plainly: **the translation engine is proven** (closed 10/10 on 2026-11-14, Cloudflare Workers AI) — **and it is NOT wired into the mail build yet.** This anatomy does not claim it live. When the wiring lands, this section's second sentence changes the same pass.

## 5. THE HONEST STATE — 2026-12-04

- **Built, live, proven:** the unified build at mail.nayanet.app/\<name\> — sealed identity wired in, conversations loading, real messages sent and read back, wrong key and forged sender refused, the public-read privacy hole closed (2026-12-03, ~13:23 MST). The presentation pass is live (8.5/10): the example conversation with Naya as the empty state, the mode pills off the composer, photo-fill at the rim's own level. Mail carries NO rating and NO sharing: Rate the Intelligence and the Love/Like/Comment/Share row belong to feed notes and posts only — never to a letter, never inside a conversation (Shawn's ruling, 2026-12-04).
- **Partial, in plain words:** the **feed↔side-contacts coupling is not built** — the Three Engines audit said so and it stands: the contacts you see don't yet re-form around the feed and category you're in, the way the Feed anatomy describes as law. The Organizer auto-filing connections by category is likewise partial (the audit's verdict), not done.
- **In flight today:** the consolidated presentation lane (messenger-default-view) — auto-open the most recent conversation, one contained frame with one sidebar, the Mail↔Messenger toggle sticky at the frame's bottom, message boards rebuilt as the Hub's elevated inner-board construction, and **the removal of the centred Rate the Intelligence row an earlier pass left in mail** (the ruling above). Until that lane lands and is checker-passed, a citizen may still see pieces the law has already removed; the lane's report, not this paragraph, will record the cure.
- **Named remainders (from the presentation pass):** jewel bullets in mail letters are unproven on a live overview letter (no proof citizen holds one — rendered proof exists on local demo data only) · "SCHEDULED" trims to "SCHEDU…" at phone width · the contact card's action balls were wired in round 2 (audio → the voice-note composer in that person's DM thread; video → the video room with an audio-only toggle) and are live — the independent checker's re-proof of the audio path is still owed (checker GOES BACK 7.5/10 on proof reproduction, not on the wiring) · no INFO/history control in the conversation head yet · the device key works like a pairing token rather than a strong secret — flagged for Shawn's ruling.

## 6. WHERE IT LIVES

The build of record: `messenger-mail-overlay.html` (unified-f5c lineage), served at mail.nayanet.app. The data: Supabase project `dahisasgpfvziswqvmvm` — the mail tables under their sealed policies (the permissive public-read policy on `smart_mail_threads` was removed 2026-12-03; an ordinary read is refused outright), and citizens' photos read from the same Vault rows the Hub writes.

## 7. VERSION RECORD

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-04 | The official anatomy, locked in as a major component of the set: one thing at the sealed address, never read by law, one composer, Messenger/Connections/Smart Lists inside it, one tool at any scope — and the honest state (translation proven, wiring not built; feed↔contacts coupling partial). Source text for the existing Space `the-anatomy-of-smart-mail-and-smart-messenger` and for the Smart Mail chapter of *The Anatomy of Naya* — one source, three homes, no drift. |
| 1.1 | 2026-12-04 | Accuracy correction (Shawn's ruling, 2026-12-04 ~11:54 MST): mail has NO rating and NO sharing — an earlier presentation pass had centred Rate the Intelligence in mail; the honest-state line is corrected. Rate the Intelligence and the Love/Like/Comment/Share row belong to feed notes and posts only. |
| 1.2 | 2026-12-04 | Accuracy corrections (Anatomy Scorecard lane): §5 gains the in-flight consolidated presentation lane (which carries the rating row's removal); the stale remainder "the contact card's audio/video jewels don't yet open the room" corrected — round 2 wired them live; the checker's re-proof of the audio path is what remains owed. |

*Every conversation you have, in one sealed home — at any scope you choose.*

