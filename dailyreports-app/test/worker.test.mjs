// Daily Reports worker — repo-mirror layouts + empty-source fall-through.
// Run: node --test dailyreports-app/test/worker.test.mjs
import { test } from "node:test";
import assert from "node:assert/strict";
import worker from "../src/worker.js";

const DAILY = "BRAIN/05-MEMORY/INTELLIGENCE-REPORTS/DAILY";
const jsonRes = (body, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });
const req = () => new Request("https://dailyreports.nayanet.app/api/reports");
const env = { ASSETS: { fetch: async () => new Response("x") } };

// Mirror with both layouts, shaped like the live repo on 2026-12-30:
// flat reports newer than every nested one.
function mockGithub() {
  const lists = {
    [DAILY]: [
      { type: "file", name: "2026-12-02-NAYAPOWER-DAILY-INTELLIGENCE-REPORT.md", path: DAILY + "/2026-12-02-NAYAPOWER-DAILY-INTELLIGENCE-REPORT.md" },
      { type: "file", name: "2026-11-22-LEARNING-EVENT.md", path: DAILY + "/2026-11-22-LEARNING-EVENT.md" },
      { type: "file", name: "2026-11-22-NAYAPOWER-DAILY-INTELLIGENCE-REPORT.md", path: DAILY + "/2026-11-22-NAYAPOWER-DAILY-INTELLIGENCE-REPORT.md" },
      { type: "file", name: "README.md", path: DAILY + "/README.md" },
      { type: "dir", name: "2026", path: DAILY + "/2026" },
    ],
    [DAILY + "/2026"]: [{ type: "dir", name: "10", path: DAILY + "/2026/10" }],
    [DAILY + "/2026/10"]: [{ type: "dir", name: "06", path: DAILY + "/2026/10/06" }],
    [DAILY + "/2026/10/06"]: [
      { type: "file", name: "IB-DIR-NAYAPOWER-20261006-001.md", path: DAILY + "/2026/10/06/IB-DIR-NAYAPOWER-20261006-001.md" },
    ],
  };
  return async (url) => {
    const u = String(url);
    if (u.includes("api.github.com")) {
      const path = decodeURIComponent(u.split("/contents/")[1].split("?")[0]);
      return lists[path] ? jsonRes(lists[path]) : jsonRes({ message: "not found" }, 404);
    }
    if (u.includes("raw.githubusercontent.com")) {
      return new Response("# Report\n\n**The big shift:** " + u.split("/").pop() + "\n");
    }
    throw new Error("unexpected fetch " + u);
  };
}

async function withFetch(fn, run) {
  const orig = globalThis.fetch;
  globalThis.fetch = fn;
  try { return await run(); } finally { globalThis.fetch = orig; }
}

test("flat-layout reports are read, newest first, intelligence report leads its day", async () => {
  const d = await withFetch(mockGithub(), async () => (await worker.fetch(req(), env)).json());
  assert.equal(d.source, "repo-mirror");
  assert.deepEqual(d.reports.map((r) => r.report_date),
    ["2026-12-02", "2026-11-22", "2026-11-22", "2026-10-06"]);
  assert.match(d.reports[1].report_id, /DAILY-INTELLIGENCE-REPORT$/);
  assert.match(d.reports[0].headline, /2026-12-02/);
});

test("empty Supabase result falls through to the repo mirror", async () => {
  const gh = mockGithub();
  const fetchMock = async (url, opts) =>
    String(url).includes("supabase") ? jsonRes([]) : gh(url, opts);
  const e = { ...env, SUPABASE_URL: "https://example.supabase.co", SUPABASE_ANON_KEY: "anon" };
  const d = await withFetch(fetchMock, async () => (await worker.fetch(req(), e)).json());
  assert.equal(d.source, "repo-mirror");
  assert.equal(d.reports[0].report_date, "2026-12-02");
});

test("empty mirror is an honest empty state, not a fake source", async () => {
  const fetchMock = async (url) => {
    const u = String(url);
    if (u.includes("api.github.com")) return jsonRes([]);
    throw new Error("unexpected fetch " + u);
  };
  const d = await withFetch(fetchMock, async () => (await worker.fetch(req(), env)).json());
  assert.deepEqual(d.reports, []);
  assert.equal(d.source, null);
  assert.match(d.error, /no reports/);
});
