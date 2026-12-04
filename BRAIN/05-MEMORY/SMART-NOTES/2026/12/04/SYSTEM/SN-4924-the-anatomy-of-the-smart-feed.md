# SN-4924 — The Anatomy of the Smart Feed

**Filed:** 2026-12-04 · **Source:** the official anatomy, locked in by Shawn's order 2026-12-04 · **Space:** `the-anatomy-of-the-smart-feed` · **Full document:** `~/workspace/team-nitro/engine-anatomies-20261204/THE-ANATOMY-OF-THE-SMART-FEED.md`

## In a Nutshell

- Everything you care about, flowing past in order — the feed is an engine, not a page: the One Flow carries a Smart Note from filing to live on the feed, organized by the Auto Organizer's categories through the Smart Tabs.
- Five hubs — Home, Personal, Business, Worlds, News — shown three at a time, the one you're in first; the News Hub is day-scoped like the Calendar: any day, what was going on that day.
- Honest state, 2026-12-04: the flow runs today; ranking is still pinned-then-newest — ordering by match and by points is law, not yet mechanism — and the mobile reading fix lane is running under Shawn's ten-star order.

## Hook

Everything you care about, flowing past in order.

## The Anatomy (the official document, whole)

# THE ANATOMY OF THE SMART FEED

**The official anatomy — locked in by Shawn's order, 2026-12-04.** The Smart Feed is the fifth engine. This anatomy is a NEW write: the Feed had laws, lanes and a Hub anatomy, never its own engine anatomy. It is published as a Space in the sidebar so it can always be referred back to and reviewed.

> **THE STANDING RULE:** **the Space is the record; the live system is where the feed runs.** Every claim below is grounded in the live Hub and the live store as they stand on 2026-12-04 — the feed table's schema read today through the OpenAPI spec of project `dahisasgpfvziswqvmvm` via `sb-api`, the sync's own record, and the audits and proofs on file from today and this week. Where the feed as ruled and the feed as built differ, this document says so plainly.

**Version 1.0 — 2026-12-04.**

---

## WHAT THIS MEANS FOR YOU

Your world arrives already arranged. Open your Hub and your notes are in their categories, your people are beside them, and the day's intelligence is waiting — no filing, no hunting, no endless scroll. The more you contribute, the more the river honours it. That's the Smart Feed: everything you care about, flowing past in order.

## 1. WHAT IT IS — THE RIVER, NOT THE PAGE

The Smart Feed is the engine that decides **what a citizen sees, in what order, and who stands beside it**. The Hub is the page a citizen opens; the Feed is the machinery underneath that page — how a Smart Note gets from somebody saying "smart note this" to live on a citizen's screen, how ten thousand notes become ten shelves instead of one endless scroll, and how the people beside the feed are the people *of* that feed.

A feed is not one river. It is the same water through five lands — the **five hubs** (§4) — organized by the Auto Organizer's categories through the **Smart Tabs**, with Smart Match deciding who surfaces where. The citizen never operates the Feed. The citizen opens their Hub and their world is simply *there*, arranged, current, and theirs.

## 2. THE ONE FLOW — HOW A NOTE GETS FROM "SMART NOTE THIS" TO LIVE

Shawn's goal #1 is the One Flow: a note spoken or filed once travels the whole system without being touched again. The flow, as it runs today:

1. **A Smart Note is created** — dictated, typed, or filed by the team into the collective corpus on GitHub, the master node. Every note is an intelligent block: In a Nutshell first, then its sections — Child Note, Grandma Note, What It Means, Why It Matters, How It Connects, What It's Not, How to Apply, What's In It For You — with Rate the Intelligence under the sections and Love / Like / Comment / Share at the very bottom.
2. **The hourly sync carries it in.** `sync-smart-notes.py` runs every hour: it reads each filed note, derives its topic from the note's own filing (its folder — the human taxonomy), and writes the note into the feed table, **`hub_smart_notes`**, with source `github-sync`. The sync heartbeat counts **3,549 notes** in the corpus. It is alive and current: SN-4919, the Daily Intelligence Report for 2026-12-03, sits in the table with `created_at 2026-12-04T00:03:57Z`, and Shawn saw it on his own Hub feed the same morning.
3. **The Hub bakes and serves it.** The Hub build carries the notes with their topics baked in, and the feed renders them as boards — elevated graphite boards, the headline featured, the hook centred underneath as a quote (a real hook — what the note means and why it matters, never a filing log line; that law was applied and proven on SN-4919 today), the date and time centred at the top of the In a Nutshell board, the real N small in that board's top-right corner.
4. **The citizen reads, taps, dives.** Next moves *across* — note to note, day to day. Tapping the real N dives *in* — chapter by chapter through the note's depth. The feed is day by day underneath everything: every note is dated, and the Calendar walks the same river by day.

**The honest seams in the flow, named:** the sync writes only the fields the feed table has columns for. Verified in today's schema read, `hub_smart_notes` carries `title, nutshell, human_note, child_note, grandma_note, naya_note, machine_note, what_it_means, whats_in_it_for_you, how_it_applies, source, author, github_path` and its dates — and it has **no topic column** and **no columns for What It's Not, Why It Matters, or How It Connects**. The topic the sync derives is **dropped at write** and survives only inside the baked Hub page; three of the note's sections live in the baked page only. The flow works — a note filed tonight is on the feed tomorrow — but the store underneath it is narrower than the note itself. Closing that is the standing schema packet, and schema is Shawn's hand. The sync also reports 42 standing 404s on stale paths in its note map: the river runs, and 42 old addresses in the map answer to nothing.

## 3. HOW IT IS ORGANIZED — THE SMART TABS ARE THE ORGANIZER'S FACE

The feed never arrives as one scroll. The **Auto Organizer** sorts everything it carries — Smart Notes, Naya Notes, posts, images, videos — **by topic, by default, on every feed**: Collective, Personal, Activity, and News alike. One hundred notes sit in roughly ten categories of ten, one click away.

The citizen's handle on that organization is the **Smart Tabs**: a tab is a category holder. Tap a tab and the feed shows only what belongs there. Tabs are editable and relabelable; organization is a hierarchy — **category → topic → subtopic** (vehicle is the category; Mercedes, Honda, Ford are the topics; the models are the subtopics); and a tab can also carry a URL, so a citizen's saved list of links lives as one tap in the same row. The tab row wears the candy-apple metallic colour flow — blue → green → gold → orange → red → purple → back to blue — ruled this morning, so neighbouring tabs never clash.

**How the organization actually happens today, honestly:** two organizers exist. The one citizens experience is the **bake**: the sync derives each note's topic from its GitHub folder and the Hub's Smart Tabs (v9) build the tab row from those baked topics — 15 distinct topics in the current build (The Ecosystem, Smart Connect, Vision, Design, Proof, Report, Templates, Vault, System, System And Business, Operations, Identity And Decision, Features, Lesson, Naya Notes) — plus the citizen's own tabs, which today save **on the device**, not in the Vault. The second is the **database Organizer**, whose layered decider went live today and whose first governed learn pass learned 233 categories (see the Organizer's own anatomy) — but the feed does not yet read its filings, because the feed table has no topic column to file into. Anything a citizen makes themselves is never categorized by either path today. That is the feed's largest honest gap, and it closes with the schema packet plus pointing the live decider at the feed table and at citizen saves.

## 4. THE FIVE HUBS — THE FEED'S FIVE LANDS

Shawn's model, ruled 2026-12-04: there are **five main hubs** — **Home Hub · Personal · Business · Worlds · News Hub** — and the Hub always shows **three at a time, with the hub you are in first**:

- **Home Hub view:** Collective / Personal / Activity
- **Personal view:** Personal / Business / Collective
- **Business view:** Business / Personal / Collective
- **World view:** World / Personal / Collective
- **News Hub:** Local / Province / Global — and the News Hub is **day-scoped like the Calendar**: go to any day and see what was going on *that day*; the news aligns to the day you're standing in (the Calendar anatomy carries the mechanic; day-scoping the news surfaces rides the same build frontier as the Calendar's day-alignment).

The top-level labels stay **generic** — Home Hub, Personal, Business, Worlds, News Hub — never renamed to the citizen's own names; citizens understand the generic doors and find their own worlds inside them. And because a citizen can have more than one Personal (private, public), more than one Business, more than one World, **sub-tabs** list theirs under Personal / Business / Worlds and they select the one they want — the same pattern the side feed already uses.

**Its state, plainly: RULED, NOT YET BUILT.** Verified against the live Hub today: the Hub still presents the three views it has carried — **Collective / Personal / Activity** — which are the Home Hub view of the five-hub model, already in place. The five-hub switching (Personal, Business, Worlds and News Hub views with their triples, and the sub-tabs for multiples) is ordered work, in the build queue — it is described here because the anatomy records the engine as designed *and* as built, and does not confuse the two.

## 5. WHO SURFACES — MATCH, POINTS, AND THE ORDER OF THE RIVER

Three forces are meant to order the feed, in this order of dignity:

1. **The citizen's own arrangement** — what they pinned, what they saved, the category they selected. The citizen outranks every machine (the Organizer's law, and the feed obeys it).
2. **Smart Match percentage** — people find you by being like you: the higher the match, the more likely they show up in your feed and your sidebar, and a connection always shows up in the feeds where your match percentage with them is highest. On the content side, the Organizer's category drives the feed — tap a category and the feed *and* the people are meant to change together.
3. **Points as authority** — the standing law from the alignment record: **more points, more post weight in the smart and public feeds.** Points are earned through the Smart Ledger (Smart Note 35, Share 20, a Like just 1 — the Ledger's anatomy carries the table), and a citizen's weight in the river is meant to grow with their contribution.

**What is true today, in plain words:** the feed's actual ranking is **pinned first, then newest**. That is all of it. Match percentage does not order the feed today — Match serves at walk completion, on the owner page, and on its direct route, and its Hub-feed surface is staged, not live. Points play **no part** in today's ordering — the law is real, the mechanism is not built; the Ledger's points layer was only completed today, and no feed reads it. And the coupling is **half-built, stated exactly**: the feed half works — picking a category re-forms the feed (the Smart Tab filter is live) — but the people half, **the side contacts and DMs changing with the feed**, is **not in the code at all**: the audit measured the live build and found the active tab's state touches no part of the people panel. These are the feed's named frontiers, not its hidden ones.

## 6. HOW IT CONNECTS

- **To the Smart Vault.** The Vault is the feed's memory: citizens' own saves, records and worlds live there, and the feed table itself is the Vault's main shelf — the same `hub_smart_notes` that holds a citizen's walk record holds the network's published notes. What the Vault cannot yet hand the feed is organization by topic (§3) — the shelf has no topic column.
- **To the Auto Organizer.** The Organizer is the feed's sorter and the Tabs are its hands. Today the bake does the sorting from human folder filing; the database Organizer — live and learning as of today — is the sorter the feed is meant to read, once the schema gives its filings a home on the feed table.
- **To Smart Match.** Match is the feed's people-sense: who belongs beside this content, in this category, for this citizen. Its engine is on and gated; its feed surface is the staged half (§5).
- **To the Smart Ledger.** The Ledger is the feed's authority record: points earned by action are meant to become weight in the river. The Ledger's points layer landed today; the feed reading it is unbuilt (§5).
- **To the Calendar.** The feed is day by day: the Calendar opens any day and shows that day's notes in the same N format (the Intel Today reader, fix25, checker-passed at 8.7/10 and awaiting Shawn's promotion tap). The river and the calendar are the same water, one flowing, one dated.
- **To Mail and Connections.** The people beside the feed are the mail system's people too: the contacts panel is a preview (highest match on top), and everyone lives in Smart Lists, organized by the Organizer — the same categories, the same law, on both sides of the glass.

## 7. THE READING EXPERIENCE — CHECKED TODAY, BEING FIXED TODAY

An engine anatomy records how the engine presents, not only how it computes — and this morning's mobile eye check is part of today's truth. The live feed at phone width scored **4/10**: the board *is* full page (338 of 390 px), the text itself is flat white at the right size, and there are no page errors — but the reading column inside the boards measured only **166 px** (five nested frames each taking a cut), an install prompt hijacked mid-scroll, the same report board rendered twice, scroll drift reproduced fresh, and the feed starting ~1,620 px below the fold. Shawn's order on seeing it: **fix all of it — ten star on mobile**, under the Universal Presentation Law he set the same morning: designed right by construction, extraordinary for every viewer on every device. The fix lane is running (`mobile-feed-fix-20261204`), phone 390 as the judging seat, an independent checker to follow. This anatomy records the check and the order; the lane's report will record the cure, and this section updates when the checker passes it.

## 8. WHAT IT IS FOR

So that a citizen's world **arrives already arranged, already peopled, already current** — and all they have to do is live in it. The old internet hands you a blank box and a search bar and calls it a feed. The Smart Feed is the opposite promise: say "smart note this" once and it is everywhere it belongs; open your Hub and your categories are waiting with your people beside them; contribute more and the river itself honours the contribution. The feed is where all five engines become one experience — the Vault's memory, the Organizer's order, Match's people, the Ledger's authority — flowing past a citizen who never had to file, rank, or hunt for any of it.

## 9. WHERE IT LIVES — THE EXACT OBJECTS (verified live, 2026-12-04)

In Supabase, project `dahisasgpfvziswqvmvm`, plus the machinery around it:

| Object | What it is |
|---|---|
| `hub_smart_notes` (`ib_id, title, nutshell, human_note, child_note, grandma_note, naya_note, machine_note, what_it_means, whats_in_it_for_you, how_it_applies, source, author, github_path, created_at, note_created`) | The feed table — every board the river carries. No topic column; no What It's Not / Why It Matters / How It Connects columns (verified today) |
| `sync-smart-notes.py` (hourly, on the VM) | The One Flow's carrier — GitHub corpus → feed table, topic derived from the note's own filing, 3,549-note heartbeat |
| The Hub build (nayanet.app/hub) — SmartTabs v9 | The serving surface: baked topics become the tab row; pinned-then-newest is the ranking in the code today |
| `naya_note_categories` · `naya_category_prototypes` · `naya_note_filing` | The database Organizer's shelves — live and learning today; the feed does not read them yet |
| `citizen_worlds` + worker `naya-welcome` (`gatedMatchesFor`) | Match's pool and gate — the people-sense, serving everywhere except inside the feed |
| `naya_points_balance` · `naya_reward_for` | The Ledger's points layer — the feed's future weight source; no feed reads it today |
| `hub_daily_intelligence_reports` | The day's report record — the river's daily landmark |

## 10. VERSION RECORD

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-04 | The official anatomy, written new and locked in: the One Flow as it runs today with its seams named (topic and three sections dropped at write), the bake-vs-database organization told straight, the five-hub model recorded as ruled-not-built against the live three-view Hub, and the ranking told in plain words — **pinned-then-newest today; Match-ordering and points-as-weight are law, not yet mechanism.** The mobile reading check (4/10) and the ten-star fix order are on the record with their lane running. |
| 1.1 | 2026-12-04 | Accuracy correction (Anatomy Scorecard lane): §5's coupling sentence narrowed to the truth — the feed half of the coupling (category re-forms the feed) IS built; only the people half (side contacts/DMs changing with the feed) is absent from the code. The earlier wording ("not in the code at all") contradicted the Organizer anatomy's §4 and the live tab filter. |

*Vault remembers. Organizer places. Match connects. The Ledger records. The Feed delivers.*

