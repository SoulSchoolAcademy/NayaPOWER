# Smart Vault V5 — Isolated Run Report

**Migration:** `vault-v5.migration.sql` — 59,768 bytes, sha256 `1544f49e16ca6346463181e0ef2c8514e5ca0bbedc04cdee50b9f8ac5630dd37` (pglast: 68 statements, parse clean)
**Design:** `v5-design-delta.md` · **Program:** `v4-program-design.md`
**Room:** disposable local PostgreSQL 16.16, `run-v5-scratch/`, socket-only, port 55445. Production never touched. Apply chain: shims → V1 → V2 → V3 → V4 → V5, stop at first error. Shims SHIM-1…5 as in the V4 run (no new shim).

## 1. Result

**303 assertions PASS, 0 FAIL, zero stops in the passing run.** All twelve phases completed, plus the final evidence dump.

| Phase | Content | PASS |
|---|---|---|
| 1–6b | V1/V2 regression (gates, ladder, races) | 113 |
| 7 | T-20…T-23 (data layer, service path) | 33 |
| 8 | V3 legs (saved-message ruling) | 36 |
| 9 | V4 legs (keys, G-01, G-04) | 66 |
| 10 | **V5 legs (collectives, G-14)** | **56** |
| | **Total** | **303** |

Regression (phases 1–9) = 247 against the V4 run's 248 — the one-line difference is T-19b race-1 landing on its other lawful history this run (the APPROVE racer won; the phase asserts the winner's branch — the same documented nondeterminism as the V3 erratum, not a behaviour change). Final state: 50 `vault_reads` rows, 71 `vault_events` rows, all 10 public triggers enabled.

## 2. What the new legs proved (phase 10, 56 assertions)

- **Registration (N1, 5).** An ask over the unregistered collective refuses *and the refusal is receipted* on the collective's own ledger (`COLLECTIVE_ASK_REFUSED` / UNREGISTERED — the regression's two T-12b asks are receipted too, a designed enrichment of V2's silent refusal). Citizen-claim registration refuses; the service path seats the steward; re-registration refuses.
- **Roster (N2, 11).** The steward seats an admin and a member; an admin cannot seat anyone; the vault's own alias can never be enrolled; an alias with no personal vault cannot be enrolled; stewardship transfers A→B→A, with authority following the role each time (the old steward steps down to MEMBER — re-seating as admin is a separate, asserted act).
- **Group grants end-to-end (N3, 16).** A member creates a GROUP item (stamped origin GROUP, contributor = creator). The grantee files with the steward's key; the steward approves; the approval receipt names the acting steward (never the team alias); the read is ALLOWED. An admin-issued key files and the admin approves a second grant. A plain member cannot approve. Removing the admin kills both their approval authority and their issued keys, live.
- **Member origin (N4, 10).** Contribution copies a personal note into the collective stamped MEMBER + contributor; the original stays home. A steward-authority ask over it refuses, receipted MEMBER_ORIGIN. A forged ACTIVE grant seated past the trigger (owner construction) denies at the gate: `DENIED/MEMBER_ORIGIN`. And the contributor's own yes over her original note — personal road, her own key, her own approval — reads exactly as before.
- **Unstamped (N5, 3).** The legacy item refuses at the ask (receipted UNSTAMPED_ORIGIN) and denies at the gate; no grant can exist over it.
- **One authority per ask (N6, 2).** Collective + personal in one ask refuses (one-vault rule); GROUP + MEMBER in one ask refuses whole.
- **Receipts + the closed seam (N7, 4).** A member sees the collective's grants, read ledger, and events. A removed member sees nothing. **The team-alias session sees zero collective items, reads, grants, and events** — the T-12b observation, recorded unscored in runs 1–4 at value 1, is 0 here and asserted as a scored leg.
- **Sharing (N8, 5).** Member session + PUBLIC group item → share true; removed member → false; team-alias claim → false; PRIVATE group item → false even for a member.

## 3. Stops on the way (three, all in V5's own new code or its oracles)

1. **T-22 fixture map** — the V5 seed's added item (…0401), same class as the V4 run's stop; map widened, labelled.
2. **V5-N1 refusal count** — the oracle expected one UNREGISTERED receipt; there were three, because phase 3's T-12b asks are receipted under V5 too (the design working). Oracle rebased to the regression baseline with the enrichment named in a note.
3. **V5-N7 — the real design defect the battery caught.** The first policy draft kept V1's personal branch (`alias = session`) unconditioned — and a collective item's alias *is* the team alias, so the team session saw 3 collective items: the shared-alias road walked back in through the row's own alias column. Every personal branch in S9 is now conditioned on the vault being PERSONAL, and collective visibility flows only through the roster. Delta §5 amended with the lesson; the corrected migration is the one that passed.

A fourth near-stop was an oracle error, fixed before the passing run: the transfer round-trip leaves the old steward a MEMBER by design, so the admin legs re-seat B as ADMIN explicitly (asserted) rather than assuming the role survived the transfer.

## 4. What a pass does NOT prove

- The roster's truth comes from the steward, and the first steward is seated by the service path at registration — the identity lane's act, same trust shape as G-01. The battery proves the machinery honours the roster; it cannot prove the roster names the right humans.
- Refusal events are written by the request function *before* key validation (the collective branch precedes the key check in the carried body), so a refused ask's receipt names a **claimed** grantee — the same claimed-actor honesty as `vault_reads`, stated here rather than discovered later. An unauthenticated caller can therefore leave refusal receipts on a collective's ledger; they cannot create grants, and every receipt is member-visible, so the noise is itself evidentiary.
- Removal is prospective (delta §6): the battery proves visibility and authority end at removal; nothing here — or anywhere — un-reads what a member already read.
- SHIM-1 stands for the service-path posture legs (registration's claim guard is proven against the harness's JWT shim, as in V4-N5; the roster table's `service_role` revokes are the S11 shape and get their live re-proof after apply, with the rest).
