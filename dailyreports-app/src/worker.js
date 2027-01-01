// Daily Reports — thin worker: static assets + /api/reports.
// Data: public.hub_daily_intelligence_reports via PostgREST when the
// SUPABASE_URL / SUPABASE_ANON_KEY vars are set; otherwise the reports'
// canonical mirror in the public repo, which carries TWO layouts:
// DAILY/<yyyy>-<mm>-<dd>-*.md (flat, where reports have landed since
// 2026-10-03) and DAILY/<yyyy>/<mm>/<dd>/IB-DIR-*.md (nested, the older
// rows whose source_path points back at them). Reading only the nested
// layout hid every flat report: live /api/reports served 10 reports with
// newest 2026-10-06 while 84 flat reports through 2026-12-02 sat unread
// (measured 2026-12-30). No invented data, ever: when neither source
// answers, the API says so and the page shows an honest empty state.
//
// GitHub API budget (measured 2026-12-31): the mirror read is
// unauthenticated, so it shares the 60-requests/hour/IP limit with
// every other tenant of Cloudflare's egress IPs. Walking the nested
// layout directory-by-directory cost ~15 list calls per request and
// the door intermittently served {"reports":[],"error":"github list
// 403"} — empty even though the reports exist. So the whole mirror
// read is two API calls (top listing + one recursive tree per year
// dir) with an hour of edge cache: reports land daily, an hour of
// listing lag is honest, an empty door is not.

const REPO = "SoulSchoolAcademy/NayaPOWER";
const DAILY_DIR = "BRAIN/05-MEMORY/INTELLIGENCE-REPORTS/DAILY";

async function fromSupabase(env) {
  const url = env.SUPABASE_URL.replace(/\/$/, "") +
    "/rest/v1/hub_daily_intelligence_reports" +
    "?select=report_date,report_id,headline,lessons_summary,body_md" +
    "&order=report_date.desc&limit=90";
  const res = await fetch(url, {
    headers: {
      apikey: env.SUPABASE_ANON_KEY,
      Authorization: "Bearer " + env.SUPABASE_ANON_KEY,
      Accept: "application/json",
    },
    cf: { cacheTtl: 120, cacheEverything: true },
  });
  if (!res.ok) throw new Error("supabase " + res.status);
  const rows = await res.json();
  return rows.map((r) => ({
    report_date: r.report_date,
    report_id: r.report_id,
    headline: r.headline || "",
    lessons_summary: r.lessons_summary || "",
    body_md: r.body_md || "",
  }));
}

async function ghList(path) {
  const res = await fetch(
    "https://api.github.com/repos/" + REPO + "/contents/" + path + "?ref=main",
    { headers: { "User-Agent": "naya-dailyreports", Accept: "application/vnd.github+json" },
      cf: { cacheTtl: 3600, cacheEverything: true } });
  if (!res.ok) throw new Error("github list " + res.status);
  return res.json();
}

// One recursive tree call replaces the month/day directory walk.
async function ghTree(sha) {
  const res = await fetch(
    "https://api.github.com/repos/" + REPO + "/git/trees/" + sha + "?recursive=1",
    { headers: { "User-Agent": "naya-dailyreports", Accept: "application/vnd.github+json" },
      cf: { cacheTtl: 3600, cacheEverything: true } });
  if (!res.ok) throw new Error("github tree " + res.status);
  return res.json();
}

async function ghRaw(path) {
  const res = await fetch(
    "https://raw.githubusercontent.com/" + REPO + "/main/" + path,
    { cf: { cacheTtl: 1800, cacheEverything: true } });
  if (!res.ok) throw new Error("github raw " + res.status);
  return res.text();
}

function headlineOf(md) {
  const big = md.match(/\*\*The big shift:\*\*\s*(.+)/);
  if (big) return big[1].trim();
  const lines = md.split("\n").map((s) => s.trim())
    .filter((s) => s && !s.startsWith("#") && !s.startsWith("---"));
  return lines.length ? lines[0].replace(/\*\*/g, "") : "";
}

async function fromRepoMirror() {
  const top = await ghList(DAILY_DIR);
  const candidates = [];
  // Flat layout: DAILY/<yyyy>-<mm>-<dd>-*.md — date is the filename prefix.
  for (const e of top) {
    if (e.type !== "file" || !e.name.endsWith(".md")) continue;
    const m = e.name.match(/^(\d{4}-\d{2}-\d{2})-/);
    if (!m) continue;
    candidates.push({ report_date: m[1], report_id: e.name.replace(/\.md$/, ""), path: e.path });
  }
  // Nested layout: DAILY/<yyyy>/<mm>/<dd>/*.md — date is the directory
  // path. One recursive tree call per year dir (the top listing carries
  // each dir's tree sha); paths come back relative to the year dir.
  // A truncated tree still yields its returned entries — the nested
  // reports are the oldest, so truncation can only thin the tail,
  // never hide a newest report behind an error.
  for (const dir of top.filter((e) => e.type === "dir" && /^\d{4}$/.test(e.name))) {
    const tree = await ghTree(dir.sha);
    for (const e of tree.tree || []) {
      if (e.type !== "blob") continue;
      const m = e.path.match(/^(\d{2})\/(\d{2})\/([^/]+)\.md$/);
      if (!m) continue;
      candidates.push({
        report_date: dir.name + "-" + m[1] + "-" + m[2],
        report_id: m[3],
        path: DAILY_DIR + "/" + dir.name + "/" + e.path,
      });
    }
  }
  // Newest first; same day, the intelligence report before its companions.
  const rank = (id) => (id.includes("DAILY-INTELLIGENCE") ? 0 : 1);
  candidates.sort((a, b) =>
    a.report_date !== b.report_date
      ? (a.report_date < b.report_date ? 1 : -1)
      : rank(a.report_id) - rank(b.report_id) || a.report_id.localeCompare(b.report_id));
  // Bodies only for the newest 31 — listing is cheap, bodies are not.
  return Promise.all(candidates.slice(0, 31).map(async (c) => {
    const md = await ghRaw(c.path);
    return {
      report_date: c.report_date,
      report_id: c.report_id,
      headline: headlineOf(md),
      lessons_summary: "",
      body_md: md,
    };
  }));
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/api/reports") {
      let reports = null, source = null, error = null;
      if (env.SUPABASE_URL && env.SUPABASE_ANON_KEY) {
        try {
          const rows = await fromSupabase(env);
          // An empty table is not an answer: [] is truthy, so it used to
          // suppress the mirror fallback and serve an empty door.
          if (rows.length) { reports = rows; source = "supabase"; }
        } catch (e) { error = String(e); }
      }
      if (!reports) {
        try {
          const rows = await fromRepoMirror();
          if (rows.length) { reports = rows; source = "repo-mirror"; }
          else error = (error ? error + "; " : "") + "repo mirror has no reports";
        } catch (e) { error = (error ? error + "; " : "") + String(e); }
      }
      return new Response(JSON.stringify({ reports: reports || [], source, error }),
        { headers: { "Content-Type": "application/json", "Cache-Control": "public, max-age=120" } });
    }
    return env.ASSETS.fetch(request);
  },
};
