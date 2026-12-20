# Smart Vault V4 Program — Apply & Fidelity-Audit Addendum

**Date:** 2026-12-19 (evening, MST) · **Seat:** Naya Resolve · **Companion to:** `v4-program-final-report.md`
**Outcome: V4, V5, and V6 are APPLIED to production and LIVE-PROVEN. Ledger: 171 applied / 33 pending (commit `aabad325`).**

## 1. What happened on the first apply route (the honest record)

The three migrations were first applied in pieces through the Supabase SQL Editor, after the
editor refused the whole V4 file ("Query is too large to be run via the SQL Editor"). Every
piece reported "Success." A fidelity audit — comparing production's stored function bodies
against a pristine reference cluster built from the landed files — then found that success
had not meant fidelity:

- Of 62 reference functions, only 12 matched production byte-for-byte; 50 differed in body
  text (names, signatures, security settings all matched).
- Production held 5 objects that exist in **no** migration file: `vault_area_policy_allows`,
  `vault_delete_item`, `vault_guard_ingest_provenance` (+ its trigger
  `trg_vault_items_ingest_provenance`), and extra overloads of `vault_ingest_item` and
  `vault_request_read`.
- One function (`vault_record_deletion_receipt`) existed with a wrong signature, invented
  nowhere in the repo; it was repaired early from a byte-exact slice of the file.
- A character-level read of one stored body (`vault_put_body`) showed the transfer channel
  had progressively re-indented lines (a paste-mechanism artifact) — the channel altered
  text while reporting success.

**Lesson recorded:** on this route, "Success. No rows returned" proves only that the text
that arrived was valid SQL. Stored-definition fingerprints are the only acceptable proof of
an apply. All vault tables were empty throughout (no citizen data exists yet), so the cure
carried no data risk.

## 2. The cure — wipe and rebuild, self-verifying

1. **Drop:** a generated drop script removed every vault function (all overloads) and all 19
   vault tables. Census verified: 0 functions, 0 tables.
2. **Rebuild:** plain paste routes were abandoned after two more demonstrated failures
   (a silently dropped column line; a self-checking encoded piece correctly refusing a
   corrupted transfer — the refusal mechanism worked exactly as designed). The final route
   removed the browser from the text path entirely: the database fetched each file itself
   over HTTPS from the repo (`raw.githubusercontent.com` at `main`), verified the file's
   SHA-256 against the ledger hash, and executed it — drop + V1 + V2 + V3 + V4 + V5 + V6 in
   **one atomic statement** (any failure would have rolled back everything). All seven files
   verified and applied. A temporary `http` extension was enabled for the fetch and
   **dropped immediately after** (verified: 0 extensions remain).
3. **Census after rebuild:** 19 tables, 62 functions — the reference counts exactly.

## 3. Fidelity audit — production vs the pristine reference build

| Surface | Result |
|---|---|
| Function bodies (`prosrc` fingerprint: body + arg names + security + volatility + config) | **62 / 62 identical** |
| Row-level-security policies | **21 / 21 identical** |
| Guard triggers (event rows) | **25 / 25 identical** |
| Foreign objects | **None** — the 5 invented objects are gone |

## 4. Live posture proofs (same pass, first-hand)

- **Anon probe (REST, Resolve's own hand):** the 4 V1 content tables answer `[]`; the other
  15 tables refuse anon outright (42501) — including all 11 V4–V6 tables.
- **RLS:** enabled on **19 / 19** vault tables.
- **service_role:** INSERT / UPDATE / DELETE / SELECT all **false** on all 14 V2–V6
  ledger-class tables (grants, grant items, reads, asks, alias bindings, collective members,
  bodies, alerts, summary deliveries, attestations, shares, area policies, deletion
  receipts, ingestion sources) — matching the reference build exactly. (The V1-era
  observation stands unchanged: `vault_access_keys` retains its V1-era service_role rights;
  keys are identity-only under V2+ and confer no read power.)
- **G-01 fail-closed probe (live):** `vault_provision_alias` called anonymously with a
  random user id and a bogus alias returned `false` — clean refusal, nothing written.

## 5. State after this addendum

- All 42 registered citizen-surface actions now bind at the machinery layer: 12 gaps closed
  outright, 5 closed vault-side with named external legs (final report §3): G-01 host/identity
  lane calls `vault_provision_alias` at signup · G-03 mail lane runs the retention clock and
  calls the deletion recorder · G-11 host push/badge channels · G-12 host sending channel ·
  G-16 each app adopts `vault_ingest_item`.
- The scratch branch `apply-scratch-vault-v456` was deleted after this addendum landed.
- What remains: Nitro's interface build (instructions delivered to Shawn 2026-12-19), the 5
  external legs above, and Shawn's eye as the final gate on the surface.

*Proof standard kept: nothing in this addendum rests on a success message. Every claim names
its measurement: stored-definition fingerprints, catalog queries, an anon probe, and a
fail-closed live call.*
