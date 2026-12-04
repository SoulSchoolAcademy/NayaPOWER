# SN-4922 — The Anatomy of the Smart Vault

**Filed:** 2026-12-04 · **Source:** the official anatomy, locked in by Shawn's order 2026-12-04 · **Space:** `the-anatomy-of-the-smart-vault` · **Full document:** `~/workspace/team-nitro/engine-anatomies-20261204/THE-ANATOMY-OF-THE-SMART-VAULT.md`

## In a Nutshell

- Your memory, working for you — everything a citizen does is kept in one record, in their name, structured like a brain, locked to them alone.
- The save contract: save at the moment of the act, upsert on the record's identity, verify by read-back or it didn't happen, and leave a durable log row — the chain from the walk into About, Skills and Settings is proven end to end.
- Honest state, 2026-12-04: built and proven, with its enforced server-side door landed today; named remainders — the feed table has no topic column yet, and citizens' own tabs still save on their device.

## Hook

Your memory, working for you.

## The Anatomy (the official document, whole)

# THE ANATOMY OF THE SMART VAULT

**The official anatomy — locked in by Shawn's order, 2026-12-04.** One engine, one anatomy, published as a Space in the sidebar so it can always be referred back to and reviewed.

> **THE STANDING RULE:** **the Space is the record; Supabase is where the algorithm lives.** Every load-bearing claim below was verified against the live project `dahisasgpfvziswqvmvm` on 2026-12-04 — the live schema through the OpenAPI spec and live row reads through `sb-api`, this lane's own reads today on top of this morning's Vault anatomy lane receipts. Where something is designed and ruled but not yet built, this document says so in plain words. Nothing here is smoothed over.

**Version 1.1 — 2026-12-04.** This morning's standalone Vault anatomy (v1.0) is the base. This version corrects two of its honest gaps that closed *the same day*: the Vault now has an enforced server-side door, and the package choice now has a home. Both corrections are marked where they land.

---

## WHAT THIS MEANS FOR YOU

Everything you do here is remembered — in one place, in your name, locked to you alone. Your answers set up your pages automatically; what you save is kept for good; anything you've put in can be brought back in seconds. You never have to wonder where something went, and nobody else can read your brain. That's the Smart Vault: your memory, working for you.

## 1. WHAT IT IS — THE CITIZEN'S BRAIN

The Smart Vault is the citizen's brain.

It is their data system and their memory system in one. Everything the citizen does flows into it, from the very first second — the name they type at the door, every answer in the walk, every setting they touch, every note they save, their photo, their links, and now their package. Nothing a citizen does is supposed to live somewhere else first. The Vault is where a citizen's whole world is kept, as one record, in their name.

Three things it is **not**:

- **It is not an interface.** There is no Vault page, and there never will be — Shawn ruled it on 2026-12-01 and the old standalone Vault page was deleted on his direct order that day. The Vault is an engine, not a feature. The citizen never looks at the Vault; the citizen looks at pages, and the pages look at the Vault.
- **It is not Project Intelligence.** Project Intelligence is the Vault's front door — the workspace where a citizen picks a project and puts their project intelligence in. What they put in, the Vault holds. The door is not the house.
- **It is not a pile.** Nothing in the Vault is random stuff thrown in. It is stored smartly, structured, organized — because a brain you cannot recall from is not a brain. Section 3 is how.

**Why "brain" is the right word:** the system itself works from the Vault. The Organizer and Match do their work *out of what a citizen's Vault holds*, per citizen, individually. A store holds things. A brain is worked from. Section 5 names exactly which parts of the system do that today, and which do not yet — honestly.

## 2. WHAT GOES IN — EVERY INTAKE, AND ITS REAL SHAPE TODAY

Everything goes in. Here is every door into the Vault, and the real storage shape behind each door as it exists today — verified live, 2026-12-04.

### The main shelf — one table, one row per thing

Today the Vault's main shelf is one table: **`hub_smart_notes`**. A citizen's record lives there as one row per answer, per save, per field, under one write contract:

```
IB-VAULT-<alias>-F-<field>
```

One citizen, one alias, one row for each field of their life in the system. Verified live: the first 1,000 Vault rows alone (one read page) span **59 distinct citizens**, every one of them written under the source name `vault-citizen-save`. The fields living on that shelf include identity, motto, country, province, city, industry, skills (the set and each skill), who they connect with, their links (name and address, up to six slots seen), their photo, the Connect sidebar choice (show/hide), and the person themselves — age, gender, language, faith, values, what they stand for, brand, hobby, sport, team, music, and more.

**And, as of today, their package.** The walk's "Choose your package" step used to send citizens to the pricing page anonymously, so the choice had nowhere to land. That break was found and fixed on 2026-12-04: the pricing page now carries the citizen's alias, and the choice writes to the Vault at the moment of choosing — `IB-VAULT-<alias>-F-package`, source `vault-citizen-save`. Verified live by this lane today: package rows are in the store for the proof citizens (`pkgsave20261204a`, `pkgchk20261204b`), and an independent checker re-proved the whole circuit — choose → row lands → Settings shows it cold → the Connect-Your-AI gate unlocks for a member package and locks for Free — **PASS, 9/10**. The package was this anatomy's gap #7 this morning. It is closed.

The walk's story questions ride a second shape on the same shelf — one row per question, keyed by the question's own name (`-Q-vision`, `-Q-mission`, `-Q-gift`, `-Q-goal`, `-Q-promise` all verified live) — and some steps ride numbered rows. Three shapes, one shelf, one contract: **the alias is always in the key, so a citizen's record can always be gathered back in one read.**

### Every intake, door by door

1. **The name at the door → the sealed identity.** The moment a citizen enters their name, the identity is issued — certificate, official mail ID, official URL — with no email required. Its home is its own table, **`nayanet_identities`** (`alias`, `name`, `device_key`, `cert_no` — verified in the live schema), beside **`person_identities`** (the person record: display name, normalized name, a *hash* of the email — never the email in the clear — first seen, last seen). The alias is what the world sees; the key underneath stays private.
2. **Every walkthrough answer → one Vault row per field, at the click.** Enter and Next are save points (the fix40 law, live and proven): the departing step saves at that moment, not at the end of the walk. A citizen who answers ten questions and closes the walk still has ten answers in their Vault — proven store-side, row by row, and re-proven by the walk cause-and-effect audit on 2026-12-04 with fresh citizens (one quit mid-walk with 37 rows already landed; one finished with 54 of 54 verified).
3. **Settings edits → the same rows, overwritten in place.** Settings is the walkthrough itself, sitting in Settings: change the motto there and the same `-F-motto` row changes. One record, never two. Proven: an edit in Settings shows cold on About and on Skills.
4. **The photo → its own row.** `-F-photo` holds the citizen's picture (today: a face-favouring square-cropped image carried in the row itself). The Hub seats it the moment it is saved; Mail reads the same row and seats it on contact cards. Removing the picture empties the row and the citizen's initial comes back — the initial is the picture until a photo replaces it. One honest limit: full-resolution originals would need a storage bucket; that decision is Shawn's.
5. **Smart Notes the citizen saves → the same shelf.** A citizen's saves land in `hub_smart_notes` under their own name. The team's filed corpus arrives by a second road (below).
6. **Naya Notes → their own table.** **`naya_notes`** (`owner_alias`, `title`, `body`, `category`, `list_name` — verified). Verified live: 130 rows, of which only **27 carry a category** — a fact Section 8 does not hide.
7. **Media → its own table, shaped and waiting.** **`media_notes`** is built for images and video (`kind`, `media_url`, `storage_path`, `mime`, `duration_s`, `category`, `list_name`, `transcript`, `summary`, `status` — verified in the live schema). Verified live: **0 rows.** The shelf exists; nothing has been put on it yet.
8. **Links → `smart_links` + `smart_link_daily_stats`.** The citizen's Smart Links (name, target, active) and their click counts, day by day — the numbers the Dashboard and Calendar read. One break was named honestly in §8: the walk wrote links to the Vault but the wiring into this table was found missing by today's audit — the links-wiring lane fixed all three breaks the same day and an independent checker passed it (PASS 8/10); §8 item 6 carries it as CLOSED.
9. **Connections → `connections`.** (`owner_alias`, `connected_alias`, `status` — verified.) The shape is minimal — and minimal is the problem Section 8 names: there is no category on it.
10. **Project answers → through the front door.** A citizen's project intelligence, entered in Project Intelligence, is held in the Vault's store; the project machinery was proven live on 2026-12-03 with projects that survive reload.
11. **The citizen's world record → `citizen_worlds`.** (`alias`, `name`, `answers`, `topics`, `settings` — verified.) Written when the walk completes; this is the record Match reads. An ordinary read returns nothing from this table — it is sealed by row-level security, which is correct behaviour for a memory system. A service-key read counted **103–104 rows** — overwhelmingly test and seat citizens today, recorded honestly.
12. **The team's own corpus → the GitHub road.** Smart Notes filed on GitHub sync hourly into the same shelf (source `github-sync`; the sync heartbeat counts **3,549 notes** in the corpus). This is the one intake that is not a citizen's own doing — it is the network's published intelligence arriving on the same shelf the citizens' records live on.

### The save log — the Vault remembers its own remembering

Every save attempt writes a durable log row of its own (`IB-VAULTLOG-<alias>-<timestamp>`, source `vault-save-log` — verified live). If a save is ever questioned, the log answers: what was sent, when, and whether the store read it back. The Vault does not just hold the citizen's memory; it keeps the receipt of every act of remembering.

### The enforced door — new today

This morning's anatomy named the Vault save contract's one weakness: it lived in page code and convention, not in the database. **That closed today.** **`naya_vault_save(p_ib_id, p_author, p_title, p_body, p_source)`** is live (owner lane migration 03, verified in today's schema read by this lane): a server-side door that validates the `IB-VAULT` ib_id shape and refuses anything outside the contract, upserts on `ib_id`, and appends the `IB-VAULTLOG-` save-log row. Live-proven by the owner lane: an RPC upsert reads back the new value; a plain duplicate REST insert still conflicts. The pages keep their proven path (fix31/fix40 undisturbed) — this is an additional enforced door, and it lifts the Vault save to the strongest machinery in the system: the tuning lane scored it quality 8 · effectiveness 9 *before* the door existed; the owner lane's maker score for the Vault is now 9/10, checker still owed.

## 3. HOW IT'S ORGANIZED INSIDE — STRUCTURED FOR RECALL

A brain is not a box. The Vault is organized so that anything in it can be **found and recalled in seconds** — in Shawn's words: *"if we're going to store it there, it can't just be random stuff thrown in there. It has to be structured smartly."*

The structure has four layers:

1. **By citizen.** The alias is in every key. One citizen's whole record gathers in one read, and no other citizen's rows ever mix into it. Per citizen, individually — already true today.
2. **By field.** One row per thing means any one thing can be recalled without dragging the whole record with it. About needs the motto; it reads the motto row. Recall is a fingertip, not a shovel.
3. **By category → topic → subtopic.** The library logic, Shawn's: a car is the category; Mercedes, Honda, Ford are the topics; the models are the subtopics. This is the **Organizer's** layer — the Smart Tabs are its face. Its state changed today: the database Organizer's layered decider is now live and its first governed learn pass ran (233 categories learned from human-confirmed filings) — see the Organizer's own anatomy. What still does not happen: the Organizer does not yet read citizens' Vault rows as its material — its working corpus is the filed notes — and citizen-made tabs still save on the device. Section 8 carries the whole truth of this layer.
4. **By day.** Everything is day by day in the Calendar — the Vault's contents are dated, so a citizen's memory can be walked day by day, the way the Ultimate Timeline promises.

## 4. HOW IT WORKS — THE CONTRACTS UNDERNEATH

### The save contract

Every Vault save obeys one contract, proven in the fix36/fix40 lanes and re-proven today:

- **Save at the moment of the act.** Enter/Next saves the departing step at that click. Settings saves at the edit. The photo saves at the upload. The package saves at the choice. Nothing waits for a "finish" that might never come — the old disease (a save that only began after two welcome-worker round trips, losing everything if the citizen left inside ~25 seconds) was found at the root and killed.
- **Upsert on the key.** Saves write on `ib_id` with merge-on-conflict: the same step saved twice is the same row, corrected — never two rows, never a duplicate record.
- **Read-back or it didn't happen.** A save counts only when the store reads it back. The save writes, then verifies by store read, retries once on a partial land, and writes the durable log row. "Saved" is a proven state, not a hopeful one.
- **One honest limit, named:** a value saved and later deliberately cleared to empty leaves its earlier row standing — the store grants the page's key no DELETE on those rows (probed: permission denied). Lifting that is a permissions change, and permissions are Shawn's hand.

### The sync path

The team's corpus flows one way: **GitHub → hourly sync → the shelf → the baked Hub.** The sync reads each filed note, derives its topic from its own filing, and writes the note's sections into `hub_smart_notes`. Two honest facts ride with it: fields the table has no column for are **dropped at write** (Section 8), and the sync reports 42 standing 404s on stale paths in the note map — the corpus arrives, but 42 old addresses in the map answer to nothing.

### Retention — the memory's own law

- **Unsaved** conversations and notes **distill to their essence after a week** — the system keeps what matters and lets the rest go.
- **Saved** notes are **kept for good**, locked in the citizen's own Vault.
- **Deletion** runs on the citizen's clock: by default a week; the citizen may choose **a day to a month — never longer than a month**.

## 5. HOW IT CONNECTS — WHO READS FROM THE BRAIN

One record, every page. The walk writes it; the pages read it; a change anywhere is the same record changing.

| Reader | What it reads from the Vault | State |
|---|---|---|
| **About** (about.nayanet.app/\<name>) | The walk's rows — motto, vision, goal, mission, and the rest of the story fields | **Proven** — renders cold from the rows; a Settings edit shows on About cold |
| **Skills** (skills.nayanet.app/\<name>) | The same record — gift, benefit, unique, work, at their stations | **Proven** — the skipped benefit, filled in later in Settings, shows at its Skills station cold |
| **Settings** (settings.nayanet.app/\<name>) | The walk itself, as the set values — it reads and writes the identical rows; the package row now included | **Proven** — fix31 live; one record feeding all three, both directions |
| **The Hub** | The name it greets by, the photo it seats, the links row, the sidebar choice, the package behind its doors | **Proven in part** — photo seats from `-F-photo` on load; initials restored when no photo exists. **Named break:** today's audit found the Hub cover still wearing the demo face ("Naya / Together we grow") for a fresh citizen while their real name, motto, links and photo sit in the Vault unused — the greeting knows them, the cover doesn't. A fix lane is on it. |
| **Match** | `citizen_worlds` — the citizen's own answers, topics, settings | **Proven** — the one engine that works from the Vault today; gated, live since 2026-12-02 |
| **Mail** | The sealed identity (whose mailbox it is) and the photo rows (seated on contact cards) | **Proven** — land cold and it is your mailbox; a wrong key is refused, an outsider sees nothing |
| **The welcome seam** | The identity at name entry — enrollment starts the moment the name goes in, so Day 0 is waiting in their mail when they land in the Hub | **Proven** — mock week: Day 0 delivered 49 seconds after enrollment; Days 1–10 all delivered |
| **Dashboard** | Smart Link stats, day by day; the citizen's own numbers keyed by their alias | **Proven** — and corrected today: the Dashboard previously showed a flagship record's numbers to every citizen; it now reads each citizen's own record (a fresh citizen sees their true zeros) |
| **Project Intelligence** | The front door itself — what a citizen puts in there, the Vault holds | **Built and proven as a workspace** (fix28 live at project.nayanet.app) |
| **The Organizer** | The filed corpus today; citizens' Vault rows not yet | **Partial — changed today.** Its decider is live and learning (see its anatomy), but it does not yet read the citizen's Vault record as its material. That is the remaining half of the audit's central gap. |

## 6. ITS FUNCTION — WHY IT EXISTS

The Vault exists so the wisdom network can **learn, retain, understand, and grow** — the Naya Node path: **learn → understand → evolve**. A note is taken (learn). It is filed, structured, connected (understand). The system that holds it is smarter than the system that didn't (evolve) — and the next note lands in a smarter system. The Vault is the memory half of that heartbeat. Without it, every session starts from zero and nothing compounds; with it, 1 + 1 = 3.

From the citizen's side, its function is simpler and bigger:

- **The citizen never organizes their own stuff.** The system does it for them, by default, and everything is findable. One hundred notes never arrive as one scroll; they arrive in their categories.
- **Recall in seconds.** Because the record is structured — by citizen, by field, by category, by day — anything a citizen ever put in can be brought back in seconds.
- **One life, one record.** The citizen's world is not scattered across a dozen pages' private stores. It is one brain, and every page they own is a face of it.

## 7. PRIVACY — THE LAW THAT GOVERNS THE BRAIN

- **Mail and instant messages are never read.** No toggle, no exception. The mail tables sit behind the sealed identity, and the old public-read door on the mail threads is **closed** — verified at the deepest level available to an outside key: an ordinary read of `smart_mail_threads` is refused outright.
- **Citizens are their alias.** The world sees the alias, the certificate, the official mail ID. The email underneath — given only at pay time through the payment, or by the citizen's own choice in Settings — is a private key, never shown; in `person_identities` it is held as a **hash**, not the address itself (verified in the live schema).
- **Saved notes are locked in the citizen's own Vault.** Per-citizen isolation is a proven behaviour: a wrong key was refused, an outsider saw nothing, a forged sender was refused. The sealed tables (`citizen_worlds` and its kin) return nothing to an ordinary read — verified again today.
- **Super Admin is Shawn's sealed identity alone** — invisible to a visitor, present for him.
- **One honest flag, carried on the record:** the device key that pairs a citizen to their identity works today more like a pairing token than a strong secret. It was flagged by the mail lane as Shawn's to rule on, and it is flagged here again — the Vault's anatomy does not pretend the lock is stronger than it is.

## 8. WHAT'S NOT BUILT YET — THE HONEST LIST

Each gap with its state and its road. (This morning's list had eight items; two closed today and are recorded as closed in §2 and §5, not quietly dropped.)

1. **No topic column on the shelf.** `hub_smart_notes` has no topic or category column (verified in today's live schema read). The sync reads each note's topic and **drops it at write**; categorization survives only inside the baked Hub page, so no other surface can organize by it. *Road:* the schema packet — Shawn's protected gate.
2. **Three sections have no home.** The same table lacks columns for **What It's Not, Why It Matters, and How It Connects** — those sections live in the baked page only. *Road:* the same schema packet.
3. **The Organizer does not yet read citizens' Vault rows.** Its decider is live and learning from the filed corpus; the citizen's own Vault content is not yet its material, and citizen-made Smart Tabs are saved on the device, not in the Vault, so they don't follow the citizen. *Road:* point the live decider at citizen saves; move human tabs into the Vault contract.
4. **Citizen-made content is barely categorized.** `naya_notes` carries a category on only 27 of 130 rows; `media_notes` stands empty at 0 rows.
5. **Contacts carry no category.** `connections` is three fields and a status. Nothing files a contact by where it connected from, and the feed↔contacts coupling — side contacts change with the feed — is **not built**. *Road:* a category written at connect time (schema, Shawn's hand), and the side panel re-rendered from the active tab.
6. **Links written by the walk reach the links table — CLOSED 2026-12-04.** The cause-and-effect audit proved the break (the walk wrote links to the Vault but never to `smart_links`); the links-wiring lane fixed all three breaks the same day and an independent checker passed it (PASS 8/10, fresh citizen proven end to end). Kept on this list as a closed item, not quietly dropped.
7. **The Hub cover wears the citizen's data — CLOSED 2026-12-04.** The cover-identity seam reads the signed-in citizen's own Vault record (name, motto, link pills, photo-or-initial ball); independent checker PASS 8.5/10. One remainder rides with the Hub arrival work: at Shawn's own seat the live arrival was still starved by the page's observer cascade on 2026-12-04 — the cure is the Hub lane's top priority, and no cover claim is complete until the arrival proof passes from a citizen's seat.
8. **Points live in the Ledger now — the wiring is the surfaces' job.** The Ledger's points layer was built today (see the Ledger's own anatomy); the Vault itself never held points, and still doesn't — points were never the brain's job. The old gap ("points have no home") is closed in the Ledger, not here.

## 9. WHERE IT LIVES — THE EXACT OBJECTS (verified live, 2026-12-04)

In Supabase, project `dahisasgpfvziswqvmvm`:

| Object | What it is |
|---|---|
| `hub_smart_notes` | The main shelf — Vault rows under `IB-VAULT-<alias>-F-<field>`, the filed corpus, the save log |
| `naya_vault_save(p_ib_id, p_author, p_title, p_body, p_source)` | The enforced server-side door — validates the contract, upserts, appends the log row (live today) |
| `citizen_worlds` (`alias, name, answers, topics, settings`) | The citizen's world record — Match's pool, sealed by row-level security |
| `nayanet_identities` (`alias, name, device_key, cert_no`) · `person_identities` | The sealed identity — certificate, mail ID, the private key underneath |
| `naya_notes` · `media_notes` | Citizen notes (130 rows) and media (0 rows — the shaped, empty shelf) |
| `smart_links` · `smart_link_daily_stats` · `smart_link_clicks` | The citizen's links and their day-by-day numbers |
| `connections` · `user_connections` | The people record — no category yet |
| `smart_lists` · `smart_list_items` | The lists view of the store — Connections are Smart Lists |

## 10. VERSION RECORD

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-04 | The standalone Vault anatomy: the brain, the intakes, the save contract, the readers, the privacy law, and the honest eight-item gap list. |
| 1.1 | 2026-12-04 | Locked in as the official anatomy, corrected to the same day's live state: the enforced door `naya_vault_save` is live; the package row now lands (checker PASS 9/10) and gap #7 is closed; the Dashboard's own-numbers fix and the two newly named breaks (links wiring, Hub cover) recorded with their lanes in flight. |
| 1.2 | 2026-12-04 | Accuracy corrections (Anatomy Scorecard lane): §8 items 6 and 7 marked CLOSED with their checker verdicts (links wiring PASS 8/10; cover identity PASS 8.5/10) — they had been left "in flight" after both lanes landed; item 7 carries the Hub arrival-starvation remainder honestly. The closing one-breath no longer claims the Organizer works from citizens' Vault rows today (§8 item 3 is the frontier). |
| 1.3 | 2026-12-04 | Match Game correction: §2 item 8's links sentence brought into line with §8 item 6 — the links wiring is CLOSED (checker PASS 8/10), no longer described as "in flight." Filed into Vault record SN-4922 with the corrected set (Match Game re-filing). |

## THE VAULT IN ONE BREATH

A citizen walks in and gives their name. From that second, everything they do flows into one place, structured like a brain: one record, in their name, organized so anything in it can be recalled in seconds. Every page they own reads from that one record; the system itself works from it — matching them out of their own memory and nobody else's today, and organizing them as the Organizer's reach extends to their own rows (the frontier named in §8, item 3). What they save is kept for good and locked to them alone; what they don't save distills and lets go. The network learns from what the Vault holds, and grows — learn, understand, evolve. The citizen never files a thing. The brain remembers, so the person doesn't have to.

**Vault remembers. The pages show. The citizen lives.**

