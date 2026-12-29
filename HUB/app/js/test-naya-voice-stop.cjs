/*
 * Tests for the inline NayaVoice playback engine (HUB/app/index.html).
 * Run: node --test HUB/app/js/test-naya-voice-stop.cjs
 *
 * Extracts the real NayaVoice object literal from index.html and exercises
 * it in a sandbox with stubbed document / Audio / fetch / toast — no
 * synthetic copy of the logic (same pattern as test-notification-sound.cjs).
 *
 * Contract under test (Shawn 2026-10-20 playback contract + stop()):
 * stop() supersedes the live session — nothing from that session may
 * resurrect afterwards: no toast, no /synthesize request, no second onEnd.
 * Pressed-state: the voice button is a toggle — aria-pressed must track
 * playing on every path (play, stop, natural end, not-ready), for the
 * native NAYA VOICE action button and the injected play button alike,
 * and stop() must reset the native button too, not only .naya-voice-btn.
 */
"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const { webcrypto } = require("node:crypto");

const INDEX_HTML = path.join(__dirname, "..", "index.html");

function extractBraced(src, from) {
  const start = src.indexOf("{", from);
  assert.notEqual(start, -1, "no opening brace found");
  let depth = 0;
  let quote = null;
  let escaped = false;
  let lineComment = false;
  let blockComment = false;
  for (let i = start; i < src.length; i++) {
    const ch = src[i];
    const next = src[i + 1] || "";
    if (lineComment) {
      if (ch === "\n") lineComment = false;
      continue;
    }
    if (blockComment) {
      if (ch === "*" && next === "/") { blockComment = false; i++; }
      continue;
    }
    if (quote) {
      if (escaped) escaped = false;
      else if (ch === "\\") escaped = true;
      else if (ch === quote) quote = null;
      continue;
    }
    if (ch === "/" && next === "/") { lineComment = true; i++; continue; }
    if (ch === "/" && next === "*") { blockComment = true; i++; continue; }
    if (ch === "'" || ch === '"' || ch === "`") { quote = ch; continue; }
    if (ch === "{") depth++;
    else if (ch === "}") {
      depth--;
      if (depth === 0) return src.slice(start, i + 1);
    }
  }
  throw new Error("unbalanced braces extracting NayaVoice");
}

class FakeButton {
  constructor() {
    this._classes = new Set();
    this._attrs = {};
    this.dataset = {};
    this.style = {};
    this.innerHTML = "";
    const self = this;
    this.classList = {
      add: (...cs) => cs.forEach((c) => self._classes.add(c)),
      remove: (...cs) => cs.forEach((c) => self._classes.delete(c)),
      contains: (c) => self._classes.has(c),
      toggle: (c, force) => {
        if (force === undefined) force = !self._classes.has(c);
        if (force) self._classes.add(c); else self._classes.delete(c);
        return force;
      },
    };
  }
  set className(v) { this._classes = new Set(String(v).split(/\s+/).filter(Boolean)); }
  get className() { return [...this._classes].join(" "); }
  setAttribute(k, v) { this._attrs[k] = String(v); }
  getAttribute(k) { return k in this._attrs ? this._attrs[k] : null; }
  addEventListener() {}
  querySelector() { return null; }
  closest() { return null; }
}

/* Match the selector shapes NayaVoice itself queries: comma lists of
   .class chains with an optional [data-kind="..."] term. */
function matchesSelector(el, selector) {
  return selector.split(",").some((term) => {
    const kind = term.match(/\[data-kind="([^"]+)"\]/);
    if (kind && el.dataset.kind !== kind[1]) return false;
    const classes = [...term.matchAll(/\.([\w-]+)/g)].map((m) => m[1]);
    return classes.length > 0 && classes.every((c) => el.classList.contains(c));
  });
}

function loadVoice({ fetchImpl, cryptoImpl, buttons = [] } = {}) {
  const src = fs.readFileSync(INDEX_HTML, "utf8");
  const at = src.indexOf("const NayaVoice = {");
  assert.notEqual(at, -1, "inline NayaVoice not found in index.html");
  const literal = extractBraced(src, at);

  const calls = { fetch: [], toast: [] };
  class FakeAudio {
    constructor() { this._handlers = {}; this.paused = true; }
    addEventListener(name, fn) { this._handlers[name] = fn; }
    removeAttribute() {}
    load() {}
    pause() { this.paused = true; }
    set src(_url) {
      // Every probe misses: no baked/cache audio exists in these tests.
      setImmediate(() => this._handlers.error && this._handlers.error());
    }
    get src() { return ""; }
  }
  const sandbox = {
    console,
    setTimeout,
    clearTimeout,
    setInterval,
    clearInterval,
    TextEncoder,
    crypto: cryptoImpl || webcrypto,
    Audio: FakeAudio,
    localStorage: { getItem: () => null, setItem: () => {} },
    document: {
      hidden: false,
      addEventListener: () => {},
      querySelectorAll: (sel) => buttons.filter((b) => matchesSelector(b, sel)),
      createElement: () => new FakeButton(),
      head: { appendChild: () => {} },
    },
    toast: (...args) => calls.toast.push(args),
    fetch: (url, opts) => {
      calls.fetch.push(String(url));
      return fetchImpl(url, opts);
    },
  };
  sandbox.window = sandbox;
  vm.createContext(sandbox);
  vm.runInContext(`this.__voice = ${literal};`, sandbox);
  return { voice: sandbox.__voice, calls };
}

const tick = () => new Promise((r) => setImmediate(r));
async function ticks(n) { for (let i = 0; i < n; i++) await tick(); }

test("stop() during a pending /stream request: no resurrection toast or /synthesize", async () => {
  let rejectStream;
  const { voice, calls } = loadVoice({
    fetchImpl: (url) => {
      if (String(url).endsWith("/stream")) {
        return new Promise((_resolve, reject) => { rejectStream = reject; });
      }
      return Promise.resolve({ ok: true, json: async () => ({}) });
    },
  });

  let ends = 0;
  voice.play("A short note she has never read before.", { onEnd: () => ends++ });
  // Let the cache probe miss and the /stream POST go out.
  for (let i = 0; i < 50 && !rejectStream; i++) await tick();
  assert.ok(rejectStream, "stream request was issued");

  voice.stop();
  const toastsAtStop = calls.toast.length;
  rejectStream(new Error("network down"));
  await ticks(10);

  assert.equal(
    calls.fetch.filter((u) => u.endsWith("/synthesize")).length, 0,
    "a stopped session must not ask the voice service to synthesize"
  );
  assert.equal(calls.toast.length, toastsAtStop,
    "a stopped session must not toast after stop()");
});

test("voice-not-ready path fires onEnd exactly once", async () => {
  const { voice } = loadVoice({
    fetchImpl: async () => ({ ok: true, json: async () => ({}) }),
    // No WebCrypto: the honest not-ready path is the only outcome.
    cryptoImpl: { subtle: { digest: async () => { throw new Error("no webcrypto"); } } },
  });
  let ends = 0;
  voice.play("Another short unread note.", { onEnd: () => ends++ });
  await ticks(20);
  assert.equal(ends, 1, "onEnd must fire exactly once per play()");
});

test("_chunkText never emits a chunk longer than the max", () => {
  const { voice } = loadVoice({ fetchImpl: async () => ({}) });
  const chunks = voice._chunkText("x".repeat(1500), 600);
  assert.ok(chunks.length >= 3);
  for (const c of chunks) assert.ok(c.length <= 600, `chunk of ${c.length} > 600`);
  assert.equal(chunks.join(""), "x".repeat(1500), "no characters lost or duplicated");
});

test("pressed-state tracks playing: _updateButtonStates flips aria-pressed", () => {
  const { voice } = loadVoice({ fetchImpl: async () => ({}) });
  const btn = new FakeButton();
  btn.className = "action primo theme-purple";
  btn.dataset.kind = "naya-voice";
  btn.setAttribute("aria-pressed", "false"); // btn() seats it false at birth
  voice._updateButtonStates(btn, true);
  assert.equal(btn.getAttribute("aria-pressed"), "true",
    "a playing voice button must report pressed");
  assert.ok(btn.classList.contains("playing"));
  voice._updateButtonStates(btn, false);
  assert.equal(btn.getAttribute("aria-pressed"), "false",
    "a stopped voice button must report unpressed");
  assert.ok(!btn.classList.contains("playing"));
});

test("stop() resets the native NAYA VOICE action button, not only .naya-voice-btn", () => {
  const native = new FakeButton();
  native.className = "action primo theme-purple playing";
  native.dataset.kind = "naya-voice";
  native.setAttribute("aria-pressed", "true");
  native.setAttribute("aria-label", "Stop Naya voice");
  const { voice } = loadVoice({ fetchImpl: async () => ({}), buttons: [native] });
  voice.stop();
  assert.ok(!native.classList.contains("playing"),
    "stop() must clear the native button's playing state");
  assert.equal(native.getAttribute("aria-pressed"), "false");
  assert.equal(native.getAttribute("aria-label"), "Play in Naya's voice");
});

test("injected play button is born unpressed", () => {
  const { voice } = loadVoice({ fetchImpl: async () => ({}) });
  const btn = voice.createButton("Some note text.", "sn1");
  assert.equal(btn.getAttribute("aria-pressed"), "false",
    "the toggle semantics exist from birth, not only after first play");
});
