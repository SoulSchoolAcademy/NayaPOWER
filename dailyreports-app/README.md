# Daily Reports — dailyreports.nayanet.app

The universal template cloned for the **Daily Intelligence Reports**
(Shawn's build order, 2026-12-16). Worker `naya-dailyreports` — the name
already bound to this hostname in Cloudflare; this package replaces its
Dec-4 presentation build with the template reader.

**The reading law:** the newest report sits right there; clicking it opens
at the beginning (the in-a-nutshell); each click-in advances to the next
part; clicking over/back moves between **days**; the calendar strip is the
same navigation, by calendar day.

**Data:** `/api/reports` in `src/worker.js`. With `SUPABASE_URL` +
`SUPABASE_ANON_KEY` set on the worker it reads the living table
`public.hub_daily_intelligence_reports`; without them it reads the same
reports from their canonical mirror in this repo
(`BRAIN/05-MEMORY/INTELLIGENCE-REPORTS/DAILY/…`). The midnight composition
that keeps the table current is
`supabase/migrations/20261216130000_wisdom_today_sync_v1.sql`.

**Deploy:** `.github/workflows/deploy-reports-apps.yml` only. Never deploy
from a local/off-repo config (2026-11-08 law).
