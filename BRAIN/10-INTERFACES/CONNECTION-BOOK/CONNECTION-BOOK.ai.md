# THE CONNECTION BOOK — AI Tongue

## Exact mechanics, per-platform routes, security model, and the production gap list

Source of truth: `~/workspace/user/files/thankyou-page-CONNECT-WORKING.html` ("NayaNET — Thank You — You're Activated"), a working proof whose every button calls a running connection handler. All endpoint paths, grant types, status codes, and behaviours below were read from the page's own script on 2026-12-03. Anything not in the page is labelled **[production]** (required for go-live, not yet present) or **[platform]** (a fact about the third-party platform's connection surface).

---

## 0. THE CANONICAL JOURNEY — THE PICKER IS STEP ZERO

Every route in this book hangs off one spine:

```
BUY → land on thank-you/activation page → PICK YOUR AI (picker)
    → platform route (Allow | Key | Fork) → consent shown word-for-word
    → credential issued → first /me + first note prove the connection live
```

**Step zero for every platform route is the picker.** The citizen taps the AI they use — Muse · ChatGPT · Claude · Gemini · Grok · Another agent — and the route below for that platform begins. The proof page today is Muse-first ("Connect your Muse"; "We recommend Muse — it works beautifully here. ChatGPT, Claude, Gemini, and Grok work too with a key."). Picker parity — every AI with its own button, each opening its own chapter's route — is production gap G3.

---

## 1. THE VERIFIED PROTOCOL (from the page's code)

Transport helper (page script): `call(method, path, token, body)` → JSON body, `Authorization: Bearer <token>` when a token is present, returns `{status, body}`.

### 1.1 Sign-in (proof stand-in)
- `POST /proof/session` → session token. Page copy: "Proof sign-in for this working proof — Hub sign-in replaces it in production." Proof citizen: `newcitizen`.
- **[production]** The Hub session replaces this endpoint; all session-authenticated calls below (authorize, keys, connections list, revoke) then ride the real Hub sign-in.

### 1.2 Way A — Allow (OAuth 2 authorization code + PKCE S256)
1. Client generates `verifier = rnd(64)`; `code_challenge = SHA-256(verifier)`, method `S256`.
2. `POST /oauth/authorize` (session-authenticated) with `{code_challenge, code_challenge_method: "S256", redirect_uri: "https://nayanet.live/connect/callback", state: "ty-" + rnd(8)}` → `200 {code, consent[]}`. The handler returns the consent lines with the code; the page verifies the consent returned matches the promise word for word. **[production]** this step redirects the browser to `redirect_uri` with `code` + `state`; in the proof the handler returns the code in the response body so the flow can be demonstrated on one page.
3. Citizen reads the consent and taps Allow (the page's `choiceAllow`).
4. `POST /oauth/token` (no session) `{grant_type: "authorization_code", code, code_verifier}` → `200 {access_token, refresh_token, expires_in}`.
   - Verified negative test in the page's own flow: exchanging with a **wrong verifier is refused and the code is NOT burned** — the correct exchange afterwards still succeeds.
5. First use: `GET /api/v1/me` with the access token → `200`, response carries identity, `membership`, `membership_info`, and `last_used` (`null` on first use — the page notes this as honest state). Then `POST /api/v1/notes {kind: "quick", body: "Connected from the thank-you page — first note."}` proves write access; `GET /api/v1/notes` lists it.

### 1.3 Refresh + reuse protection (verified, step-by-step in the page's proof script)
`POST /oauth/token {grant_type: "refresh_token", refresh_token}` — rotation: each successful refresh returns a new refresh token and kills the old one. The family model, exactly as the page demonstrates it:
1. Refresh with the live token → 200 (rotation; old token now dead).
2. Replay the dead token once → refused; **family survives** ("family lives after one tolerated replay") — one replay is tolerated as a possible race/ retry.
3. Refresh with the (new) live token → 200.
4. Replay the dead token a **second time** → refused **and the family is killed**.
5. The live refresh token now → refused ("family dead").
6. `GET /api/v1/me` with the family's access token → refused ("dead by design").

So: a stolen-and-replayed refresh token, used twice, destroys the entire token family — access and refresh both — and the citizen simply connects again. Theft converts to a dead connection, never to access.

### 1.4 Way B — Key
- `POST /api/v1/keys` (session-authenticated) `{label}` → **201** `{id, last4, secret}`. The `secret` is returned **once**, in this response only; thereafter the key is identified by `id` + `last4` (`••••<last4>`).
- The key authenticates as a Bearer credential directly: page proof — `GET /api/v1/me` with the new secret → 200.
- Keys appear in the connections inventory (`type: "key"`) with their own Revoke.

### 1.5 Connections inventory + revoke
- `GET /api/v1/connections` (session) → `{connections[], usage}` — every live connection (Allow tokens and keys), each with label/type and `last_used`. The dashboard card renders counts + rows from this.
- `POST /api/v1/connections/revoke` (session) `{id}` → 200. Verified effect: the revoked credential's next `GET /api/v1/me` returns **401** — revocation is immediate, not eventual.

### 1.6 API surface (complete, as exercised by the page)
| Method | Path | Auth | Returns / effect |
|---|---|---|---|
| POST | `/proof/session` | — | proof session **[replaced by Hub sign-in in production]** |
| POST | `/oauth/authorize` | session | 200 `{code, consent[]}` |
| POST | `/oauth/token` | code_verifier / refresh_token | 200 `{access_token, refresh_token, expires_in}` |
| GET | `/api/v1/me` | Bearer (token or key) | identity, membership, membership_info, last_used |
| GET | `/api/v1/notes` | Bearer | citizen's notes list |
| POST | `/api/v1/notes` | Bearer | create note `{kind: "quick" \| "smart", body}` |
| GET | `/api/v1/connections` | session | `{connections[], usage}` |
| POST | `/api/v1/connections/revoke` | session | 200; credential dead immediately (next use 401) |
| POST | `/api/v1/keys` | session | 201 `{id, last4, secret(once)}` |

Callback registered in the proof: `https://nayanet.live/connect/callback`. **[production]** nayanet.live is retired in standing canon — the production callback is `https://nayanet.app/connect/callback`; the redirect_uri allowlist must be updated with the domain move (gap G2).

### 1.7 The permission promise = the scope set (exact, from the page's consent list)
The consent returned by `/oauth/authorize` and displayed before Allow is the complete scope set. There are no other scopes.
1. Read your identity and your four pages.
2. Read your own notes and pages.
3. Create notes for you, quick or smart.
4. See when your Muse last used the connection.
5. Nothing else. No mail.
6. You can revoke any time from your dashboard card, and revocation cuts access immediately.

Scopes 1–4 are grants; 5 is the hard boundary (no mail scope exists — mail endpoints are not in the API surface at all); 6 is the citizen's standing control. Keys carry the same scope set as Allow tokens — the Way B credential is not broader than Way A.

---

## 2. PER-PLATFORM ROUTES — ANALYSIS, SCORES, DEFAULTS

Scored 0–10 on: **Simplicity** (citizen effort; 10 = one sign-in + one tap), **Safety** (credential hygiene the route gives by default), **Support today** (the platform's connection surface as it actually stands). Overall = the route's fitness as the platform default, judged against the director's standard: *"just click allow. Boom."* A platform that cannot do one-tap says so; its simplest real route is its default.

### 2.1 Muse — DEFAULT: Allow (native OAuth)
Muse's connector surface supports OAuth sign-in natively; the proof page is built around exactly this ("Open Muse → 'Connect me to NayaNET' → sign in → Allow").
| Route | Simplicity | Safety | Support | Verdict |
|---|---|---|---|
| **Allow (OAuth + PKCE)** | 10 | 9 | 9 | **DEFAULT** — the literal "click allow, boom" |
| Key | 6 | 7 | 9 | fallback for Muse surfaces without connector OAuth |
| Fork | 3 | 8 | 5 | owners only |
Flow: picker → Muse → "Open Muse" → citizen says "Connect me to NayaNET" in Muse → authorize (§1.2) → consent → Allow → token exchange → first /me + first note. Failure modes: Allow tapped before authorize (page instructs: open Muse first — the code only exists after authorize); wrong-verifier exchange refused without burning the code (retry with correct verifier); expired session → re-run proof/Hub sign-in.

### 2.2 ChatGPT — DEFAULT: OAuth connector / GPT Action (Allow-equivalent); fallback Key
**[platform]** ChatGPT connects third-party services two real ways: connectors (OAuth sign-in) and custom GPT Actions (OAuth or API-key auth). Both can carry the §1.2 flow; the API surface (§1.6) is plain REST+Bearer, which GPT Actions consume directly.
| Route | Simplicity | Safety | Support | Verdict |
|---|---|---|---|
| **OAuth connector / GPT Action** | 8 | 9 | 6 | **DEFAULT** — sign-in + Allow inside ChatGPT; needs the connector/GPT published first (gap G4) |
| Key (GPT Action API-key auth) | 6 | 7 | 8 | works today once a GPT/action shell exists; secret pasted once |
| Fork | 3 | 8 | 4 | owners only |
Honest note: not one-tap on our page — the Allow happens inside ChatGPT's own surface. Failure modes: action configured with the key instead of OAuth (citizen sees a key prompt — reconfigure or use Key route deliberately); consent mismatch (the action must request no scopes beyond §1.7 — there are none to request).

### 2.3 Claude — DEFAULT: MCP connector with OAuth (Allow-equivalent); fallback Key
**[platform]** Claude's connector system is built on MCP (Model Context Protocol); remote MCP servers authenticate by OAuth. NayaNET's route is an MCP server fronting the same §1.6 API (tools: read me/pages, read notes, create note) with OAuth = the §1.2 flow.
| Route | Simplicity | Safety | Support | Verdict |
|---|---|---|---|
| **MCP connector + OAuth** | 8 | 9 | 7 | **DEFAULT** — one "add connection" step, then sign-in + Allow |
| Key (REST via API/agent) | 6 | 7 | 8 | for Claude API / agent-framework use today |
| Fork | 3 | 8 | 5 | owners only |
Failure modes: stale connector (remove + re-add forces a fresh authorize); revoked connection (dashboard shows it; reconnect from the thank-you page); MCP server must map tools 1:1 onto §1.7 scopes — no tool may exist for mail or anything outside the promise.

### 2.4 Gemini — DEFAULT: Key (REST). No one-tap exists today — stated plainly.
**[platform]** Gemini's consumer surface offers no third-party OAuth connector door equivalent to Muse's/Claude's for a service like NayaNET. Its real integration surfaces (API, agent frameworks) take a key and call REST — which §1.6 already is.
| Route | Simplicity | Safety | Support | Verdict |
|---|---|---|---|
| **Key (REST + Bearer)** | 6 | 7 | 8 | **DEFAULT** — copy once, paste once |
| Allow | — | — | 2 | not offered by the platform today; do not fake it |
| Fork | 3 | 8 | 4 | owners only |
Failure modes: lost secret (shown once → revoke + reissue; never recoverable by design); pasted with whitespace (clean paste or reissue); revoked key in use → 401 (reconnect).

### 2.5 Grok — DEFAULT: Key (REST)
**[platform]** Grok's programmatic surface is an OpenAI-compatible REST API; a Bearer key against §1.6 is the native shape. No consumer one-tap OAuth door for third-party citizen connections today.
| Route | Simplicity | Safety | Support | Verdict |
|---|---|---|---|
| **Key (REST + Bearer)** | 6 | 7 | 8 | **DEFAULT** |
| Allow | — | — | 2 | not offered today |
| Fork | 3 | 8 | 4 | owners only |
Failure modes: as Gemini — shown-once loss → revoke + reissue; 401 = revoked or wrong key.

### 2.6 Any AI agent — DEFAULT: Key; Allow where the agent can browse; Fork for self-hosters
| Route | Simplicity | Safety | Support | Verdict |
|---|---|---|---|
| **Key (REST + Bearer)** | 6 | 7 | 10 | **DEFAULT** — every agent framework can send a Bearer header |
| Allow (full §1.2 flow) | 8 | 9 | varies | for agents with a real browser + a human present to tap Allow |
| Fork | 3 | 9 | 6 | **the owner's route** — full copy, full ownership, self-maintained |
Agent rules: an agent that cannot hold a secret safely must not be given a key (use Allow, or a short-lived token via its owner); every agent connection appears in `GET /api/v1/connections` and is revocable identically; an unrecognized connection on the dashboard = revoke first.

### 2.7 Route summary
| Platform | Default route | One-tap Allow? |
|---|---|---|
| Muse | Allow (OAuth + PKCE) | **Yes — literal** |
| ChatGPT | OAuth connector / GPT Action | Inside ChatGPT's surface |
| Claude | MCP connector + OAuth | Near — one add step, then Allow |
| Gemini | Key | No — platform has no door; key is the honest route |
| Grok | Key | No — same |
| Any agent | Key (Allow if it can browse; Fork for owners) | Where the agent supports it |

---

## 3. SECURITY MODEL (as proven by the page)
- **PKCE S256 everywhere on Allow.** 64-char verifier; only its SHA-256 challenge leaves the client before authorization. Wrong verifier → refusal, code unburned.
- **Short-lived access, rotating refresh.** Access tokens carry `expires_in`; refresh rotates on every use; the old refresh dies at rotation.
- **Reuse detection with graduated response.** Dead-token replay #1 refused, family tolerated (race protection); replay #2 kills the family — access + refresh — by design (§1.3).
- **Shown-once secrets.** Key secrets exist in plaintext exactly once (the 201 response). The system thereafter knows `id` + `last4` only, as displayed.
- **Instant, total revoke.** One call from the citizen's own dashboard session; the credential's next use is 401. Applies identically to Allow connections and keys.
- **Consent is the scope.** The handler returns the consent lines at authorize time and the page checks them word-for-word against the promise; there is no scope outside §1.7 to grant, and no mail surface exists in the API at all.
- **Attribution.** Every connection is listed with type/label and `last_used`; the citizen can always answer "what is connected to my world, and when did it last act?"

## 4. FAILURE MODES + FIXES (cross-platform)
| Failure | Signal | Fix |
|---|---|---|
| Allow tapped before authorize | page: "Tap Open Muse first" | run the platform's open step; the code comes from authorize |
| Wrong PKCE verifier | token exchange refused | retry with correct verifier — code not burned |
| Session expired before authorize/keys | handler refuses session calls | sign in again (Hub sign-in in production), restart the tap |
| Access token expired | API 401 | refresh (§1.3); if refresh refused, the family may be dead → reconnect |
| Refresh replay detected twice | family dead; /me refused | reconnect via Allow — by design; investigate the leak before reconnecting a key |
| Key lost | citizen never saw/stored the secret | revoke by id from dashboard; issue a new key. The old secret is unrecoverable — by design |
| Key/token returns 401 after revoke | expected | the credential is dead; connect again if wanted |
| Consent text differs from the promise | authorize returns consent[] | **stop** — do not Allow; the handler is not running the canonical promise |
| Connection visible on dashboard but citizen didn't make it | inventory row unrecognized | revoke immediately; then reconnect own devices |

## 5. PRODUCTION GAP LIST — WHAT GO-LIVE ACTUALLY REQUIRES
The proof is complete; production is a landing, not a rebuild. In order:
- **G1 — Deploy the connection handler at production.** The handler the page calls must run at the production origin, with the §1.6 surface and §3 behaviours intact. Nothing in the flow changes; its address does.
- **G2 — Domain + callback.** Standing canon: nayanet.app is the official domain, nayanet.live retired. Register `https://nayanet.app/connect/callback` as the redirect_uri; update the authorize call's redirect_uri accordingly. (Proof uses nayanet.live.)
- **G3 — The picker.** Rebuild the connect section as the picker: Muse · ChatGPT · Claude · Gemini · Grok · Another agent, each button opening its §2 route. (Proof is Muse-first, others via Key.)
- **G4 — Platform adapters.** Muse connector registration (Allow as-is); ChatGPT connector / GPT Action published with OAuth against §1.2; Claude remote MCP server fronting §1.6 with OAuth. Gemini/Grok/agent need no adapter — Key ships day one.
- **G5 — Hub sign-in replaces `POST /proof/session`.** Session-authenticated calls (authorize, keys, connections, revoke) ride the citizen's real Hub session.
- **G6 — Dashboard card live in the Hub.** Connections inventory, last_used, note counts, per-connection Revoke — wired to `GET /api/v1/connections` + revoke, in the citizen's Hub, not only on the thank-you page.
- **G7 — The thank-you page itself deployed** as the post-purchase landing (buy → land), so the journey's first two steps are real.
- **G8 — Production token/secret hygiene confirmed in the handler's deployment config:** access-token lifetime (expires_in value), refresh-family parameters matching §1.3 exactly (one tolerated replay, kill on second), key secrets stored hashed with last4 display only. The proof demonstrates the behaviours; production config must be read back and verified against §1.3/§1.4 before the tap.
- **G9 — Abuse controls:** rate limits on /oauth/token and /api/v1/keys, key-issuance caps per citizen. Not present in the proof; required before public keys.
- **G10 — The go-live tap.** The director's production gate. Everything above is prepared so the tap is a formality: handler live, sign-in real, picker standing, adapters registered, dashboard wired, config verified — then tap, then a citizen-zero walk (buy → land → pick → Allow → first note → revoke → 401) clicked end to end as the production proof.

---

*The Connection Book — AI tongue. Endpoints, grants, and status behaviours are the page's own, verified 2026-12-03; platform-surface statements are labelled [platform]; production requirements are labelled [production]/G-items and are not claimed to exist.*
