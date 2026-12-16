# Wisdom Today — wisdomtoday.nayanet.app

The universal template cloned for **Wisdom Today** (formerly Intel Today)
(Shawn's build order, 2026-12-16). New worker `naya-wisdomtoday`, new
hostname — the first deploy asserts the custom domain from `wrangler.toml`.

**The reading law:** all of the day's Smart Notes, gathered as **blocks** —
never a scrolling feed. Click in to read the one note (nutshell first, then
the whole note); click over to the next note. The calendar strip moves by
day; every note shown belongs to the day selected.

**Data:** `/api/today?date=` in `src/worker.js`. With `SUPABASE_URL` +
`SUPABASE_ANON_KEY` set on the worker it reads `public.wisdom_today_items`
(the staging shelf filled by the triggers in
`supabase/migrations/20261216130000_wisdom_today_sync_v1.sql`), falling back
to the capture door `public.smart_note_events`; without the vars it reads
the Hub's publicly served baked feed for that day. No source, no notes —
the page shows an honest empty state rather than inventing content.

**Deploy:** `.github/workflows/deploy-reports-apps.yml` only. Never deploy
from a local/off-repo config (2026-11-08 law).
