import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { join, dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { runInNewContext } from "node:vm";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const INDEX = readFileSync(join(ROOT, "HUB/app/index.html"), "utf8");
// Exercise the two inline blocks the browser runs, rather than demanding a
// particular script tag. The loader may complete after the bootstrap call.
const INLINE = [...INDEX.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
function uniqueBlock(pattern, label) {
  const matches = INLINE.filter(source => pattern.test(source));
  assert.equal(matches.length, 1, `expected one inline ${label}`);
  return matches[0];
}
const MODULE_LOADER = uniqueBlock(/fetch\(['"]\/js\/naya-search\.js['"]/, "search asset loader");
const APP_WIRING = uniqueBlock(/^\s*window\.__uhMountSearch\s*=/, "search bootstrap");

async function createHarness({
  assetText = "window.NayaSearch = window.__testSearch;",
  contentType = "application/javascript",
  expectMounted = true,
  requestFails = false,
} = {}) {
  const state = {
    openCount: 0, mounted: 0, store: null, created: [], button: null,
    network: 0, hotkey: null, assets: [], injected: 0,
  };
  const fakeDocument = {
    body: { appendChild(node) { if (node.tagName === "button") state.button = node; } },
    head: { appendChild(node) {
      assert.equal(node.tagName, "script");
      state.injected += 1;
      runInNewContext(node.textContent, context, { filename: "naya-search.js" });
    } },
    createElement(name) {
      return {
        tagName: name,
        className: "",
        textContent: "",
        setAttribute() {},
        addEventListener(event, fn) { if (event === "click") this.click = fn; },
      };
    },
  };
  const fakeSearch = {
    mountPalette(body, opts) {
      assert.equal(body, fakeDocument.body);
      state.mounted += 1;
      state.store = opts.store;
      return { open() { state.openCount += 1; } };
    },
    installHotkey(doc, open) {
      assert.equal(doc, fakeDocument);
      state.hotkey = open;
    },
    createStore(opts) {
      state.created.push(opts);
      return {
        search(q) {
          state.network += 1;
          return Promise.resolve({ results: [{ title: q }] });
        },
      };
    },
  };
  let finishFetch;
  const response = new Promise((resolve, reject) => {
    finishFetch = () => requestFails
      ? reject(Error("asset unavailable"))
      : resolve({ text: async () => assetText, headers: { get: () => contentType } });
  });
  const context = {
    window: { __testSearch: fakeSearch },
    document: fakeDocument,
    fetch(url, opts) {
      state.assets.push([url, opts.credentials]);
      return response;
    },
  };
  runInNewContext(MODULE_LOADER, context, { filename: "hub-search-loader.js" });
  runInNewContext(APP_WIRING, context, { filename: "hub-search-wiring.js" });
  assert.equal(state.mounted, 0, "boot must wait for the async asset");
  assert.deepEqual(state.assets, [["/js/naya-search.js", "same-origin"]]);
  finishFetch();
  // Let the real loader's promise chain settle before checking the UI state.
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(state.mounted, expectMounted ? 1 : 0, "only a valid asset mounts one palette");
  assert.equal(state.injected, expectMounted ? 1 : 0);
  if (expectMounted) {
    assert.ok(state.hotkey, "keyboard search must work");
    assert.ok(state.button, "mobile search needs a visible, operable entry");
  }
  return { state, context };
}

test("valid async asset mounts exactly once even if bootstrap is called again", async () => {
  const { state, context } = await createHarness();
  context.window.__uhMountSearch();
  assert.equal(state.mounted, 1);
  assert.equal(state.network, 0);
});

test("an HTML fallback, a non-JS message, or an unavailable asset does not mount", async () => {
  const scenarios = [
    { assetText: " <html>fallback</html>", contentType: "text/html" },
    { assetText: "window.NayaSearch = window.__testSearch;", contentType: "text/html" },
    { assetText: "Usage: ?file=...", contentType: "text/plain" },
    { requestFails: true },
  ];
  for (const scenario of scenarios) {
    const { state } = await createHarness({ ...scenario, expectMounted: false });
    assert.equal(state.button, null);
    assert.equal(state.network, 0);
  }
});

test("missing authentication never creates transport or performs private search", async () => {
  const { state } = await createHarness();
  const result = await state.store.search("Maria");
  assert.equal(result.not_verified, true);
  assert.equal(result.reason, "no_session");
  assert.equal(state.created.length, 0);
  assert.equal(state.network, 0);
});

test("opening the palette on phone/keyboard does not silently issue network calls", async () => {
  const { state } = await createHarness();
  state.hotkey();
  state.button.click();
  assert.equal(state.openCount, 2);
  assert.equal(state.network, 0);
});

test("login occurring AFTER page load is read at query time, never on initial mount", async () => {
  const { state, context } = await createHarness();
  assert.equal(state.created.length, 0);
  context.window.NayaSearchSession = {
    supabaseUrl: "https://example.supabase.co",
    anonKey: "public-anon-key",
    getAccessToken() { return "authenticated-session-token"; },
  };
  const result = await state.store.search("Maria");
  assert.equal(result.results[0].title, "Maria");
  assert.equal(state.created.length, 1);
  assert.equal(state.created[0].supabaseUrl, "https://example.supabase.co");
  assert.equal(state.created[0].getAccessToken(), "authenticated-session-token");
  assert.equal(state.network, 1);
});

test("missing token, invalid URL or throwing session getter fails closed", async () => {
  for (const session of [
    { supabaseUrl: "https://example.supabase.co", anonKey: "public", getAccessToken: () => "" },
    { supabaseUrl: "http://insecure.local", anonKey: "public", getAccessToken: () => "token" },
    { supabaseUrl: "https://example.supabase.co", anonKey: "", getAccessToken: () => "token" },
    { supabaseUrl: "https://example.supabase.co", anonKey: "public", getAccessToken() { throw Error("denied"); } },
  ]) {
    const { state, context } = await createHarness();
    context.window.NayaSearchSession = session;
    const result = await state.store.search("Maria");
    assert.equal(result.not_verified, true, "invalid auth must never search");
    assert.equal(state.network, 0);
    assert.equal(state.created.length, 0);
  }
});

test("Hub never embeds a JWT, service role or dev bypass into search bootstrap", () => {
  assert.doesNotMatch(APP_WIRING, /service_role|bearer\s+eyJ|localStorage\.getItem\(['"]access_token|\?dev=1/i);
  assert.match(APP_WIRING, /NayaSearchSession/);
  assert.match(APP_WIRING, /NayaSearch\.mountPalette/);
  assert.match(APP_WIRING, /NayaSearch\.installHotkey/);
});
