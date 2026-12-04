# SN-4920 — The Anatomy of the Auto Organizer

**Filed:** 2026-12-04 · **Source:** the official anatomy, locked in by Shawn's order 2026-12-04 · **Space:** `the-anatomy-of-the-auto-organizer` · **Full document:** `~/workspace/team-nitro/engine-anatomies-20261204/THE-ANATOMY-OF-THE-AUTO-ORGANIZER.md`

## In a Nutshell

- Your world, arranged before you even ask — the Auto Organizer files everything that arrives into category, topic and subtopic by default, so a hundred notes become ten shelves, not one scroll.
- The citizen is never stuck with the machine's filing: rename it, move it, make your own category, or just tell Naya — the machine's choice is a draft, the citizen's word is final.
- Honest state, 2026-12-04: the layered decider is live and its learning loop ran today (233 categories learned); its judgment layer is unexercised and it does not yet organize citizens' own Vault content.

## Hook

Your world, arranged before you even ask.

## The Anatomy (the official document, whole)

# THE ANATOMY OF THE AUTO ORGANIZER

**The official anatomy — locked in by Shawn's order, 2026-12-04.** One engine, one anatomy. This is the record the team refers back to; it lives as a Space in the sidebar beside the other anatomies.

> **THE STANDING RULE:** this document and the algorithm are one thing in two forms. **The Space is the record; Supabase is where the algorithm lives.** Any change to the algorithm updates this anatomy in the same pass — a new version, the change named, the date set. If this page and the live system ever disagree, one of them is wrong and it is fixed the day it is noticed.

**Version 1.1 — as-built, 2026-12-04.** This version reconciles the Ultimate Organizer design (v1.0, `~/workspace/team-nitro/ultimate-organizer-20261204/`) with the system as it actually stands today. Every live claim below was verified on 2026-12-04 against the live Supabase project `dahisasgpfvziswqvmvm` — the live schema read through the OpenAPI spec, live row reads, and live function executions through `sb-api` — plus the algorithms-to-ten owner lane's Round 1 and Round 2 reports from the same day. Where v1.0 said "filed, not applied," this version says what has since been applied, because it has been.

---

## WHAT THIS MEANS FOR YOU

You never have to organize your own stuff. Every note, picture and person that arrives in your world is filed for you — into categories you can see, rename, or change any time you're not happy with them. One hundred notes become ten tidy shelves, not one endless scroll, and anything you've ever saved is findable in seconds, under the name you yourself would give it. That's the Auto Organizer: your world, arranged before you even ask.

## 1. WHAT IT IS

The Auto Organizer is NayaNET's **organization engine** — the part of the system that decides where everything belongs. It is not a page and it has no screen. A citizen never opens it. A citizen opens their Hub, their Mail, their Connections — and finds their whole world already arranged. The Organizer did that.

It organizes three things: **content** (Smart Notes, Naya Notes, posts, pictures, videos), **people** (a connection's category is where they connected from), and **the inside of the Smart Vault** (everything stored structured, so it can be recalled in seconds).

It works **by default**. Nobody has to file anything by hand. The system recommends feeds and categories, and nobody is stuck with the recommendation: a citizen can save a Smart Note to a different category, make their own category, add notes to a category or delete notes from it — every category is a **Smart Note list** the citizen can edit — or simply tell Naya, "put all these Smart Notes in this category," and she creates the Smart Tab and files them there.

It is the second generation. The first organizer, built in November, read a record's own words and invented a category out of them — it filed a system heartbeat test under a category chewed from its own title, filed a connect event as if it were an article six times, and scored a photograph's raw data into a drawer. It also could not run at all under the key the live system serves with, and it was silent from November 9. The Ultimate Organizer is its replacement: an organizer whose first virtue is knowing what kind of thing it is holding, and whose categories are only ever born from a human's word or a human-confirmed pattern.

## 2. HOW IT THINKS — THE FOUR MINDS IT LEARNED FROM

The design began by studying the four great ways the world has organized things, taking the best of each, and answering each one's failures with a decision of its own.

**The Library** gives every subject a governed name and a fixed address, so a stranger can walk in among millions of books and go straight to the right shelf. *We take* its governed taxonomy and its shelf logic — category, then topic, then subtopic. *Its holes:* the taxonomy is frozen for decades, and one book gets one shelf. *Our answer:* our taxonomy evolves — citizens name their own categories instantly, shared ones grow by confirmed proposal — and a note gets one home **plus honest links** to its other shelves.

**Google** barely files at all; it indexes everything and ranks at the moment you ask. *We take* its supreme lesson — if you can find it in seconds, the system is working — and its insight that connections are a form of organization. *Its holes:* its order serves advertisers and engagement, not you; it indexes but does not keep; and it never tells you why a result stands where it stands. *Our answer:* our ranking has one master, the citizen, and nothing to sell; the Smart Vault **keeps** the citizen's actual world, arranged; and every placement the Organizer makes **can say why** — which layer decided, at what confidence, from what evidence.

**The AI way** organizes by meaning — texts that mean similar things sit near each other, even when they share no words. *We take* meaning-sensitivity and learning from exposure. *Its holes:* it cannot explain itself, it echoes its own mistakes back as confidence, it drifts silently, and left alone it names things the way the November organizer did — labels no human could read. *Our answer:* every decision carries its evidence in words; **machine placements are never allowed to teach the system** — only human-confirmed filings are lessons; learning that would move things too far is held for review instead of landing; and **no category is ever named by a machine**.

**The Machine way** — the database's own logic — addresses everything by key and answers the same question the same way in microseconds, forever. *We take* all of it for the floor of the system: bounded work, idempotent writes, resumable passes — why the Organizer cannot time out. *Its hole:* it has no judgment at all; it will file a photograph as text, perfectly, forever. *Our answer:* the machine runs only the layers where certainty exists, and is forbidden the layers where judgment lives.

## 3. HOW IT WORKS — THE LAYERS, IN ORDER

Every arriving thing is decided by the first layer that can honestly decide it. Lower layers never overrule higher ones. Only the citizen overrules everything.

- **Layer 0 — Intake: what kind of thing is this?** Before any category question: is it content, profile data (a motto, a photo — pieces of who the citizen *is*), an event (a connection arriving, a board opening), or a payload (a picture's data)? Each kind goes to its own home. Only genuine content is ever category-filed. This single layer removes every November failure before any intelligence is spent.
- **Layer 1 — The signal: someone who knows already said.** A note filed by a human — under a folder, into a list, by a Save, by telling Naya — files exactly there, at full confidence. A named filing is a certain filing.
- **Layer 2 — The citizen's own patterns.** Unnamed content is compared against the fingerprints of *this citizen's* categories, learned only from their own confirmed filings. A fingerprint must stand on at least three confirmed members before it may decide, and it must win clearly — a near-tie is never decided silently.
- **Layer 3 — The shared taxonomy.** The network's governed category list, seeded from the team's human-filed corpus. This is where a new citizen's world is filed until their own patterns grow.
- **Layer 4 — Judgment, honestly labelled.** The residue: two good homes too close to call, or no home yet. The item files to the safest sensible home **and is flagged for review**, with the contenders written down — or to the General shelf, visible and counted. Nothing is ever dropped, and no drawer is ever invented to hide uncertainty. An optional model call may choose *among the named contenders only*; the system works completely without it.

**How categories are born — the Anti-Self-Match Law:** a category may **never** be created from the item being filed. Categories are born three ways only: a human names one; a citizen's own Save or Ask Naya creates one; or five or more similar items gather on the General shelf, the system **proposes**, and a human confirms. Labels must be words a person can say out loud.

**How it learns — learn, understand, evolve:** each category's fingerprint is rebuilt from its **human-confirmed members only** (learn). A rebuild that would shift a fingerprint by more than a third is **held** and named in the review queue instead of landing (understand). Confirmed proposals grow the taxonomy; empty drawers are flagged for merging (evolve). Every pass writes an evidence row, so the loop's health is one readable number.

**Why it cannot time out:** filing one note costs work proportional to that note alone — a capped read of its text, a comparison against a capped set of fingerprints. Batch work walks a cursor in chunks and can resume mid-pass. A filing failure never blocks a citizen's save; it queues and retries. Nothing in the design scans, so nothing in the design can grow into a timeout.

**Proof, on the real corpus (offline proof, 2026-12-04):** the 19 historical November filings re-decided — 13 routed to their proper records; "Heartbeat test" lands in General with a review flag instead of a self-made "alive" category at 100. Hold-out agreement with the human filing: **47.9% top choice, 65% top two** — against 11.3% for the old approach. All 104 uncategorized citizen notes placed; zero self-matches anywhere.

## 4. HOW IT CONNECTS

- **The Smart Vault** is its home and its material: everything the Vault holds is what the Organizer arranges, and every filing is written back into the Vault's own record, so recall — by category, by topic, by term, by person — is a lookup, not a hunt.
- **The Smart Tabs** are its face: a tab is a category holder; what the Organizer files under a category is exactly what the tab shows. Tabs are editable and relabelable, and a tab can also carry a URL.
- **The feeds** render its filings; **the coupling rule** runs through it: the selected category drives the feed, and the feed drives which people stand beside it. (The feed side of that coupling is built; the people side is named in §6.)
- **Smart Match** works *inside* the world the Organizer arranges — the Organizer organizes the people, Match matches them. The two engines share the same word-machinery in the database and remain two jobs.
- **Mail and Connections** receive the same organization on the people side: a connection's category is where it connected from, and Smart Lists are categories seen as lists.
- **The walkthrough** feeds it from the first second: every answer a citizen gives lands in their Vault already structured, and the Organizer's layers are what turn that record into their arranged About, Skills, and Settings.

## 5. WHAT IT IS FOR

So that **no citizen ever has to organize their own stuff**. A hundred notes arrive as ten shelves of ten, not one endless scroll. Everything is findable in seconds, by the name the citizen themselves would give it. The citizen's corrections make their own organizer smarter about their own world, and the collective corpus teaches the shared shelves — while no citizen's private world ever teaches anyone else's. The output is judged from the citizen's chair: not whether the machine is comfortable, but whether the human finds their thing, first try, under the name they would have chosen.

## 6. WHAT IS BUILT, WHAT IS PARTIAL, WHAT IS NOT BUILT — THE HONEST STATE, 2026-12-04

**Built and live today:**
- **The layered decider is live.** The rescue the design called for was applied on 2026-12-04 under Shawn's tap (owner lane migrations 02/03/05): `naya_organize_note(...)` is the front door, deciding kind-first, signal-first, then patterns, then the shared taxonomy, then flagged judgment.
- **The learning loop lives again.** The first governed learn pass ran live on 2026-12-04 (16:47Z): **233 categories learned from the human-filed folder signals, 0 drift holds, ~40 seconds.** The loop had not run since 2026-11-13 while thousands of notes arrived; it runs now. Its health is readable from `naya_category_prototypes.updated_at`.
- **Filings are landing today.** Live read, 2026-12-04: new rows in `naya_note_filing` filed this afternoon (decided_by `judgment` and `shared`), and `naya_note_categories` — empty this morning — holds its first citizen category, created through the Ask Naya door on a test citizen.
- **A real defect was found in the new scorer, fixed, and re-proven the same day.** Round 1's Layer-3 evidence was a scorer bug (Postgres `least()` ignoring NULLs made every category score a constant); the lane caught it with its own adversarial probe, fixed it in migration 05, and the corrected scorer now discriminates properly (design text → Design 21 · contract text → System Design 23 over Governance 18 · gardening → below threshold, honestly General). The record keeps this lesson on purpose: a plausible-looking score is not a proof.

**Partial:**
- **Layer 4's model judgment is unexercised.** The flagged-judgment path works; the optional model call among named contenders has never run. The deterministic fallback stands at 47.9% top choice / 65% top two on hold-out.
- **The learn pass is not yet scheduled.** It is one function call; wiring it to the hourly note-sync cadence is named and waiting on the captain's call.
- **The bake still carries the citizens' daily experience.** The Hub's tabs still run on topics baked in at sync time from each note's GitHub folder filing, because the feed table has no topic column (below). The database Organizer and the bake now agree in design; the feed does not yet read the database Organizer's filings.
- **Citizen-made tabs still save on the device**, not in the Vault — they do not follow the citizen.

**Not built / waiting on Shawn's hand:**
- **The schema packet:** a topic/subtopic home on `hub_smart_notes` (the feed table — verified today: its columns carry no topic), the three missing section columns, a category on `connections`. Schema is Shawn's protected gate; nothing in this lane changed any of it.
- **The people-side coupling:** nothing auto-files a contact by category yet, and the rule "side contacts change with the feed" is not in the code — it waits on the connections category above.
- **The old November function still sits in the database.** `auto_categorize_note` remains present and remains unrunnable under the serving key (permission denied, verified by the tuning lane today). It is superseded by the layered decider; retiring it formally rides the same packet.
- **An independent checker pass on the owner lane's rounds is still owed.** The maker's score stands at 8/10, held there partly for the scorer lesson above. Nothing here is certified.

## 7. WHERE IT LIVES — THE EXACT OBJECTS (verified live, 2026-12-04)

In Supabase, project `dahisasgpfvziswqvmvm`:

| Object | What it is |
|---|---|
| `naya_organize_note(p_note_id, p_note_table, p_owner, p_signal_category, p_signal_topic, p_text, p_title)` | The layered decider — Layers 0–4, the front door |
| `naya_classify_intake` · `naya_best_match` | The kind decision and the fingerprint scorer (migration 05 carries the corrected scorer) |
| `naya_learn_pass(p_owner)` · `naya_learn_prototype_v2` · `naya_build_prototypes` | The learn step — human-confirmed filings only, with the drift hold |
| `naya_general_watch` | The General-shelf cluster watcher — proposes only, never creates |
| `naya_file_note(...)` · `naya_create_category` · `naya_file_notes_to_category` | The filing write, citizen category creation, and the Ask Naya intake |
| `naya_note_filing` (`note_id, category_name, match_score, filed_at, note_table, topic, subtopic, layer, decided_by, review`) | The filing record — where every placement and its why lives |
| `naya_category_prototypes` (`category_name, owner_alias, term_signature, member_count`) | The fingerprints, per citizen per category |
| `naya_note_categories` (`owner_alias, name`) | The citizen's own category list — their Smart Tabs, in the store |
| The `sm_*` family | The shared word-machinery (terms, stems, concepts) — also Smart Match's |
| `auto_categorize_note(p_note_id)` | The November organizer — present, unrunnable under the serving key, superseded |
| `hub_smart_notes` · `naya_notes` · `media_notes` · `connections` | The shelves it files: the feed/Vault table, citizen notes, media, and the people |

## 8. VERSION RECORD

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-04 | The Ultimate Organizer as designed, programmed, and proven offline: five layers, the Anti-Self-Match Law, ground-truth-only learning, the four-minds synthesis. SQL filed, not applied. |
| 1.1 | 2026-12-04 | As-built reconciliation, locked in as the official anatomy: the decider applied live, the first governed learn pass run (233 categories), filings landing, the scorer defect found/fixed/re-proven and recorded, and the honest remainder named — Layer 4 unexercised, scheduling unwired, the schema packet and the checker still owed. |

*Vault remembers. Organizer places. Match connects.*

