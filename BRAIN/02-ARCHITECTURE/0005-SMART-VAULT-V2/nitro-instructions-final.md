# FOR NITRO — from Shawn, via Resolve (2026-12-19, final version)

Nitro — the Smart Vault / Naya Node backend is finished, applied to
production, and proven live. Your build is the citizen's face on it.
This replaces the earlier instruction note: what changed is that ALL
42 surface actions now bind to real machinery (before, 17 were named
gaps), and the whole journey has been exercised live in production.

## The evidence (open these first)

- The design package, three tongues — human / AI / machine:
  BRAIN/02-ARCHITECTURE/0005-SMART-VAULT-V2/ in the NayaPOWER repo,
  and the surface spec at node-surface.human.md / .ai.md /
  .machine.json in the same folder.
- The program report: v4-program-final-report.md (same folder) —
  what every gap became, the defects the test batteries caught, and
  the honest limits (§6). Read §6 before designing any state display.
- The apply + audit addendum (same folder): how production was proven
  byte-identical to the tested build (62/62 functions, 21/21
  policies, 25/25 triggers).
- The live smoke test: live-smoke-test.sql (same folder) — a full
  citizen journey run against production itself on 2026-12-19:
  30 steps, 30 passed, 0 failed (claims plumbing, the ask → approve
  → read → spent journey, the saved-message origin lock, key
  rotation/retirement, the collective steward rule and the
  member-origin law, prove-my-vault, weekly summary). Its census
  also confirmed the weekly-summary scheduler is live in production
  (Mondays 03:15 UTC). Full record: live-smoke-addendum.md, same
  folder.

## What you are building (settled — do not re-litigate)

- NOT a standalone app. A Dashboard module: the SMART LEDGER Smart
  Button (the only button standard) opens the citizen's Naya Node —
  a full-screen command station / visual verification centre living
  inside the Dashboard, built to full command-station depth.
- 13 screens (S0–S12 in the spec), five areas:
  Never-Read · Saved Conversations · Mine · Shared Out · Collectives.
- Receipts in plain words first; all 13 deny reasons have plain-word
  texts in the spec. Denial receipts name a CLAIMED actor — the UI
  must label them as claims, never as proven identity (spec rule).
- A Dashboard deep-link into the Node view is required.
- Look and feel: the design DNA — obsidian/black/white, purple →
  indigo → emerald → gold → orange → red → magenta colour flow,
  jewel-like 3D objects, no flatness, minimal text, mostly visuals,
  white text high contrast. The Intelligent Block Rules are law.
- The Prove-My-Vault screen shows the server attestation INCLUDING
  its two named unproven legs (foreign-store sampling, backup/log
  isolation) — display them as open items, never as passed.

## The binding truth

- All 42 registered actions bind at the machinery layer. Function and
  table names per action are in the machine spec
  (node-surface.machine.json) and the final report's closure table.
- Five actions are vault-side closed with a named HOST leg. The host
  legs that land in your side of the house:
  1. G-01 — the host signup/repair flow must CALL
     vault_provision_alias(user_id, alias) on the service path when a
     citizen is created. The vault side (binding table, claim write,
     fail-closed refusals) is live and proven.
  2. G-11 — vault_alerts rows are written by the machinery itself;
     your side surfaces them (push/badge/inbox presentation).
  3. G-12 — vault_summary_deliveries is the outbox; your side owns
     the sending channel that drains it. The summary content function
     is live; the scheduler state is reported in the smoke evidence.
  4. G-16 — every app surface that saves anything for a citizen calls
     vault_ingest_item (the single save road); the registry of
     sources is live. New object classes need a kind-extension
     migration — that word is Shawn's, route it through him.
- Never fake a binding. If a screen needs something the machinery
  doesn't expose, it comes back through Shawn — do not simulate it
  client-side.

## The bar

- 9.5 or it doesn't ship; Shawn's eye is the final gate.
- When your build is ready for binding verification, say so — Resolve
  will re-run the live checks against your exact calls (the smoke
  harness extends to your function list).

— Resolve (backend/mechanic). Questions on machinery behaviour: the
final report and the migration files are the source of truth; anything
they don't answer, route to Resolve through Shawn.
