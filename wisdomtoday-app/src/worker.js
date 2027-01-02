// Wisdom Today — thin worker: static assets + /api/today?date=YYYY-MM-DD.
// Data: the day's Smart Notes. Preferred source (when SUPABASE_URL /
// SUPABASE_ANON_KEY vars are set): public.wisdom_today_items — the staging
// shelf the wisdom-today-sync triggers fill from smart_note_events and
// naya_notes. Fallback: the Hub's baked feed (feed-live.json, then
// notes-feed.json) filtered to the requested day, read through the HUB
// service binding when present. A plain fetch() to nayanet.app from
// this worker is a same-zone subrequest: it bypasses the Hub worker
// and goes to the origin, which answers 522 (measured live
// 2026-12-29/30: /api/today notes:[] error "feed-live.json 522" while
// a direct fetch of the same URL is 200). The service binding invokes
// the Hub worker directly.
// No invented data: when nothing answers, the API says so and the page
// shows an honest empty state.

function dayRange(dateStr) {
  const start = dateStr + "T00:00:00.000Z";
  const d = new Date(start);
  d.setUTCDate(d.getUTCDate() + 1);
  return { start, end: d.toISOString() };
}

async function fromSupabase(env, dateStr) {
  const base = env.SUPABASE_URL.replace(/\/$/, "");
  const headers = {
    apikey: env.SUPABASE_ANON_KEY,
    Authorization: "Bearer " + env.SUPABASE_ANON_KEY,
    Accept: "application/json",
  };
  // Preferred: the wisdom staging shelf for that calendar day.
  let res = await fetch(base + "/rest/v1/wisdom_today_items" +
    "?select=subject,nutshell,body,source_created_at" +
    "&privacy_state=neq.PRIVATE&note_date=eq." + dateStr + "&order=source_created_at.asc&limit=200",
    { headers, cf: { cacheTtl: 60, cacheEverything: true } });
  if (res.ok) {
    const rows = await res.json();
    return rows.map((r) => ({
      title: r.subject || "Note",
      nutshell: r.nutshell || r.subject || "",
      body: r.body || r.nutshell || "",
      at: r.source_created_at,
    }));
  }
  // Shelf not there yet (migration not applied): read the capture door.
  const { start, end } = dayRange(dateStr);
  res = await fetch(base + "/rest/v1/smart_note_events" +
    "?select=subject,source_context,created_at" +
    "&privacy_state=neq.PRIVATE&event_type=eq.SMART_NOTE&created_at=gte." + encodeURIComponent(start) +
    "&created_at=lt." + encodeURIComponent(end) +
    "&order=created_at.asc&limit=200",
    { headers, cf: { cacheTtl: 60, cacheEverything: true } });
  if (!res.ok) throw new Error("supabase " + res.status);
  const rows = await res.json();
  return rows.map((r) => {
    const ctx = r.source_context || {};
    return {
      title: ctx.nutshell || r.subject || "Note",
      nutshell: ctx.nutshell || r.subject || "",
      body: ctx.human_note || ctx.naya_note || r.subject || "",
      at: r.created_at,
    };
  });
}

function pickArray(json) {
  if (Array.isArray(json)) return json;
  for (const k of ["cards", "items", "notes", "feed", "results", "data"]) {
    if (Array.isArray(json[k])) return json[k];
  }
  return [];
}
function field(obj, names) {
  for (const n of names) {
    if (obj && typeof obj[n] === "string" && obj[n]) return obj[n];
  }
  return "";
}
async function fromServedFeed(env, dateStr) {
  const urls = [
    "https://nayanet.app/feed-live.json",
    "https://nayanet.app/notes-feed.json",
  ];
  // Surface every source's failure, not just the last one tried: the
  // masked first error is what made the live 522 undiagnosable from
  // the API response alone.
  const errors = [];
  for (const u of urls) {
    try {
      const res = env && env.HUB && typeof env.HUB.fetch === "function"
        ? await env.HUB.fetch(u)
        : await fetch(u, { cf: { cacheTtl: 120, cacheEverything: true } });
      if (!res.ok) { errors.push(u + " " + res.status); continue; }
      const arr = pickArray(await res.json());
      const mapped = arr.map((c) => ({
        title: field(c, ["title", "name", "subject", "nutshell"]) || "Note",
        // Feed cards carry subtitle (the nutshell) and created, not
        // nutshell/body: map them or every card renders empty.
        nutshell: field(c, ["nutshell", "subtitle", "summary", "excerpt", "subject"]),
        body: field(c, ["body", "content", "human_note", "text", "subtitle", "nutshell"]),
        at: field(c, ["created_at", "created", "captured_utc", "date", "day", "published_at"]),
      }));
      const dated = mapped.filter((n) => n.at && n.at.slice(0, 10) === dateStr);
      if (dated.length) return dated.slice(0, 100);
      // No timestamps matched: if the feed carries no dates at all, do not
      // fake a day — report empty so the page is honest.
      if (mapped.length && mapped.every((n) => !n.at)) return [];
      if (dated.length === 0 && mapped.length) continue;
      return dated;
    } catch (e) { errors.push(u + ": " + String(e)); }
  }
  if (errors.length) throw new Error(errors.join("; "));
  return [];
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/api/today") {
      const dateStr = url.searchParams.get("date") ||
        new Date().toISOString().slice(0, 10);
      let notes = null, source = null, error = null;
      if (env.SUPABASE_URL && env.SUPABASE_ANON_KEY) {
        try { notes = await fromSupabase(env, dateStr); source = "supabase"; }
        catch (e) { error = String(e); }
      }
      // An empty Supabase result must not suppress the feed fallback:
      // [] is truthy, so `if (!notes)` alone never fell through.
      if (!notes || notes.length === 0) {
        try {
          const feedNotes = await fromServedFeed(env, dateStr);
          if (feedNotes.length || !notes) { notes = feedNotes; source = "served-feed"; }
        } catch (e) { error = (error ? error + "; " : "") + String(e); }
      }
      return new Response(
        JSON.stringify({ date: dateStr, notes: notes || [], source, error }),
        { headers: { "Content-Type": "application/json", "Cache-Control": "public, max-age=60" } });
    }
    return env.ASSETS.fetch(request);
  },
};
