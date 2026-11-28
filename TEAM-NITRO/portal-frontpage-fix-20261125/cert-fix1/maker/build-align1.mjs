// WALKTHROUGH ALIGNMENT round (2026-11-28, Shawn's order ~14:04 MST).
// Base: CERT-FIX1 bytes, re-verified staged by the coordinator ~14:07 MST:
//   portal.html 13,888,330 B sha afaffe6b... / identity.html 304,725 B
//   sha 73d427b8... / agreement-certfix1.html 22,937,936 B sha 4ea96b34...
// Branch portal-frontpage-fix-20261125-r6. Staged only, nothing live.
//
// P1 — THE LINK BUG (portal): the name-entry submit handler AND the
//   "This is me" click both sent the citizen to the LIVE old certificate
//   (https://nayanet.app/identity.html) while a stale comment claimed the
//   staging path was relative /identity.html. Both go relative, same host.
// P2 — THE FLOW (portal + cert): the portal's built-in 15-question walk
//   and the cert's same-host /?walk=1 handoff are superseded. The real
//   walkthrough is the official one on its own staging host, so the portal
//   redirects ?walk=1 there (name + alias kept) and the cert hands off
//   there directly. The old walk code stays in the portal file, untouched,
//   as the record — it simply never presents again. The walk hands off to
//   the real Hub (nayanet.app/hub), unchanged.
// 4a — AGREEMENT end slide: the D5c growth pushed the Back/Forward bar
//   below the fold on desktop. On the last slide only, the bar sticks to
//   the viewport bottom while the end slide scrolls.
// 4b — AGREEMENT end-slide exit: goToPortal() sailed to the LIVE portal
//   through a black "Welcome home" hold with no way out — the stuck screen
//   the captain saw. It now goes to this same staging host's portal root,
//   the hold is tappable to go now, and a 5s re-assign covers a swallowed
//   navigation. The hold can no longer strand the citizen.
// 4c — AGREEMENT first slide: show() reset the panel scroll but never the
//   window scroll, so the first slide landed wherever the tall cover had
//   been scrolled to — a different spot every time. Every screen switch
//   now lands at the top.
// 4d — "Read the full agreement" ⓘ button: the phrase occurs ZERO times
//   in any staged file (portal, cert, agreement, walkthrough bundle —
//   except as a deck-end button LABEL in the walkthrough bundle, whose
//   button navigates and is not the deed ⓘ). The staged deed's info
//   button is the circle-N, and it IS wired (fpCircleN -> agreement).
//   The dead ⓘ lives on the LIVE old entrance only: NOT present in
//   staged bytes, nothing to fix here, named not buried.
// 4e — walkthrough finish screen: the two runs the captain saw are the
//   OLD portal walk's end screen (bare black, six buttons: World /
//   Pricing / Hub / Dash / Business / Space) versus its "See my world"
//   landing (/world/<alias> on walkthrough-15 staging, not the Hub).
//   Retiring the old walk (P2) retires both. The official walkthrough's
//   finish is deterministic (hired message + grid + affiliate note in the
//   end phone; See my world -> pricing sheet -> Hub) and its bytes are
//   NOT touched by this round — the fix8 PASS 9.5 stands.
// Walkthrough branch: NO byte change in this round (see 4d/4e notes).
//   One named variance carried: its deck-end nextBtn2 still reads
//   "Read the full agreement ◆" where this portal reads "The agreement ◆".
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = new URL('./', import.meta.url).pathname;
const count = (h, sub) => h.split(sub).length - 1;
const assert = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) process.exitCode = 1; };
const rep = (h, oldS, newS, n, label) => {
  const c = h.split(oldS).length - 1;
  if (c !== n) throw new Error(label + ': expected ' + n + ' occurrence(s), found ' + c + ' :: ' + oldS.slice(0, 90));
  return h.split(oldS).join(newS);
};
const WALK_HOST = 'https://official-walkthrough-staging.nayapower.workers.dev';

// ================= PORTAL =================
let po = readFileSync(LANE + 'portal.html', 'utf8');
if (sha(Buffer.from(po)) !== 'afaffe6bdbab33acd92d30802750a76779f2a82edf10a5098c441300bc57faad')
  throw new Error('portal base sha mismatch');
// --- P1a: name-entry submit -> relative certificate. ---
po = rep(po, `    window.location.href='https://nayanet.app/identity.html'+(v?'?name='+encodeURIComponent(v):'');`,
  `    window.location.href='/identity.html'+(v?'?name='+encodeURIComponent(v):'');`, 1, 'P1a-submit');
// --- P1b: "This is me" click -> relative certificate. ---
po = rep(po, `  if(_tim){ _tim.addEventListener('click',function(){ window.location.href='https://nayanet.app/identity.html'; }); }`,
  `  if(_tim){ _tim.addEventListener('click',function(){ window.location.href='/identity.html'; }); }`, 1, 'P1b-thisisme');
// --- P1c: the stale comment claimed relative while the code went live. ---
po = rep(po, `/* STAGING WIRING (walk-entry-identity-fix 2026-11-12): the live file
   carries no submit handler — on staging, Enter carries the typed name
   to the staging certificate (/identity.html?name=...). Relative path
   only; no live URL. */`,
  `/* STAGING WIRING (walk-entry-identity-fix 2026-11-12; ALIGN1 2026-11-28):
   the live file carries no submit handler — on staging, Enter carries
   the typed name to the staging certificate (/identity.html?name=...).
   Relative path only; no live URL. The alignment round found BOTH
   handlers still pointing at the LIVE certificate and fixed them. */`, 1, 'P1c-comment');
// --- P2: ?walk=1 never serves the old 15-question walk again. ---
po = rep(po, `  if (params.get('walk') !== '1') return; /* the walk presents only on entry */`,
  `  if (params.get('walk') !== '1') return; /* the walk presents only on entry */
  /* WALKTHROUGH ALIGNMENT (2026-11-28): the 15-question walk below is
     superseded — the real walkthrough is the official one on its own
     staging host. Never serve the old walk from this portal again: hand
     the citizen straight to it, keeping name + alias. The old walk code
     stays in this file, untouched, as the record. */
  (function(){ var u = '${WALK_HOST}/?walk=1'; var n = params.get('name'); var a = params.get('alias'); if (n) u += '&name=' + encodeURIComponent(n); if (a) u += '&alias=' + encodeURIComponent(a); window.location.replace(u); })();
  return; /* the old walk below never presents; the official walkthrough has the citizen now */`, 1, 'P2-redirect');
assert('P1: zero live identity URLs in portal', count(po, 'https://nayanet.app/identity.html') === 0);
assert('P1: relative /identity.html in both handlers', po.includes("window.location.href='/identity.html'+(v?'?name='+encodeURIComponent(v):'');") && po.includes("window.location.href='/identity.html';"));
assert('P2: ?walk=1 redirects to the official walkthrough host', po.includes(WALK_HOST + '/?walk=1') && po.includes('window.location.replace(u)'));
assert('P2: old 15-question walk code preserved verbatim (motto still there)', count(po, 'What is your motto?') === 1);
assert('KEEP: portal agreement entries untouched (4 live agreement navigations)', (po.match(/window\.location\.href='https:\/\/nayanet\.app\/agreement'/g) || []).length === 4);
assert('KEEP: portal Hub jump untouched (live Hub is the real Hub)', po.includes("window.location.href = 'https://nayanet.app/hub'"));
assert('KEEP: deed circle-N wired (fpCircleN -> agreement)', po.includes("circleN.addEventListener('click', function () { window.location.href = 'https://nayanet.app/agreement'; })"));
{
  const blocks = [...po.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  let bad = [];
  blocks.forEach((code, i) => { try { new vm.Script(code); } catch (e) { bad.push(i + ': ' + e.message); } });
  assert('all ' + blocks.length + ' portal inline scripts compile (vm.Script)', bad.length === 0);
  if (bad.length) console.log('  COMPILE FAILURES: ' + bad.join(' | '));
}
const poOut = Buffer.from(po, 'utf8');
writeFileSync(LANE + 'portal.html', poOut);
console.log('portal.html', poOut.length, 'B sha256', sha(poOut), '(base was 13888330 B)');

// ================= IDENTITY =================
let id = readFileSync(LANE + 'identity.html', 'utf8');
if (sha(Buffer.from(id)) !== '73d427b8e73be536bd826a0061ee03908e759cd048916fa47cf4986dc01939b3')
  throw new Error('identity base sha mismatch');
// --- P2: the cert hands the citizen to the OFFICIAL walkthrough host. ---
id = rep(id, `    var WALKTHROUGH_URL = '/?walk=1';   /* WHOLE-SYSTEM CONNECTION 2026-11-24 (item 69): the portal walk — identity hands off here, the walk hands off to the Hub. /welcome is dead; the certificate lives on nayanet.app, never a workers.dev address. */`,
  `    var WALKTHROUGH_URL = '${WALK_HOST}/?walk=1';   /* WALKTHROUGH ALIGNMENT 2026-11-28: the official walkthrough lives on its own staging host — the portal's built-in 15-question walk is superseded and never serves again. The handoff carries ?name=...&alias=... (the ONLY identity that crosses the origin; localStorage does not cross hosts). The walk hands off to the Hub. */`, 1, 'P2-walkurl');
id = rep(id, `    /* The walkthrough lives on the portal (/?walk=1) on this same origin,
       so the Smart Identity in localStorage carries over — the query
       handoff is belt and suspenders for the walk's own ingest. */`,
  `    /* WALKTHROUGH ALIGNMENT 2026-11-28: the walkthrough lives on its own
       staging host, so localStorage does NOT carry over — the ?name=...&
       alias=... query handoff is the whole handoff, not belt and
       suspenders. walkthroughEntryUrl appends both, every time. */`, 1, 'P2-walkcomment');
// --- P2: the taken-alias "This is me" hard-coded same-host walk. ---
id = rep(id, `            window.location.href = '/?walk=1&name=' + encodeURIComponent(_nm)`,
  `            window.location.href = '${WALK_HOST}/?walk=1&name=' + encodeURIComponent(_nm)`, 1, 'P2-thisisme');
id = rep(id, `             and This-is-me sets the device-local walk identity and
             opens the portal walk. */`,
  `             and This-is-me sets the device-local walk identity and
             opens the official walkthrough. */`, 1, 'P2-thisisme-comment');
assert('P2: cert WALKTHROUGH_URL is the official walkthrough host', id.includes(`var WALKTHROUGH_URL = '${WALK_HOST}/?walk=1';`));
assert('P2: no same-host /?walk=1 handoff left in cert', count(id, "'/?walk=1") === 0 && !id.includes("href = '/?walk=1"));
assert('P2: walkthroughEntryUrl still appends name + alias', id.includes('walkthroughEntryUrl') && id.includes("'name=' + encodeURIComponent(name)") && id.includes("'&alias=' + encodeURIComponent(alias)"));
assert('KEEP: HUB_APP_URL untouched (live Hub is the real Hub)', id.includes("var HUB_APP_URL = 'https://nayanet.app/hub';"));
assert('KEEP: certificate standard intact', id.includes('Certificate of the Collective Agreement') && id.includes('Secure Smart Mail ID') && id.includes('>ENTER<') && id.includes('NayaNET Private Network'));
assert('KEEP: live-date block intact', id.includes('id="certLiveDate"') && id.includes('paintLiveDate()'));
{
  const blocks = [...id.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  let bad = [];
  blocks.forEach((code, i) => { try { new vm.Script(code); } catch (e) { bad.push(i + ': ' + e.message); } });
  assert('all ' + blocks.length + ' identity inline scripts compile (vm.Script)', bad.length === 0);
  if (bad.length) console.log('  COMPILE FAILURES: ' + bad.join(' | '));
}
const idOut = Buffer.from(id, 'utf8');
writeFileSync(LANE + 'identity.html', idOut);
console.log('identity.html', idOut.length, 'B sha256', sha(idOut), '(base was 304725 B)');

// ================= AGREEMENT =================
let ag = readFileSync(LANE + 'agreement-certfix1.html', 'utf8');
if (sha(Buffer.from(ag)) !== '4ea96b340f8f3a0071f0febd8eaa3c3f50105f1cd0791ec2088844230f3ab959')
  throw new Error('agreement base sha mismatch');
// --- 4a: the end-slide Back/Forward bar sticks to the viewport bottom. ---
ag = rep(ag, `  #screen-slide.is-end .panel-body::before{display:none}`,
  `  #screen-slide.is-end .panel-body::before{display:none}
  /* WALKTHROUGH ALIGNMENT (4a) — END-SLIDE NAV: the D5c growth makes the
     stage taller than the viewport on the last slide, so the Back/Forward
     bar sat below the fold on desktop. On the last slide only, the bar
     sticks to the viewport bottom while the end slide scrolls — same
     buttons, same place in the flow, always reachable. */
  #screen-slide.is-end .floatnav{position:sticky;bottom:0;background:linear-gradient(180deg,#060b18,#02030a);box-shadow:0 -12px 30px rgba(0,0,0,.65)}`, 1, '4a-sticky-nav');
// --- 4c: every screen switch lands at the top of the window. ---
ag = rep(ag, `function show(name){
  for (var k in screens) screens[k].classList.toggle('active', k === name);`,
  `function show(name){
  for (var k in screens) screens[k].classList.toggle('active', k === name);
  /* WALKTHROUGH ALIGNMENT (4c) — every screen switch lands at the top:
     the cover is tall, so arriving from a scrolled cover left the first
     slide landing wherever the cover had been scrolled to — a different
     spot every time. The panel scroll was already reset; the window was
     not. */
  try { window.scrollTo(0, 0); } catch (e) {}`, 1, '4c-scrolltop');
// --- 4b: the end-slide exit goes to THIS staging host, and cannot strand. ---
ag = rep(ag, `  var hold = document.createElement('div');
  hold.id = 'fpNHold';
  hold.style.cssText = 'position:fixed;inset:0;z-index:9999;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;background:#02030a';
  hold.innerHTML = '<img src="' + EMBED.ball + '" alt="Naya" style="width:180px;height:180px" /><p style="color:#fff;font-size:19px;font-weight:800;margin:0">Welcome home.</p>';
  document.body.appendChild(hold);
  setTimeout(function(){ window.location.href = 'https://nayanet.app/?from=agreement#userName'; }, 2000);`,
  `  var hold = document.createElement('div');
  hold.id = 'fpNHold';
  hold.style.cssText = 'position:fixed;inset:0;z-index:9999;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:18px;background:#02030a;cursor:pointer';
  hold.innerHTML = '<img src="' + EMBED.ball + '" alt="Naya" style="width:180px;height:180px" /><p style="color:#fff;font-size:19px;font-weight:800;margin:0">Welcome home.</p>';
  document.body.appendChild(hold);
  /* WALKTHROUGH ALIGNMENT (4b) — the hold used to sail to the LIVE portal:
     the black "Welcome home" screen with just the red N that never went
     anywhere. It now goes to this same staging host's portal root, the
     hold itself is tappable to go now, and a 5-second re-assign covers a
     swallowed navigation — the hold can no longer strand the citizen. */
  var goHome = function(){ window.location.href = '/?from=agreement#userName'; };
  hold.addEventListener('click', goHome);
  setTimeout(goHome, 2000);
  setTimeout(goHome, 5000);`, 1, '4b-gohome');
assert('4a: sticky end-slide nav present, scoped to is-end only', ag.includes('#screen-slide.is-end .floatnav{position:sticky;bottom:0;'));
assert('4c: show() scrolls the window to top', ag.includes('try { window.scrollTo(0, 0); } catch (e) {}'));
assert('4b: goToPortal goes to the same-host portal root', ag.includes("window.location.href = '/?from=agreement#userName';") && count(ag, 'https://nayanet.app/?from=agreement') === 0);
assert('4b: hold is tappable + has a 5s re-assign safety', ag.includes("hold.addEventListener('click', goHome);") && ag.includes('setTimeout(goHome, 5000);'));
assert('KEEP: D5c is-end rules intact', ag.includes('.stage.slide-end{height:auto}') && ag.includes("sec.classList.toggle('is-end', last)"));
assert('KEEP: agreement deed verbatim', ag.includes('By entering your name, you make it official'));
assert('4d: "Read the full agreement" occurs 0 times in the agreement file', count(ag, 'Read the full agreement') === 0);
{
  const blocks = [...ag.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  let bad = [];
  blocks.forEach((code, i) => { try { new vm.Script(code); } catch (e) { bad.push(i + ': ' + e.message); } });
  assert('all ' + blocks.length + ' agreement inline scripts compile (vm.Script)', bad.length === 0);
  if (bad.length) console.log('  COMPILE FAILURES: ' + bad.join(' | '));
}
const agOut = Buffer.from(ag, 'utf8');
writeFileSync(LANE + 'agreement-certfix1.html', agOut);
console.log('agreement-certfix1.html', agOut.length, 'B sha256', sha(agOut), '(base was 22937936 B)');
console.log('BUILD DONE');
