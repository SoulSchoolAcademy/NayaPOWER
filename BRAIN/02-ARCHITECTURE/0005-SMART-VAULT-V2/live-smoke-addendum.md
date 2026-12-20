# Smart Vault — live production smoke test (addendum, 2026-12-19)

The last unproven layer after the V4–V6 program was BEHAVIOUR: the
machinery's stored text was proven byte-identical to the battery-proven
build, and its locks were proven shut, but no citizen journey had ever
run in production. This addendum records that journey.

## The instrument

`live-smoke-test.sql` (this folder, commit `dc166bec`, sha256
`7fc74644cd16843fb4e457d98b73c99f47736e359a9bbb4e117ac87d13180c6c`):
30 asserted steps, one script, run against production through the
database self-fetch route (the database fetched the file from the repo,
verified its SHA-256, executed it atomically — the route proven in the
apply audit). Rehearsed first against the pristine reference build,
where it reached 30/30 after three rehearsal rounds fixed faults in
the SCRIPT (scratch-table grants under SET ROLE; fixtures missing the
birth fingerprint the ingest law requires; registration attempted on
the citizen path instead of the service path; receipts read by
timestamp instead of by set-difference). Every rehearsal fault was in
the test, none in the machinery — and each is the kind of fault that
would have been falsely reported as a machinery failure without the
rehearsal.

## The result — production, 2026-12-19 ~21:10 MST

**30 steps, 30 passed, 0 failed.** In brief:

- The sign-in claim resolves to the citizen; no claim, no session.
- Provisioning a nonexistent user refuses on the service path.
- Citizens create their vaults under their own claims (real RLS).
- Ingest seats items; the body store round-trips with its fingerprint.
- A key is issued (raw shown once), lists as metadata, rotates,
  retires; wrong and retired keys refuse as BAD_KEY.
- The ask seats a PENDING grant; the gate refuses NO_LIVE_GRANT until
  the owner approves; the approved read opens (ALLOWED); a ONCE grant
  is spent after one read (READ_LIMIT). Note 1's ledger: exactly one
  ALLOWED among five receipts — the ledger tells the truth.
- A saved message refuses without the citizen's own recorded ask;
  with the ask + approval it opens (the V3 ruling + V4 origin lock,
  live).
- The collective: registered on the service path with its steward;
  the steward seats an admin; group content opens on the steward's
  approval. Member-origin content: the collective road cannot open it
  (ask refused, gate DENIED); the contributor's own yes over the
  original, on the personal road, opens it — Shawn's rule, live.
- Prove-my-vault writes a server attestation; the weekly summary
  computes and the enqueue runs.
- Scheduling census: pg_cron is installed and the job
  `vault-weekly-summary` runs Mondays 03:15 UTC, active — the G-12
  scheduling leg exists in production (the host sending channel that
  drains the outbox remains the named external leg).

## What the journey left behind — by design

The smoke citizens (smoke-alice, smoke-bob, smoke-team, grantee
smoke-naya) and their vaults, items, grants, and receipts remain in
the production tables, clearly named. The receipts are append-only
TRUE records of reads that really happened; deleting the fixtures
would falsify the ledger the system exists to keep. The scratch
results table and the temporary http extension were dropped after
read-out (verified: extension count 0).

## The one named residual

`vault_provision_alias` was proven live on its refusal paths (anon
REST probe + this run's service-path refusal). Its success path
writes the alias into a real auth.users row's app_metadata, which no
test citizen can exercise — the first real signup through the host
flow (G-01's external leg) is its first live success-path run. The
function is byte-identical to the battery build, where the success
path passed (V4 battery, incl. the claim-source fix its first run
caught).

## Verdict

The vault machinery is now PROVEN at every layer the evidence law
distinguishes: designed (923 isolated assertions across V2–V6 +
cold verifications), byte-identical in production (62/62 functions,
21/21 policies, 25/25 triggers), locked (RLS, privileges, anon
probes), and BEHAVING — a full citizen journey, live, 30/30. What
remains is not machinery: Nitro's citizen surface, and the five
named host legs (final report §3), each with its owner.
