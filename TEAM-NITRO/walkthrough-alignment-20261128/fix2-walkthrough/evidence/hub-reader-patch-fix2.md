# Hub-reader patch — read the walkthrough's URL answers (FIX2, Walkthrough side)

## Why this patch exists

The walkthrough now carries every answer in the Hub URL
(`?country=&age=&gender=&faith=&ethnicity=&language=&loves=&skills=&goal=`,
comma-joined lists), because localStorage is per-origin: the Hub origin
(`naya-proof-host.nayapower.workers.dev`) can never read the walkthrough
origin's `naya_walkthrough_identity` key. The staged Hub R23 FIX1 reader
(script `uh-r23-fix1`, verified in the downloaded R23 bytes, 25,001,176 B,
sha `9ed141da1b90d3d1e46dff711a65efca75ab83b78a98df2d9fbf3d6caa564949`)
reads `?name=&alias=&cert=` from the URL but takes `answers` ONLY from the
stored key:

```js
var stored=null; try{ stored=JSON.parse(lsGet('naya_walkthrough_identity')||'null'); }catch(e){ stored=null; }
var answers=(stored && stored.answers && typeof stored.answers==='object') ? stored.answers : {};
```

On a real cross-origin arrival `stored` is null, `answers` is `{}`, and the
reader seeds nothing: About shows only Name/Smart name, Settings rows stay
empty, Skills shows nothing. That is eye walk #2 defect #2, and it is why
Shawn's acceptance bar (answers → Smart Vault → Skills/About/Settings all
set on first entry) cannot pass on R23 as staged — no matter what the
walkthrough writes. The writer side is complete (harness-proved, see
`test-gohub-fix2.out`); this patch is the Hub side of the same handoff.

## The patch (apply verbatim in `uh-r23-fix1`, replacing the two lines above)

```js
  var stored=null; try{ stored=JSON.parse(lsGet('naya_walkthrough_identity')||'null'); }catch(e){ stored=null; }
  /* FIX2 (walkthrough alignment) — the walkthrough carries its answers in
     the URL now (?country=&age=&gender=&faith=&ethnicity=&language=&loves=
     &skills=&goal=, comma-joined lists), because localStorage is
     per-origin and the Hub origin never sees the walkthrough's stored key.
     The URL carry is the fresh walkthrough and wins, exactly like
     ?name=&alias=&cert= already do above. */
  var urlA={};
  try{
    var q2=new URLSearchParams(location.search);
    urlA={country:clean(q2.get('country')),ageRange:clean(q2.get('age')),gender:clean(q2.get('gender')),faith:clean(q2.get('faith')),ethnicity:clean(q2.get('ethnicity')),language:clean(q2.get('language')),loves:list(q2.get('loves')),skills:list(q2.get('skills')),goal:clean(q2.get('goal'))};
  }catch(e2){}
  var storedA=(stored && stored.answers && typeof stored.answers==='object') ? stored.answers : {};
  var answers={country:urlA.country||clean(storedA.country),ageRange:urlA.ageRange||clean(storedA.ageRange||storedA.age),gender:urlA.gender||clean(storedA.gender),faith:urlA.faith||clean(storedA.faith),ethnicity:urlA.ethnicity||clean(storedA.ethnicity),language:urlA.language||clean(storedA.language),loves:urlA.loves.length?urlA.loves:list(storedA.loves),skills:urlA.skills.length?urlA.skills:list(storedA.skills),goal:urlA.goal||clean(storedA.goal)};
```

Nothing downstream changes: `answers` keeps the exact shape the reader
already builds `a` from (`{country, ageRange, gender, faith, ethnicity,
language, loves:[], skills:[], goal}`), so the existing seeding, About
(`uhWalkthroughAboutHTML`), Skills (`uhWalkthroughSkillsHTML`) and the
`naya.hub.demo.*` writes all run unchanged — they just finally receive
values on a real arrival.

## Param contract (what the walkthrough guarantees, harness-proved)

| URL param | Value | Reader mapping |
|---|---|---|
| `name` | first name (e.g. `Captain`) | `params.name` (existing) |
| `alias` | smart name (e.g. `eyewalk1129`) | `params.alias` (existing) |
| `cert` | cert number when supplied, else absent (never invented) | `params.cert` (existing) |
| `country` | country answer | `answers.country` |
| `age` | age-range answer (e.g. `25–34`) | `answers.ageRange` |
| `gender` | gender answer | `answers.gender` |
| `faith` | faith answer | `answers.faith` |
| `ethnicity` | ethnicity answer | `answers.ethnicity` |
| `language` | language answer | `answers.language` |
| `loves` | comma-joined list (brands, music, artists, hobby, love-else) | `answers.loves[]` via existing `list()` |
| `skills` | comma-joined list (industry, skills, skills-else) | `answers.skills[]` via existing `list()` |
| `goal` | goal answer | `answers.goal` |

## What the patch unlocks (acceptance mapping)

- **Settings** — the reader seeds `naya.hub.demo.age-words / age-range /
  gender / where / ethnicity / language / faith / loves / skills / goal`
  (the keys the framed Settings enhancer already reads). With URL answers,
  those keys are written on first arrival: no empty rows.
- **About** — `uhWalkthroughAboutHTML()` renders Name, Smart name,
  Certificate, From, Age, Gender, Faith, Background, Language, Loves,
  Skills, Goal from the same `answers` object.
- **Skills** — `uhWalkthroughSkillsHTML()` renders the `answers.skills`
  board (spectrum order) plus the goal line.
- **Smart Vault** — the reader re-saves the merged identity to
  `naya_walkthrough_identity` on the Hub origin, so a reload without
  params keeps everything; the Vault (the citizen's locked store, SN-4907)
  is seeded from these same Hub-origin stores on the Hub side. The
  walkthrough cannot write into the Hub-origin Vault directly
  (cross-origin); the URL is the only channel, and this patch is what
  lets the Hub side receive it.

## Limits, stated plainly

- Comma is the list separator: a single love/skill value containing a
  literal comma would split into two. The walkthrough's loves/skills come
  from dropdowns + type-ins; none of the standard values contains a comma.
  (Same behaviour as the reader's existing `list()` for stored values.)
- The patch does not change `?name=&alias=&cert=` handling, the install
  suppression, or anything else in `uh-r23-fix1`.
- The walkthrough side writes `localStorage naya_walkthrough_identity` in
  the exact contract shape BEFORE navigating (harness-proved). That key
  only helps same-origin reloads; it cannot carry answers across origins.
  Do not treat it as the cross-origin channel — the URL is.
