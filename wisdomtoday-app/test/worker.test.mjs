// Wisdom Today worker — feed fallback behavior.
// Run: node --test wisdomtoday-app/test/worker.test.mjs
import { test } from "node:test";
import assert from "node:assert/strict";
import worker from "../src/worker.js";

const FEED = {
  generated_from: "registry@test",
  count: 2,
  notes: [
    { id: "a", title: "Today Note", subtitle: "the nutshell", created: "2026-12-29T16:53:00Z", created_at: "2026-12-29T16:53:00Z" },
    { id: "b", title: "Old Note", subtitle: "old", created: "2026-12-01T00:00:00Z" },
  ],
};
const req = (date) => new Request("https://wisdomtoday.nayanet.app/api/today?date=" + date);
const jsonRes = (body, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });

test("feed fallback maps subtitle/created and filters to the day", async () => {
  const env = { HUB: { fetch: async () => jsonRes(FEED) }, ASSETS: { fetch: async () => new Response("x") } };
  const d = await (await worker.fetch(req("2026-12-29"), env)).json();
  assert.equal(d.source, "served-feed");
  assert.equal(d.notes.length, 1);
  assert.equal(d.notes[0].title, "Today Note");
  assert.equal(d.notes[0].nutshell, "the nutshell");
  assert.equal(d.notes[0].body, "the nutshell");
});

test("empty Supabase result falls through to the feed", async () => {
  const orig = globalThis.fetch;
  globalThis.fetch = async () => jsonRes([]); // wisdom_today_items: empty shelf
  try {
    const env = {
      SUPABASE_URL: "https://example.supabase.co", SUPABASE_ANON_KEY: "anon",
      HUB: { fetch: async () => jsonRes(FEED) }, ASSETS: { fetch: async () => new Response("x") },
    };
    const d = await (await worker.fetch(req("2026-12-29"), env)).json();
    assert.equal(d.notes.length, 1);
    assert.equal(d.source, "served-feed");
  } finally { globalThis.fetch = orig; }
});

test("both feed failures are surfaced, not just the last", async () => {
  const env = { HUB: { fetch: async () => new Response("no", { status: 522 }) }, ASSETS: { fetch: async () => new Response("x") } };
  const d = await (await worker.fetch(req("2026-12-29"), env)).json();
  assert.deepEqual(d.notes, []);
  assert.match(d.error, /feed-live\.json 522/);
  assert.match(d.error, /notes-feed\.json 522/);
});

test("service binding is preferred over public fetch", async () => {
  const orig = globalThis.fetch;
  let publicCalls = 0;
  globalThis.fetch = async () => { publicCalls++; return jsonRes(FEED); };
  try {
    const env = { HUB: { fetch: async () => jsonRes(FEED) }, ASSETS: { fetch: async () => new Response("x") } };
    const d = await (await worker.fetch(req("2026-12-29"), env)).json();
    assert.equal(d.notes.length, 1);
    assert.equal(publicCalls, 0);
  } finally { globalThis.fetch = orig; }
});
