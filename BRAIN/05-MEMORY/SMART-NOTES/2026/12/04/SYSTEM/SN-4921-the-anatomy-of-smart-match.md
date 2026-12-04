# SN-4921 — The Anatomy of Smart Match

**Filed:** 2026-12-04 · **Source:** the official anatomy, locked in by Shawn's order 2026-12-04 · **Space:** `the-anatomy-of-smart-match` · **Full document:** `~/workspace/team-nitro/engine-anatomies-20261204/THE-ANATOMY-OF-SMART-MATCH.md`

## In a Nutshell

- The right people, already there — Smart Match reads each citizen's world and finds who belongs with whom, by percentage, with the reasons shown, through a privacy gate that never surfaces anyone against their will.
- Connection happens when action happens: message someone, connect on their profile, join their world — and you are connected; the higher the match, the higher they show in your feed.
- Honest state, 2026-12-04: switched on and proven since 2026-12-02; two of its three known defects were fixed and re-verified live today; the pool is still mostly test worlds, calibration provisional, matches not yet inside the Hub feed.

## Hook

The right people, already there.

## The Anatomy (the official document, whole)

# THE ANATOMY OF SMART MATCH

**The official anatomy — locked in by Shawn's order, 2026-12-04.** One engine, one anatomy, published as a Space in the sidebar so it can always be referred back to and reviewed.

> **THE STANDING RULE:** **the Space is the record; Supabase is where the algorithm lives.** Every object named below was verified on 2026-12-04 against the live project `dahisasgpfvziswqvmvm` — the live schema through the OpenAPI spec, and live executions of the match function itself through `sb-api`, run by this lane today. Where this document and the live system disagree, the live system wins and this document gets corrected the same pass.

**Version 1.0 — 2026-12-04.** Built from the Match chapter of *The Anatomy of the Three Engines* (2026-12-04), the standalone Match anatomy written the same morning, the switch-on proof of 2026-12-02, and the tuning lane's scorecard of 2026-12-04 — with the defect statuses re-verified live today, because two of them changed.

---

## WHAT THIS MEANS FOR YOU

You never have to hunt for your people. The moment your world exists, the system finds the people who belong in it — the ones who share your topics, your goals, what you're building — and shows you the percentage and the reasons, so you can choose who to connect with. And nobody is ever shown you against your will: set yourself unfindable, and you simply don't appear. That's Smart Match: the right people, already there.

## 1. WHAT IT IS — THE MASTER GAME OF MATCH

Smart Match is the third engine of NayaNET. The Vault remembers everything. The Organizer puts everything in its place. **Match finds what — and who — goes together.**

It plays what Shawn called *a master game of match* with content, people and connections. It reads a citizen's world — what they said about themselves in the walk, the topics their world carries, what they are building and what they are looking for — and it finds the people and content that belong with them. Every match it offers comes with a percentage and with its reasons. Nothing is matched in the dark, and nobody is matched against their will.

Match is an engine, not an interface. The citizen never opens "Match." The citizen opens their Hub, their Connections, their mailbox — and Match is underneath, deciding which faces appear on the cards, in what order, carrying what percentage.

One distinction matters: **Smart Match matches citizens to citizens (and, by design, citizens to content).** It is not the mail system's sender matching (`smart_mail_thread_sender_match` — a separate function, sealed by the mail privacy law), and it is not the applicability matcher for intelligent blocks (§2.5). Three different machines, three different jobs; only the first is this anatomy.

## 2. THE CONNECTION LAW — HOW PEOPLE ACTUALLY CONNECT

Shawn's law, ruled 2026-12-04, governs everything Match does:

**Connection happens when action happens.** People find you automatically, by match: the higher your percentage of match with someone, the more likely you are to show up in their feed and their sidebar — you don't have to hunt for people, and they don't have to hunt for you. Search stays open: anyone can be searched by topic or by location, and they show up by their **alias profile** — never a public profile — and you choose to connect.

The moment someone acts, they are connected: they message you, or they click Connect on your profile, or they join your world, your business page, your group — action makes the connection. If you're connected, you can message them; and on a feed — Canada, say — you can message everybody you are connected to on that feed at once. A connection can be deleted, and it can be categorized into any Smart List. And a connection always shows up in the feeds where your match percentage with them is highest — the feed itself is ordered by that percentage: **the higher the match, the higher they show.**

## 3. HOW IT WORKS

### 3.1 What it reads — the citizen's own world record, from the Vault

Match's candidate pool and its inputs are one table: **`citizen_worlds`** — the world record the walk writes into the Vault's store when a citizen completes it. Each row carries `alias` and `name`; `answers` (jsonb) — everything they said about themselves in the walk; `topics` (text array) — the topics their world carries; and `settings` (jsonb) — including the one setting the gate lives on: **findability**.

This is the load-bearing fact of the engine, and it is proven, not hoped: **Match is the one engine that works from the Vault today, per citizen, individually** — exactly the behaviour Shawn defined. It does not read the public feed, it does not read anybody's mail (mail is never read — the privacy law has no exception), and it does not read the general intelligence index.

The pool is sealed the way a memory system should be: `citizen_worlds` is closed by row-level security. An ordinary read returns nothing — the seal working, not an empty table. The counts on record come from service-key reads: 103 world records on 2026-12-02 before switch-on, 104 after.

### 3.2 The gate — nobody is surfaced against their will

Before any scoring happens, a citizen passes or fails **the privacy gate**. The gate is not a filter applied afterwards; it is the serving path itself. The live Cloudflare worker `naya-welcome` serves matches only through **`gatedMatchesFor(env, …)`**, called by the walk completion (`apiComplete`), the owner's page (`apiOwner`), the public world page (`worldPage`), and the route **`POST /api/welcome/matches`**. The old ungated path still exists in the worker's bytes as a definition only, with zero call sites. There is no flag and no toggle — the switch *is* this wiring.

What the gate enforces, every row, every time:

- **Findability.** A citizen whose settings say `findable: false` is never surfaced — not scored low, *absent*.
- **Consent scope.** Every match row that leaves the gate carries `action: connect_offer`, `consent_scope: connect_offer_only`, and `grants: []` — a match is an *offer to connect*, nothing more. It grants no access, opens no page, shares no answer.
- **No leaks.** The public world page renders the connect layer with zero candidate aliases, zero answer phrases, zero internal strings — proven at switch-on by direct read of the served page.

The refusals were proven, not assumed: in the switch-on proof, a deliberately **disjoint** test citizen was never surfaced, and a deliberately **hidden** test citizen (overlapping world, `findable: false`) was never surfaced. The gate holds in both directions.

### 3.3 How a match is scored — the percentage, with its reasons

Scoring lives in two places that are kept honest against each other:

**The worker path** (what citizens are actually served): `gatedMatchesFor` compares the citizen's world against every other world the gate lets through and produces, per match, a **score**, a **coverage** figure, and **reasons** — plain statements of why these two worlds fit: the shared terms, the shared goals, the wanted connection. In the switch-on proof, the test citizen received **12 matches, and 100% of them carried reasons**.

**The SQL twin** (the same mathematics in the database): **`smart_match(a jsonb, b jsonb, value_record)`** with its supporting family — `sm_terms`, `sm_stem`, `sm_stopwords` (the word machinery), `sm_sig_words`, `sm_concepts`, `sm_family`, `sm_cross` (the meaning machinery), and `sm_coeff` (the weighting). The tuning lane proved execution parity between the live SQL and the Python source of truth on 2026-12-04: identical worlds **65 = 65**, partial **23 = 23**, disjoint **0 = 0**, with identical parts, signals and coverage. (Identical worlds score 65, not 100 — and that is correct by design: a world does not offer what it needs or want what it has. Identity is not complementarity.)

The score is the **percentage on the people cards** — the match % a citizen sees on a Connect card. In the proof, the top match scored **80**, with coverage 80: four-fifths of what the two worlds put on the table lined up. The number is a counted overlap of shared terms, shared goals and wanted connections, weighted by the coefficient machinery — and it always travels with its reasons, so a citizen can read *why* before they ever tap Connect.

### 3.4 Where a citizen meets it today

Match is **ON** — switched on by Shawn's tap, 2026-12-02. It serves in three places, all proven live that day: **the walk completion** (a citizen's first matches arrive in the same response that finishes their walk), **the owner page** (their match scores on their own page, the refused citizens absent), and **the direct route** (`POST /api/welcome/matches`, proven twice consecutively, identical both times).

### 3.5 The second matcher — applicability, a different job

The database also carries **`nayanet_applicability_match(p_context, p_scope)`**, part of the `nayanet_intelligent_blocks` machinery. It answers a different question — *does this intelligent block apply in this context, at this scope?* — matching content-blocks to situations, not people to people. Probed by the tuning lane: empty context → 0.5 (a sane neutral), identical topics → 1.0, disjoint → 0.0. It is named here so the record is complete and the two are never confused.

## 4. HOW IT CONNECTS

- **To the Vault — its source, its ground.** Its pool is the Vault's world records; its inputs are the Vault's answers; its gate reads the Vault's settings. This connection is **built and proven today** — the audit's one clean YES among the engines. And the flow is a loop: a citizen's walk writes their world → the Vault holds it → Match reads it and finds their people → the citizen connects → the connection flows back into the Vault as part of their world. Every new citizen makes the pool one world richer.
- **To the Organizer and the Smart Tabs — category is origin.** The standing law: **a connection's category IS where it connected from.** People related to a topic are meant to sit beside that topic's content; pick a category and both the feed *and* the people change — the coupling rule of §2. The honest state: **the principle is law, the wiring is not built** (see §6).
- **To the Hub Connect panel and Connections — the percentage cards.** Where a citizen *sees* Match is on people: the Connect panel ("Connect with Like Minds") and the Connections surface, where each person is a card carrying their initial ball and their match percentage. The panel is a preview — highest percentages on top, a fixed set, searchable — because **everyone lives in Smart Lists**; the panel shows the front of the shelf.
- **To Mail and Smart Lists — highest first.** In the mail system the contacts panel follows the same law: a preview, highest-% on top, with search — and the whole of a citizen's people lives in **Smart Lists**, organized by the Auto Organizer. The storage underneath is real and populated — `smart_lists` and `smart_list_items` exist in the live schema with a `category` column, verified 2026-12-04. What does not exist yet is the automatic filing of a new connection into its category list (§6).
- **To the walk and the welcome — the first hello.** The completion surface is one of Match's three proven serving paths, so the engine is wired into the joining flow, not bolted onto the finished product. A citizen does not join a silent network and wait to be discovered; the system reads their world the moment it exists and answers with people.

## 5. WHAT IT IS FOR

So a citizen is never alone with their content. A person arrives with a world — a gift, a business, a subject they love. On the old internet, that world sits empty until its owner does all the work of finding everybody, one search at a time. In NayaNET, the network arranges itself around what the person is doing: the moment their world exists, the people who belong in it are already being found — each with a score the citizen can read and reasons the citizen can check.

And the gate is part of the function, not a limitation on it. A network that surfaces people against their will is not a matchmaker; it is a leak. Match's promise is double-sided: *you will be found by the people who fit you — and only by them, only as an offer, only with reasons.*

## 6. WHAT IS BUILT, WHAT IS PARTIAL, WHAT IS NOT BUILT — THE HONEST STATE, 2026-12-04

**Built and live:**
- The gated serving path (worker `naya-welcome`, `gatedMatchesFor`) — ON since 2026-12-02, proven with refusals in both directions.
- The SQL twin and the whole `sm_*` family — present in the live schema, parity-proven against the Python source of truth today.
- **Two of the tuning lane's three named defects are FIXED, re-verified live by this lane today (2026-12-04):**
  - *The empty-field crash* — this morning's scorecard showed `smart_match` erroring on `{"topics": null}`. Executed today: it returns a clean score of 0. **Fixed.**
  - *The two-letter blindness* — the word machinery dropped every word of length ≤ 2, so the topic "AI" was invisible. Executed today with two worlds sharing only the topic "ai": the topics part scores **1.0** and the match scores 40 with the "topics" signal named. **Fixed.**
- The reward of being findable is real: `naya_best_match(p_owner, p_text, p_title)` — the database's best-match door — is also the Organizer's fingerprint scorer; the two engines share the word-machinery by design.

**Partial / still open:**
- **The third defect — the value contract — is narrowed, not closed.** The live twin now answers through a `value_record` argument, and the parity battery agrees with the source of truth on every vector the lane ran. The older disagreement (a bare numeric value scored differently by the twin and the source) is a contract question the packets carry; no surface today calls the twin with a bare number, so nothing citizen-facing turns on it. It stays named until a ruling closes it.
- **Calibration is PROVISIONAL.** It is stamped so in every proof row. The tuning pass that would make the percentages *feel* right — person-to-person first, a floor of 20, three or more signals before a match is offered, the top five feeling right to a human reader — cannot honestly be done until real citizens exist to tune against.
- **The pool is 103–104 world records, almost all test and seat rows.** A real citizen completing the walk today *will* be matched, live, through the gate — against a pool that is almost entirely the team's own test worlds.
- **The concept taxonomy is small and frozen** — 12 concepts, ~66 trigger terms, all from the team's own October vocabulary. It works; it has never grown.

**Not built:**
- **Matches inside the Hub feed — STAGED, NOT LIVE.** Match serves at completion, on the owner page, and on the direct route — not yet inside the feed a citizen scrolls every day, and the feed does not yet order people by match percentage (§2's law, unbuilt on the feed surface).
- **Connection-on-action triggers — NOT BUILT.** The law says messaging, clicking Connect, or joining a world *makes* the connection. No trigger writes that connection when the action happens today; `connections` is written by no automatic path.
- **The category filing of connections — NOT BUILT.** `connections` is `(owner_alias, connected_alias, status)` — no category column, no topic; `user_connections` carries `relationship` but no category either. No code path writes where a connection came from at connect time, and the side panel does not re-render with the feed or the selected category. Schema here is Shawn's hand.
- **Content matching — DESIGNED, NOT BUILT.** Match today matches citizen to citizen. The wider game — this *content* with that topic, this note with the people of its category — has no serving path.
- **The rendered completion walk — OWED.** Switch-on was proven at the API level. A rendered-browser walk at phone width, a fresh citizen's completion *showing* the gated matches on screen, is still owed.
- **A checker pass on this anatomy — OWED.** This is a maker's document; nobody certifies their own work. The tuning lane scored Match quality 7 · effectiveness 8 (SQL) and 8 · 7 (gated worker path); the owner lane's maker score is 9/10 with the checker still owed.

## 7. WHERE IT LIVES — THE EXACT OBJECTS (verified live, 2026-12-04)

In Supabase, project `dahisasgpfvziswqvmvm`, plus the one worker that serves it:

| Object | What it is |
|---|---|
| `citizen_worlds` (`alias, name, answers, topics, settings`) | The pool — every citizen's world record, sealed by row-level security |
| `smart_match(a, b, value_record)` | The SQL twin — the scoring function itself |
| `sm_terms` · `sm_terms_content` · `sm_words` · `sm_sig_words` · `sm_short_terms` | The word machinery — what counts as a term (short terms now included) |
| `sm_stem` · `sm_stopwords` | How words reduce to stems; what noise is ignored |
| `sm_concepts` · `sm_family` · `sm_cross` · `sm_coeff` | The meaning machinery — concepts, families, cross-links, weighting |
| `naya_best_match(p_owner, p_text, p_title)` | The best-match door, shared with the Organizer's scorer |
| `nayanet_smart_connect` · `nayanet_smart_disconnect` | The connect/disconnect doors in the database |
| `nayanet_applicability_match(p_context, p_scope)` | The block fitter — a different job, named so it is never confused with Match |
| `connections` · `user_connections` | Where connections are recorded — no category column yet |
| `smart_lists` · `smart_list_items` | The shelf connections live in as lists — with a `category` column, populated |
| Worker `naya-welcome` — `gatedMatchesFor` | The gated serving path: `apiComplete`, `apiOwner`, `worldPage`, `POST /api/welcome/matches` |

## 8. VERSION RECORD

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-04 | The official anatomy, locked in: the Connection Law as the framing, the gate, the twin and its parity proof, and the honest state — including two of the three named defects re-verified FIXED live on the day of writing, and the unbuilt half (feed surface, connection-on-action, category filing) named in plain words. |

*Vault remembers. Organizer places. Match connects.*

