# NayaNET live doors receipt — 2026-12-14 (first receipt)

Collected 2026-12-14T22:36:49Z to 2026-12-14T22:39Z (2026-12-14 15:36:49 MST (UTC-7) to about 15:39), America/Vancouver. Method: curl, openssl s_client, DNS-over-HTTPS (dns.google). Read-only. No browser. Every claim below points to a saved file under raw/.

Read-only run: GET and HEAD requests to public URLs only. No logins, no forms, no writes, no mail read, nothing posted.

## What answered

- https://nayanet.app/ answers HTTP/2 200 with no redirect. Body 1,012,047 bytes, sha256 `ed7d65a5…bd59e37`. Title: "NayaNET — The Intelligent Network: Create, Learn and Grow with AI". (raw/chain_https___nayanet.app_.hdr, raw/body_https___nayanet.app_.html)
- https://www.nayanet.app/ answers 200 with no redirect to the apex; body sha256 is identical to the apex.
- The page is not an empty JS shell: its text, 170 buttons, 28 inline style blocks and 19 inline scripts are in the served HTML, and there are no external script files. What happens on a click is still unproven.
- All 16 checked subdomains resolve to the same two Cloudflare addresses (104.21.33.87, 172.67.160.181). DNS: apex A 172.67.160.181 / 104.21.33.87, AAAA 2606:4700:3037::ac43:a0b5 / 2606:4700:3036::6815:2157, no CNAME, NS aldo/princess.ns.cloudflare.com. (raw/dns-doh.txt)
- Network note: The box resolver (198.18.0.53) maps nayanet.app to 198.18.128.3 (an egress path). Public DNS (dns.google) gives Cloudflare 104.21.33.87 / 172.67.160.181. Over the box path, port 80 returned an empty reply (curl exit 52); pinned to the public Cloudflare IP with --resolve, port 80 answered. HTTPS answers were identical on both paths.

## Plain HTTP and www

- http://nayanet.app/ and http://www.nayanet.app/, pinned to the public Cloudflare IP: **HTTP/1.1 200 OK, no redirect to HTTPS**. The body is the same as the HTTPS homepage. (raw/direct_http___nayanet.app_.hdr, raw/direct_http___www.nayanet.app_.hdr)
- Over the box's own path, port 80 gave an empty reply (curl exit 52), so that path proves nothing about port 80.
- www is not redirected to the apex on either scheme.

## TLS

- nayanet.app: issuer C=US, O=Google Trust Services, CN=WE1; SANs nayanet.app, reports.nayanet.app, *.reports.nayanet.app; valid until Feb 12 14:15:12 2027 GMT (2027-02-12 07:15:12 Vancouver); TLSv1.3, TLS_AES_256_GCM_SHA384, ALPN h2, verify OK.
- www.nayanet.app: issuer C=US, O=Let's Encrypt, CN=YE2; SANs *.nayanet.app, nayanet.app; valid until Jan 31 16:00:50 2027 GMT (2027-01-31 09:00:50 Vancouver); TLSv1.3.
- TLS 1.2 is accepted. TLS 1.0/1.1: unproven: local openssl refused to offer TLS 1.0/1.1 ('no protocols available'), so server support was not tested.

## Security and cache headers (final homepage)

- Present: `cache-control: no-store, no-cache, must-revalidate`, `server: cloudflare`, `cf-cache-status: HIT`, `x-front-door: cache-hit`, `alt-svc: h3`.
- **Missing on every saved response (homepage, doors, well-known files):** Strict-Transport-Security, Content-Security-Policy, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy. The homepage also has no CSP in a meta tag.
- Compression: With Accept-Encoding: br, gzip the homepage is served content-encoding: br, 231,170 bytes transferred vs 1,012,047 decoded (decoded sha256 equals the plain fetch).

## Homepage head

- lang="en" (data-variant="aluminum"); viewport `width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover`; canonical https://nayanet.app/.
- Meta description and the OG/Twitter tags are present (og:image and twitter:image = https://nayanet.app/images/intel-today-cover.png).
- **No manifest link and no favicon/icon link** in the homepage HTML. /personal does link `manifest.json`.
- No robots meta and no X-Robots-Tag on the homepage.

## Well-known files

| path | fetched (UTC) | status | type | bytes | sha256 | note |
|---|---|---|---|---|---|---|
| /404-test-nonexistent | 2026-12-14T22:37:31Z | 302 → 200 | text/html;charset=utf-8 | 10518475 | `f4a1ff7bd275393d…` | 302 → https://nayanet.app/personal → 200 'Your Personal Home — NayaNET' |
| /.well-known/security.txt | 2026-12-14T22:37:30Z | 200 | text/html;charset=utf-8 | 1012047 | `ed7d65a539a4ba4c…` | same bytes as homepage (HTML fallback) |
| /favicon.ico | 2026-12-14T22:37:30Z | 200 | text/html;charset=utf-8 | 1012047 | `ed7d65a539a4ba4c…` | same bytes as homepage (HTML fallback) |
| /images/intel-today-cover.png (og:image) | 2026-12-14T22:37:31Z | 200 | text/html;charset=utf-8 | 1012047 | `ed7d65a539a4ba4c…` | og:image URL returns homepage HTML, not an image |
| /manifest.json | 2026-12-14T22:37:30Z | 200 | application/manifest+json;charset=utf-8 | 581 | `b4abd81c41e85f41…` |  |
| /manifest.webmanifest | 2026-12-14T22:37:30Z | 200 | application/manifest+json;charset=utf-8 | 581 | `b4abd81c41e85f41…` |  |
| /naya-emblem-cut.png | 2026-12-14T22:37:31Z | 200 | image/png | 2592251 | `a81e4e9d0d6040fc…` |  |
| /robots.txt | 2026-12-14T22:37:29Z | 200 | text/plain;charset=UTF-8 | 321 | `8bf998128b6eed5b…` |  |
| /security.txt | 2026-12-14T22:37:30Z | 200 | text/html;charset=utf-8 | 1012047 | `ed7d65a539a4ba4c…` | same bytes as homepage (HTML fallback) |
| /site.webmanifest | 2026-12-14T22:37:30Z | 200 | text/html;charset=utf-8 | 1012047 | `ed7d65a539a4ba4c…` | same bytes as homepage (HTML fallback) |
| /sitemap_index.xml | 2026-12-14T22:37:29Z | 200 | text/html;charset=utf-8 | 1012047 | `ed7d65a539a4ba4c…` | same bytes as homepage (HTML fallback) |
| /sitemap.xml | 2026-12-14T22:37:29Z | 200 | application/xml;charset=UTF-8 | 346 | `82a2d40abdfebb75…` |  |

- robots.txt (321 B): allows Googlebot, Bingbot, OAI-SearchBot, Claude-SearchBot, PerplexityBot; disallows GPTBot and ClaudeBot; `*` allows / and disallows /api/; lists the sitemap.
- sitemap.xml (346 B) lists only https://nayanet.app/ and https://nayanet.app/s/sn2696. **/s/sn2696 returns 404** "Note not found" with `x-robots-tag: noindex, nofollow`.
- manifest.json (581 B): name "NayaNET — Intelligent Sovereign Network", start_url /index.html, icons icon-192.png and icon-512.png. Both icons return 200 image/png. /index.html returns the homepage bytes.
- security.txt is not served: both paths return the homepage HTML with 200. /favicon.ico also returns the homepage HTML with 200.
- Unknown paths do not all 404 the same way: /404-test-nonexistent 302s to /personal, while /facebookalternative and /s/sn2696 return real 404s.

## Doors

| URL | kind | fetched UTC / Vancouver | first status → final | final URL | bytes | sha256 | title |
|---|---|---|---|---|---|---|---|
| https://nayanet.app/ | named door | 2026-12-14T22:37:52Z / 15:37:52 | HTTP/2 200 | https://nayanet.app/ | 1012047 | `ed7d65a539a4ba4c` | NayaNET — The Intelligent Network: Create, Learn and Grow with AI |
| https://about.nayanet.app/ | named door | 2026-12-14T22:37:52Z / 15:37:52 | HTTP/2 200 | https://about.nayanet.app/ | 1319 | `afc9e94cd8315008` | NayaNET — Your About Page |
| https://mail.nayanet.app/ | named door (headers only) | 2026-12-14T22:37:52Z / 15:37:52 | HTTP/2 200 | https://mail.nayanet.app/ | n/a (HEAD) | `` | not read (headers only) |
| https://calendar.nayanet.app/ | named door | 2026-12-14T22:37:53Z / 15:37:53 | HTTP/2 200 | https://calendar.nayanet.app/ | 797832 | `c09d3a5cea1d3107` | Smart Calendar — Your Days, Organized on NayaNET |
| https://project.nayanet.app/ | named door | 2026-12-14T22:37:53Z / 15:37:53 | HTTP/2 200 | https://project.nayanet.app/ | 130750 | `01a1040ee7ea8fab` | Project Intelligence — NayaNET |
| https://wisdomladder.nayanet.app/ | named door | 2026-12-14T22:37:54Z / 15:37:54 | HTTP/2 200 | https://wisdomladder.nayanet.app/ | 51224596 | `fd5f194f9b106978` | The Wisdom Ladder — A Story of Wisdom on NayaNET |
| https://nayanet.app/hub | named door | 2026-12-14T22:37:59Z / 15:37:59 | HTTP/2 200 | https://nayanet.app/hub | 5366225 | `0375a8d054e68184` | The Hub — NayaNET |
| https://connections.nayanet.app/ | named door | 2026-12-14T22:37:59Z / 15:37:59 | HTTP/2 200 | https://connections.nayanet.app/ | 83696 | `d0c92b80580e7042` | Connections — Find Your People on NayaNET |
| https://nayanet.app/rooms/today | named door | 2026-12-14T22:37:59Z / 15:37:59 | HTTP/2 200 | https://nayanet.app/rooms/today | 243181 | `7d1a76a00391f590` | Intel Today — Today’s Intelligence on NayaNET |
| https://nayanet.app/rooms/reports | named door | 2026-12-14T22:37:59Z / 15:37:59 | HTTP/2 200 | https://nayanet.app/rooms/reports | 370817 | `d7d262e75711d7cd` | Your Reports — NayaNET |
| https://dashboard.nayanet.app/ | named door | 2026-12-14T22:37:59Z / 15:37:59 | HTTP/2 200 | https://dashboard.nayanet.app/ | 1323 | `a114dc660ffe42f4` | NayaNET — Your Smart Dashboard |
| https://settings.nayanet.app/ | named door | 2026-12-14T22:37:59Z / 15:37:59 | HTTP/2 200 | https://settings.nayanet.app/ | 566 | `a03b995c6a5dcd1f` | Settings - NayaNET |
| https://smartscore.nayanet.app/ | named door | 2026-12-14T22:37:59Z / 15:37:59 | HTTP/2 200 | https://smartscore.nayanet.app/ | 1397329 | `9b14c260859db074` | School of Wisdom — NayaNET |
| https://nayanet.app/ainotetaker | named door (path) | 2026-12-14T22:38:00Z / 15:38:00 | HTTP/2 302 → HTTP/2 200 | https://nayanet.app/personal | 10518475 | `f4a1ff7bd275393d` | Your Personal Home — NayaNET |
| https://nayanet.app/secondbrainapp | named door (path) | 2026-12-14T22:38:00Z / 15:38:00 | HTTP/2 302 → HTTP/2 200 | https://nayanet.app/personal | 10518475 | `f4a1ff7bd275393d` | Your Personal Home — NayaNET |
| https://nayanet.app/buildasecondbrain | named door (path) | 2026-12-14T22:38:00Z / 15:38:00 | HTTP/2 302 → HTTP/2 200 | https://nayanet.app/personal | 10518475 | `f4a1ff7bd275393d` | Your Personal Home — NayaNET |
| https://nayanet.app/securedatastorage | named door (path) | 2026-12-14T22:38:01Z / 15:38:01 | HTTP/2 302 → HTTP/2 200 | https://nayanet.app/personal | 10518475 | `f4a1ff7bd275393d` | Your Personal Home — NayaNET |
| https://nayanet.app/aiforbeginners | named door (path) | 2026-12-14T22:38:01Z / 15:38:01 | HTTP/2 302 → HTTP/2 200 | https://nayanet.app/personal | 10518475 | `f4a1ff7bd275393d` | Your Personal Home — NayaNET |
| https://nayanet.app/aiautomationtools | named door (path) | 2026-12-14T22:38:02Z / 15:38:02 | HTTP/2 302 → HTTP/2 200 | https://nayanet.app/personal | 10518475 | `f4a1ff7bd275393d` | Your Personal Home — NayaNET |
| https://nayanet.app/facebookalternative | named door (path) | 2026-12-14T22:38:03Z / 15:38:03 | HTTP/2 404 | https://nayanet.app/facebookalternative | 380 | `6bf59867a2c98099` | Link not found — NayaNET |
| https://nayanet.app/makemoneywithai | named door (path) | 2026-12-14T22:38:03Z / 15:38:03 | HTTP/2 302 → HTTP/2 200 | https://nayanet.app/personal | 10518475 | `f4a1ff7bd275393d` | Your Personal Home — NayaNET |
| https://nayanet.app/allinonebusinessplatform | named door (path) | 2026-12-14T22:38:03Z / 15:38:03 | HTTP/2 302 → HTTP/2 200 | https://nayanet.app/personal | 10518475 | `f4a1ff7bd275393d` | Your Personal Home — NayaNET |
| https://nayanet.app/bestonlinecommunityplatform | named door (path) | 2026-12-14T22:38:03Z / 15:38:03 | HTTP/2 302 → HTTP/2 200 | https://nayanet.app/personal | 10518475 | `f4a1ff7bd275393d` | Your Personal Home — NayaNET |
| https://nayanet.app/buildamembershipwebsite | named door (path) | 2026-12-14T22:38:04Z / 15:38:04 | HTTP/2 302 → HTTP/2 200 | https://nayanet.app/personal | 10518475 | `f4a1ff7bd275393d` | Your Personal Home — NayaNET |
| https://nayanet.app/bestcommunityplatform | named door (path) | 2026-12-14T22:38:04Z / 15:38:04 | HTTP/2 302 → HTTP/2 200 | https://nayanet.app/personal | 10518475 | `f4a1ff7bd275393d` | Your Personal Home — NayaNET |
| https://nayanet.app/howgoodismywebsite | named door (path) | 2026-12-14T22:38:05Z / 15:38:05 | HTTP/2 302 → HTTP/2 200 | https://nayanet.app/personal | 10518475 | `f4a1ff7bd275393d` | Your Personal Home — NayaNET |
| https://nayanet.app/makeyouraiwise | named door (path) | 2026-12-14T22:38:05Z / 15:38:05 | HTTP/2 302 → HTTP/2 200 | https://nayanet.app/personal | 10518475 | `f4a1ff7bd275393d` | Your Personal Home — NayaNET |
| https://nayanet.app/wisdomtest | proposed, not a door | 2026-12-14T22:38:05Z / 15:38:05 | HTTP/2 302 → HTTP/2 200 | https://nayanet.app/personal | 10518475 | `f4a1ff7bd275393d` | Your Personal Home — NayaNET |
| https://nayanet.app/agreement | linked from homepage | 2026-12-14T22:38:06Z / 15:38:06 | HTTP/2 200 | https://nayanet.app/agreement | 207467 | `52446d9b875e833e` | Collective Agreement — NayaNET |
| https://nayanet.app/identity.html | linked from homepage | 2026-12-14T22:38:06Z / 15:38:06 | HTTP/2 200 | https://nayanet.app/identity.html | 345316 | `38180048d760e1e7` | NayaNET — Smart Identity Activation |
| https://nayanet.app/pricing | linked from homepage | 2026-12-14T22:38:06Z / 15:38:06 | HTTP/2 200 | https://nayanet.app/pricing | 11293329 | `1c6c5eacc82d5ad4` | Welcome to Naya World — NayaNET |
| https://12elements.nayanet.app/ | linked from homepage | 2026-12-14T22:38:06Z / 15:38:06 | HTTP/2 200 | https://12elements.nayanet.app/ | 22756063 | `65e2195d604495db` | The Twelve Elements of NayaNET |
| https://academy.nayanet.app/ | linked from homepage | 2026-12-14T22:38:07Z / 15:38:07 | HTTP/2 200 | https://academy.nayanet.app/ | 99436 | `78b6d72702f40347` | Naya Power Academy — NayaNET |
| https://anatomy.nayanet.app/ | linked from homepage | 2026-12-14T22:38:07Z / 15:38:07 | HTTP/2 200 | https://anatomy.nayanet.app/ | 151395 | `6b3231c49b6cc93e` | The Anatomy of Naya |
| https://howitworks.nayanet.app/ | linked from homepage | 2026-12-14T22:38:07Z / 15:38:07 | HTTP/2 200 | https://howitworks.nayanet.app/ | 23726092 | `495e3211d3b1c48b` | The School of Naya — NayaNET |
| https://innovations.nayanet.app/ | linked from homepage | 2026-12-14T22:38:11Z / 15:38:11 | HTTP/2 200 | https://innovations.nayanet.app/ | 39387051 | `144b76580f7eda67` | Top Ten Innovations — NayaNET |
| https://storyofnaya.nayanet.app/ | linked from homepage | 2026-12-14T22:38:17Z / 15:38:17 | HTTP/2 200 | https://storyofnaya.nayanet.app/ | 339004 | `dfa280650aa152a2` | The Story of Naya — NayaNET |
| https://nayanet.app/personal | redirect target of unknown paths and key paths | 2026-12-14T22:38:17Z / 15:38:17 | HTTP/2 200 | https://nayanet.app/personal | 10518475 | `f4a1ff7bd275393d` | Your Personal Home — NayaNET |
| https://nayanet.app/dashboard | linked from homepage | 2026-12-14T22:38:17Z / 15:38:17 | HTTP/2 200 | https://nayanet.app/dashboard | 2246458 | `6b1ca84cc559771c` | Smart Score Dashboard — NayaNET |
| https://nayanet.app/index.html | manifest start_url | 2026-12-14T22:38:18Z / 15:38:18 | HTTP/2 200 | https://nayanet.app/index.html | 1012047 | `ed7d65a539a4ba4c` | NayaNET — The Intelligent Network: Create, Learn and Grow with AI |
| https://nayanet.app/icon-192.png | manifest icon | 2026-12-14T22:38:18Z / 15:38:18 | HTTP/2 200 | https://nayanet.app/icon-192.png | 42571 | `2b033fc494fcaf14` | — |
| https://nayanet.app/icon-512.png | manifest icon | 2026-12-14T22:38:18Z / 15:38:18 | HTTP/2 200 | https://nayanet.app/icon-512.png | 252607 | `e66b77e03c7995b2` | — |
| https://nayanet.app/sw.js | service worker registered by /personal | 2026-12-14T22:38:18Z / 15:38:18 | HTTP/2 200 | https://nayanet.app/sw.js | 567 | `abac2ab507fc1627` | — |
| https://reports.nayanet.app/ | named in apex TLS certificate SAN | 2026-12-14T22:38:18Z / 15:38:18 | HTTP/2 200 | https://reports.nayanet.app/ | 376379 | `e7a1407a644698d2` | Your Reports — NayaNET |
| https://www.nayanet.app/ | www host | 2026-12-14T22:38:18Z / 15:38:18 | HTTP/2 200 | https://www.nayanet.app/ | 1012047 | `ed7d65a539a4ba4c` | NayaNET — The Intelligent Network: Create, Learn and Grow with AI |
| https://nayanet.app/s/sn2696 | listed in sitemap.xml | 2026-12-14T22:38:19Z / 15:38:19 | HTTP/2 404 | https://nayanet.app/s/sn2696 | 14 | `233e5d18a5087499` | — |
| https://nayanet.app/space | referenced in homepage JS (bare path, GET only) | 2026-12-14T22:38:19Z / 15:38:19 | HTTP/2 200 | https://nayanet.app/space | 851170 | `7690e30400906b5b` | Our Community |
| https://nayanet.app/business | referenced in homepage JS (bare path, GET only) | 2026-12-14T22:38:19Z / 15:38:19 | HTTP/2 200 | https://nayanet.app/business | 10516673 | `b6bd3c88704cf529` | Acme Corp |
| https://nayanet.app/joinus | referenced in homepage JS (bare path, GET only) | 2026-12-14T22:38:20Z / 15:38:20 | HTTP/2 302 → HTTP/2 200 | https://nayanet.app/welcome | 3103 | `2d5a7b7b0de6d050` | Welcome to NayaNET — Your Gift of Wisdom |

In plain words:
- The 13 named doors: nayanet.app/, about, mail (headers only), calendar, project, wisdomladder, /hub, connections, /rooms/today, /rooms/reports, dashboard, settings and smartscore all answer **200** with no redirect.
  - about.nayanet.app and dashboard.nayanet.app serve small pages that say the page "lives inside NayaNET" and redirect by meta refresh (2 s) and JS to https://nayanet.app/, or to /<alias> if localStorage has one.
  - settings.nayanet.app (566 B) says "Your settings live at your own address" and redirects by JS to /<alias> only if localStorage has one. Otherwise it stays on that page.
  - smartscore.nayanet.app has the title "School of Wisdom — NayaNET".
  - wisdomladder.nayanet.app is 51,224,596 bytes.
- Of the 14 key paths, **13 answer 302 → https://nayanet.app/personal** (200, "Your Personal Home — NayaNET", 10,518,475 B). That is the same answer an unknown path gets. **/facebookalternative returns 404** "That Smart Link doesn't exist", and its link points to https://nayanet.live/.
- /wisdomtest (proposed, not a door) answers 302 → /personal, the same as an unknown path. So it does not serve a page of its own.
- Other entry points linked from the homepage: /agreement, /identity.html and /pricing answer 200. The subdomains 12elements, academy, anatomy, howitworks, innovations and storyofnaya answer 200. reports.nayanet.app (named in the apex certificate) answers 200 "Your Reports — NayaNET".
- /joinus 302s to /welcome, which serves a page that meta-refreshes to https://nayanet.app/?from=welcome. /business (no name given) returns 200 with the title "Acme Corp". /space returns 200 "Our Community". /dashboard returns 200 "Smart Score Dashboard — NayaNET".
- sw.js is a self-retiring service worker: it clears caches and unregisters itself.

## Front door measures (homepage HTML; all CSS and JS are inline, and the only linked stylesheets are Google Fonts, which are cross-origin)

- Status 200, 1012047 bytes, sha256 `ed7d65a539a4ba4c1c45e908a40285ecb554088c3a0cbe492782e7f1fbd59e37`. CSS/HTML comments were blanked before counting.
- "99%" appears **15** times. 4 of those are page copy ("99% of people failing/fail"); the rest are CSS gradient stops or image-position values such as "101.99%".
- #706a77: 1 hex occurrence(s), 0 rgb() occurrence(s). Context: `.ib-state, #fpLegal .ib-state{   margin-left: auto; color: #706a77; font-size: 11px;   letter-sp`
- #817a89: 1 hex occurrence(s), 0 rgb() occurrence(s). Context: `-meta{   display: flex; gap: 8px; flex-wrap: wrap;   color: #817a89; font-size: 11px; font-weight`
- #aab3c2: 1 hex occurrence(s), 0 rgb() occurrence(s). Context: `70,.38);   transition:.35s; }  .input::placeholder{   color:#aab3c2; }  .input:focus, .input.fill`
- font-size declarations: 213 in total, 183 of them in px. **89 px declarations are below 17px; the minimum is 11px.**
- px sizes below 17: 11px×6, 12px×6, 12.5px×7, 13px×15, 13.5px×2, 14px×20, 14.5px×1, 15px×15, 15.5px×1, 16px×13, 16.5px×3
- px sizes not in {17, 19, 25}: 11px×6, 12px×6, 12.5px×7, 13px×15, 13.5px×2, 14px×20, 14.5px×1, 15px×15, 15.5px×1, 16px×13, 16.5px×3, 18px×10, 20px×11, 21px×2, 22px×3, 24px×7, 30px×4, 54px×1, 64px×2, 80px×2
- Non-px font sizes (not counted above; some clamp()/rem values can fall below 17px, e.g. clamp(.58rem,2.6vw,.75rem) and .72rem): `clamp(1.18rem,6vw,1.75rem)`×1, `clamp(.76rem,3.4vw,1rem)`×1, `clamp(.58rem,2.6vw,.75rem)`×1, `clamp(.88rem,4vw,1.1rem)`×1, `clamp(.84rem,3.6vw,1rem)`×1, `clamp(1.05rem,5.5vw,1.35rem)`×1, `.72rem`×1, `clamp(25px,3.6vw,34px)`×2, `clamp(24px, 2.8vw, 32px)`×2, `clamp(24px, 6.4vw, 32px)`×1, `clamp(24px,3.6vw,34px)`×1, `calc(var(--s) * .50)`×4, `calc(var(--s) * .54)`×7, `calc(var(--s) * .68)`×2, `var(--eb-fs)`×2, `calc(var(--eb-orb)*.52)`×1, `calc(var(--s) * .58)`×1
- These are counts of declarations in the source. Computed sizes on screen are unproven without rendering.

## Timing, homepage (3 samples, box egress path)

- sample 1 dns=0.000535 connect=0.000632 tls=0.037013 ttfb=0.101206 total=0.111663 size=1012047 status=200
- sample 2 dns=0.000679 connect=0.000799 tls=0.022087 ttfb=0.085637 total=0.093472 size=1012047 status=200
- sample 3 dns=0.000790 connect=0.000892 tls=0.024970 ttfb=0.083318 total=0.094615 size=1012047 status=200

## Gates (Ultimate 100)

| # | gate | result | reason / evidence |
|---|---|---|---|
| 1 | every button lands where its name promises | unrated (down) | Needs a rendered click walk; served bytes cannot show where a button lands. Homepage HTML has 170 <button> elements and 12 <a> elements; no clicks were performed. (raw/body_https___nayanet.app_.html) |
| 2 | no dead taps | unrated (down) | Needs a rendered click walk; not provable from served bytes. (none) |
| 3 | every pop-up has visible exit | unrated (down) | Needs a rendered walk. Byte observation only: homepage has 5 elements with role="dialog"; 4 contain a close-like control in markup (aria-label Close / × / 'Close ◆'), while #fpRemoveModal ('Remove this account?') markup shows only 'Keep it' and 'Yes, remove it' buttons, no close control found in its markup. Whether it can be exited another way (Esc, backdrop) is unproven. (raw/body_https___nayanet.app_.html) |
| 21 | every part harvested from a named source | unrated (down) | No receipt defines a source register to check parts against. Served CSS comments do name some sources (e.g. 'D5 ORB CSS — verbatim from NayaNET-Element-Family-Locked-20261129-N-Numbers-D5.html (sha 57dbab31…)'), but comments are not proof that every part was harvested from a named source. (raw/body_https___nayanet.app_.html (CSS comments)) |
| 22 | the Official N is the only N | unrated (down) | No receipt defines which N is the Official N. Served HTML has 3 standalone text 'N' nodes (class eb-centre, class n-letter, class deal-seal-mark) plus logo images (/agmt-logo.jpg alt="NayaNET" x274, /media/deck-logo.jpg x9) and /naya-emblem-cut.png x4; whether these are one Official N cannot be judged without rendering and a definition. (raw/body_https___nayanet.app_.html) |
| 54 | no gray text | down | Served homepage CSS declares gray text colors: '.ib-state, #fpLegal .ib-state{ ... color: #706a77; font-size: 11px', '...-meta{ ... color: #817a89; font-size: 11px', '.input::placeholder{ color:#aab3c2; }'. Each appears once (hex), rgb() equivalents 0 times. Whether the rules apply to visible text on screen is unproven without rendering, but the declarations are in the served bytes, so a 10 cannot be given. (raw/frontdoor_measures.json) |
| 73 | nothing is faked | unrated (down) | Cannot be proven from served bytes. Observation: the phrase '99%' appears 15 times in the homepage bytes; 4 are visible-copy claims ('99% of people failing/fail'), the rest are CSS gradient stops or image-position values. No source for the 99% claim is in the served bytes. (raw/frontdoor_measures.json) |
| 74 | every number traces to a real read | unrated (down) | The '99% of people fail' copy has no cited source in the served bytes; tracing every number on the page to a real read is not provable here. (raw/frontdoor_measures.json) |
| 83 | mail is never read | unrated (down) | Process gate about behaviour, not provable from site bytes. This run checked https://mail.nayanet.app/ with curl -I only; only response headers were saved (raw/doors/mail_nayanet_app_.hdr), no body saved or read, and no mailbox was accessed. That is a record of this run, not a 10 receipt. (raw/doors/mail_nayanet_app_.hdr) |
| 84 | no protected gate touched without Shawn's hand | unrated (down) | Process gate; not provable from site bytes. This run was read-only GETs/HEADs of public URLs: no logins, forms, writes, payments, or promotion. (none) |

## What is still unknown

- Where each button lands, whether any tap is dead, and whether every pop-up can be exited on screen. These need a rendered click walk.
- Gates 21 and 22: no receipt defines the source register or which N is the Official N.
- Whether TLS 1.0/1.1 are refused by the server.
- The body of mail.nayanet.app was deliberately not read, so its content is unknown.
- Computed (rendered) font sizes and colours.
- Whether http→https behaves the same for visitors outside this box. The direct-to-Cloudflare check says no redirect.

## Verdict

No new total score is computed, because not every piece is receipted and no gate has a receipt that proves a 10. Prior standing (from the workstream note, not re-measured): 35.9/100, 10 of 10 gates down, GOES BACK. This receipt: 10 of 10 gates down (gate 54 down on served-byte evidence; the other 9 unrated, which counts as down). **GOES BACK.**

## Broken or notable

- Plain HTTP serves the site with 200 and does not redirect to HTTPS (checked directly at the Cloudflare IP). www is not redirected to the apex.
- No HSTS, CSP, X-Frame-Options, X-Content-Type-Options, Referrer-Policy or Permissions-Policy on any saved response.
- The og:image / twitter:image URL https://nayanet.app/images/intel-today-cover.png returns homepage HTML, not an image.
- /favicon.ico, /.well-known/security.txt and /security.txt return homepage HTML with 200. The homepage has no icon or manifest link.
- Unknown paths 302 to /personal instead of returning 404. /facebookalternative returns a real 404 whose link goes to nayanet.live.
- The sitemap lists /s/sn2696, which returns 404.
- 13 of the 14 key paths 302 to /personal, the same as an unknown path. /wisdomtest does the same.
- Gray text colours #706a77, #817a89 and #aab3c2 are each declared once, and 89 px font-size declarations are below 17px (minimum 11px).
