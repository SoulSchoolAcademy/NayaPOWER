// Daily Reports — thin worker: static assets + /api/reports.
// Data: public.hub_daily_intelligence_reports via PostgREST when the
// SUPABASE_URL / SUPABASE_ANON_KEY vars are set; otherwise the reports'
// canonical mirror in the public repo (BRAIN/05-MEMORY/INTELLIGENCE-REPORTS/
// DAILY/<yyyy>/<mm>/<dd>/IB-DIR-*.md — the very files whose rows carry
// source_path pointing back at them). No invented data, ever: when neither
// source answers, the API says so and the page shows an honest empty state.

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
      cf: { cacheTtl: 300, cacheEverything: true } });
  if (!res.ok) throw new Error("github list " + res.status);
  return res.json();
}

async function ghRaw(path) {
  const res = await fetch(
    "https://raw.githubusercontent.com/" + REPO + "/main/" + path,
    { cf: { cacheTtl: 300, cacheEverything: true } });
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
  const years = (await ghList(DAILY_DIR)).filter((e) => e.type === "dir")
    .map((e) => e.name).sort().reverse();
  const reports = [];
  for (const y of years.slice(0, 1)) {
    const months = (await ghList(DAILY_DIR + "/" + y)).filter((e) => e.type === "dir")
      .map((e) => e.name).sort().reverse();
    for (const m of months.slice(0, 3)) {
      const days = (await ghList(DAILY_DIR + "/" + y + "/" + m)).filter((e) => e.type === "dir")
        .map((e) => e.name).sort().reverse();
      for (const d of days) {
        if (reports.length >= 31) break;
        const files = (await ghList(DAILY_DIR + "/" + y + "/" + m + "/" + d))
          .filter((e) => e.type === "file" && e.name.endsWith(".md"));
        for (const f of files) {
          const md = await ghRaw(f.path);
          reports.push({
            report_date: y + "-" + m + "-" + d,
            report_id: f.name.replace(/\.md$/, ""),
            headline: headlineOf(md),
            lessons_summary: "",
            body_md: md,
          });
        }
      }
    }
  }
  reports.sort((a, b) => (a.report_date < b.report_date ? 1 : -1));
  return reports;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/api/reports") {
      let reports = null, source = null, error = null;
      if (env.SUPABASE_URL && env.SUPABASE_ANON_KEY) {
        try { reports = await fromSupabase(env); source = "supabase"; }
        catch (e) { error = String(e); }
      }
      if (!reports) {
        try { reports = await fromRepoMirror(); source = "repo-mirror"; }
        catch (e) { error = (error ? error + "; " : "") + String(e); }
      }
      return new Response(JSON.stringify({ reports: reports || [], source, error }),
        { headers: { "Content-Type": "application/json", "Cache-Control": "public, max-age=120" } });
    }
    return env.ASSETS.fetch(request);
  },
};
