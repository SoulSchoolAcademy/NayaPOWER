// Walkthrough-alignment FIX2 (Portal + Certificate lane) — maker build.
// Base: the CURRENT staged bytes (curl-fetched 2026-11-28, portal
// 3fbc641a... == FIX1, identity 846c41c9... == FIX1), NOT the R6f lane
// files and NOT the FIX1 lane files. Staged has not moved since FIX1.
//
// Defect 1 — "Jump back in" exits staging to LIVE (https://nayanet.app/hub).
//   Fix: Jump navigates to the STAGED Hub R23 candidate on the proof host,
//   carrying the identity in the query (?name=&alias=&cert=) AND writing
//   it to localStorage in the contract shape the Hub reads
//   (naya_walkthrough_identity = {name, alias, cert, answers:{}}). The
//   Hub R23 FIX1 script reads params first, then that stored key, and
//   seeds nayanet_smart_name / nayanet_smart_alias / nayanet_smart_cert.
//   Origins differ (portal worker vs proof host), so the query is what
//   actually crosses; the store is the belt for same-origin readers.
//   The walk-end "Your smart hub app" button (#fpWalkHub) rode the same
//   live URL — repointed through the same builder. A Jump for ANOTHER
//   identity on this device carries that identity's name+alias and NO
//   cert (its cert is not known here) — never the current identity's
//   cert under another name.
//
// Defect 7a — cert number does not travel. Nº 000932 appears only on the
//   certificate. Fix (certificate lane): walkthroughEntryUrl passes
//   &cert=<cert_no> whenever known (explicit arg, else the stored
//   nayanet_smart_cert), and the cert number is STORED to localStorage
//   (key nayanet_smart_cert, the Hub's own key name, six-digit display
//   form) the moment it is known — renderCertRegalia (own restore),
//   stampCertificate (claim, incl. its registry re-read fallback).
//   Also: the "This is me" path built a hardcoded walkthrough URL that
//   bypassed walkthroughEntryUrl (no &cert=, no pending route) — it now
//   routes through walkthroughEntryUrl. The claim-flow and re-entry call
//   sites pass the cert explicitly. The Walkthrough side already carries
//   &cert= when supplied. HUB_APP_URL is NOT repointed: it is dead config
//   in the staged bytes (hubEntryUrl is defined but never called; the
//   certificate has no Jump-to-Hub button — its only exits are the three
//   walkthroughEntryUrl call sites, now fixed).
//
// Defect 8 (Portal part) + Shawn's call 2026-11-28 ~15:47-15:48 — the
//   returning greeting must welcome back the NAME of the person.
//   Fix: the greeting fills from the stored real name, else the stored
//   alias — it can never be bare or blank while an identity is stored.
//   The face stays the elegant Marcellus the laws require (§2.1), gold
//   name — already on .returning-greet, proven rendering in the FIX2
//   renders (Marcellus loaded: true at 390x844 and desktop).
//
// NEW (Shawn's call, same day — OVERRIDES the FIX1 caption pass):
//   (a) The caption "The Collective Agreement — the red N" comes OFF
//       the Portal. The red N stays, the caption text goes. The visible
//       span + its CSS rule are removed; the button's aria-label keeps
//       the name for screen readers (invisible, not a caption).
//   (b) Buttons pushed off the page: the two bottom-corner N home links
//       (.ncorner) were cut at the viewport bottom — 4px off at 390x844,
//       10px off at 1280x800 — because they are vertically centered on
//       a footer shorter than the circle (44px circle in a ~40px footer
//       at phone, 56px in ~36px at desktop). Fix: the corners anchor to
//       the page bottom (bottom:8px) instead of centering on the footer,
//       so the whole circle sits on the page at every width; hover/active
//       transforms drop the -50% compensation. Nothing else moves.
//
// Identity: changed (7a). Portal: changed (1, 8, caption, corners).
// sw.js: byte-identical. /agreement (KV): untouched. Nothing live.
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
const sha = b => createHash('sha256').update(b).digest('hex');
const DIR = new URL('./', import.meta.url).pathname;

const HUB_R23 = 'https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fhub-unified-20261124%2Fr23%2Fhub-unified-R23-CANDIDATE.html&ref=hub-unified-20261124-r23&cb=5a1dfdec45ec66a704fe324b7d8a1ba8986304cd';

// ============================== PORTAL ==============================
const pBase = readFileSync(DIR + 'portal-base.html');
const pBaseSha = sha(pBase);
if (pBaseSha !== '3fbc641a2050c29c305d41e6eebc4d830201b9f8ef86fabb4e000272920d61b0')
  throw new Error('portal-base sha mismatch (staged bytes moved?): ' + pBaseSha);
let p = pBase.toString('utf8');
const pcount = (sub) => p.split(sub).length - 1;
const prep = (oldS, newS, n, label) => {
  const c = p.split(oldS).length - 1;
  if (c !== n) throw new Error(label + ': expected ' + n + ' occurrence(s), found ' + c + ' :: ' + oldS.slice(0, 90));
  p = p.split(oldS).join(newS);
};

// --- Defect 1. Jump back in -> staged Hub R23, carrying the identity. ---
prep(`/* PORTAL LOGIN MOBILE FIX 2026-11-24 (fix 2) — Jump back in lands on the
   ONE Hub (https://nayanet.app/hub), never Personal. Supersedes the
   whole-system connection round's fpJumpToPersonal (items 58/71, SN-2797),
   which sent the portal's returning-view Jump — and every other-identity
   Jump — to /personal?name=...&alias=...: the "lands on Personal instead
   of the main Hub" defect. One-hub model (voice 20:03–20:04): Personal is
   the feed within the Hub; there is no separate Personal page to land on.
   The Hub needs no name in the URL, so the Supabase name lookup — and its
   1.5s wait on a slow network — goes away with it: the Jump navigates at
   once, exactly like the certificate's Jump already does (identity
   HUB_APP_URL). The Supabase anon key leaves this file with it. */
function fpJumpToHub(){
  window.location.href = 'https://nayanet.app/hub';
}`,
`/* WALKTHROUGH ALIGNMENT 2026-11-28 (FIX2, defect 1) — Jump back in stays
   on STAGING: the staged Hub R23 candidate on the proof host, never the
   live Hub (the old https://nayanet.app/hub exit is gone). Supersedes
   the 2026-11-24 fix-2 comment above: the destination is the same
   one-Hub model, now the STAGED Hub. The identity rides in the query
   (?name=&alias=&cert=) — the Hub R23 script reads params first — and
   is also written to localStorage in the contract shape the Hub reads
   (naya_walkthrough_identity = {name, alias, cert, answers:{}}).
   Origins differ (portal worker vs proof host), so the query is what
   actually crosses; the store is the belt for same-origin readers.
   A Jump for ANOTHER identity carries that identity's name+alias and
   NO cert (its cert is not known here) — never the current identity's
   cert under another name. The Jump still navigates at once, no
   Supabase lookup, no wait. */
var STAGED_HUB_R23_URL = '${HUB_R23}';
function fpStagedHubUrl(name, alias, cert){
  var url = STAGED_HUB_R23_URL;
  if (name) url += '&name=' + encodeURIComponent(name);
  if (alias) url += '&alias=' + encodeURIComponent(alias);
  if (cert) url += '&cert=' + encodeURIComponent(cert);
  return url;
}
function fpJumpToHub(ident){
  var name=null, alias=null, cert=null;
  try{
    if (ident && ident.alias){ alias=ident.alias; name=ident.name||null; cert=ident.cert||null; }
    else {
      alias=localStorage.getItem('nayanet_smart_alias');
      name=localStorage.getItem('nayanet_smart_name');
      cert=localStorage.getItem('nayanet_smart_cert');
    }
  }catch(e){}
  try{
    localStorage.setItem('naya_walkthrough_identity', JSON.stringify({name:name||'', alias:alias||'', cert:cert||'', answers:{}}));
  }catch(e){}
  window.location.href = fpStagedHubUrl(name, alias, cert);
}`,
  1, 'D1-jump');

// --- Defect 1 (same leak, walk-end view): #fpWalkHub -> staged Hub R23. ---
prep(`  document.getElementById('fpWalkHub').addEventListener('click', function(){
    window.location.href = 'https://nayanet.app/hub';
  });`,
`  document.getElementById('fpWalkHub').addEventListener('click', function(){
    /* FIX2 (defect 1) — the walk-end Hub button rode the same live Hub
       URL as Jump back in; it goes to staged Hub R23 through the same
       builder, carrying the stored identity. */
    fpJumpToHub();
  });`,
  1, 'D1-walkhub');

// --- Defect 1 (other-identity Jump): carry that identity, no stale cert. ---
prep(`          try{ localStorage.setItem('nayanet_smart_alias', it.alias); localStorage.setItem('nayanet_smart_name', it.name||it.alias); }catch(e){}
          fpJumpToHub();`,
`          try{ localStorage.setItem('nayanet_smart_alias', it.alias); localStorage.setItem('nayanet_smart_name', it.name||it.alias); }catch(e){}
          /* FIX2 (defect 1) — this Jump carries THIS identity (name+alias)
             and no cert: its cert is not known here, and the current
             identity's cert must never ride under another name. */
          fpJumpToHub({alias: it.alias, name: it.name||it.alias});`,
  1, 'D1-others');

// --- NEW (a). Caption OFF the Portal (overrides the FIX1 D5c pass). ---
prep('</span></button><span class="fp-circle-n-label">The Collective Agreement — the red N</span></p>',
  '</span></button></p>',
  1, 'CAPTION-span');
prep('\n.fp-circle-n-label{display:block;margin-top:6px;color:#fff;font-size:17px;line-height:1.4;text-align:center}',
  '',
  1, 'CAPTION-css');

// --- Defect 8. Greeting always names the person (name, else alias). ---
prep(`  var _greet=document.getElementById('returningGreet');
  if(_greet && name){ _greet.textContent=''; _greet.appendChild(document.createTextNode('Welcome back, ')); var _nm=document.createElement('span'); _nm.className='returning-greet-name'; _nm.textContent=name; _greet.appendChild(_nm); _greet.appendChild(document.createTextNode('.')); _greet.hidden=false; }`,
`  var _greet=document.getElementById('returningGreet');
  /* FIX2 (defect 8) — the greeting ALWAYS names the person: the stored
     real name, else the stored alias (the person is still known by it).
     A bare or blank greeting never shows while an identity is stored.
     The face stays the elegant Marcellus the laws require (§2.1), gold
     name — already on .returning-greet, proven in the FIX2 renders. */
  var _who=name||alias;
  if(_greet && _who){ _greet.textContent=''; _greet.appendChild(document.createTextNode('Welcome back, ')); var _nm=document.createElement('span'); _nm.className='returning-greet-name'; _nm.textContent=_who; _greet.appendChild(_nm); _greet.appendChild(document.createTextNode('.')); _greet.hidden=false; }`,
  1, 'D8-greet');

// --- NEW (b). Corner N buttons fully on the page (bottom-anchored). ---
prep(`.ncorner{
  position:absolute;
  top:50%;
  transform:translateY(-50%);`,
`.ncorner{
  /* FIX2 (buttons pushed off) — the corners were vertically centered on
     a footer shorter than the circle (44px circle in a ~40px footer at
     phone, 56px in ~36px at desktop), so 4px (phone) / 10px (desktop)
     hung below the viewport. They anchor to the page bottom now
     (bottom:8px), whole on the page at every width; nothing else moves. */
  position:absolute;
  top:auto;
  bottom:8px;
  transform:none;`,
  1, 'CORNERS-anchor');
prep(`.ncorner:hover{transform:translateY(calc(-50% - 3px)) scale(1.08);}`,
  `.ncorner:hover{transform:translateY(-3px) scale(1.08);}`,
  1, 'CORNERS-hover');
prep(`.ncorner:active{transform:translateY(-50%) scale(.97);}`,
  `.ncorner:active{transform:scale(.97);}`,
  1, 'CORNERS-active');

// --- Portal assertions. ---
const passert = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) process.exitCode = 1; };
passert('base is the current staged portal (3fbc641a...)', pBaseSha.startsWith('3fbc641a'));
passert('D1: zero live-hub navigations left (nayanet.app/hub href)', pcount("window.location.href = 'https://nayanet.app/hub'") === 0 && pcount("window.location.href='https://nayanet.app/hub'") === 0);
passert('D1: staged Hub R23 URL present once + builder present', pcount(HUB_R23) === 1 && p.includes('function fpStagedHubUrl(name, alias, cert)'));
passert('D1: fpJumpToHub reads name/alias/cert + writes naya_walkthrough_identity', p.includes("localStorage.getItem('nayanet_smart_cert')") && p.includes("localStorage.setItem('naya_walkthrough_identity'"));
passert('D1: walk-end Hub button uses fpJumpToHub', p.includes("getElementById('fpWalkHub')") && !p.includes("fpWalkHub').addEventListener('click', function(){\n    window.location.href = 'https://nayanet.app/hub'"));
passert('D1: other-identity Jump passes its own identity', p.includes('fpJumpToHub({alias: it.alias, name: it.name||it.alias})'));
passert('CAPTION: visible caption span gone (0), aria-label kept (1)', pcount('class="fp-circle-n-label"') === 0 && pcount('The Collective Agreement — the red N') === 1);
passert('CAPTION: caption CSS rule gone', pcount('.fp-circle-n-label{') === 0);
passert('CAPTION: red N button + deed sentence intact', p.includes('id="fpCircleN"') && p.includes('id="fpDeedSentence"'));
passert('D8: greeting falls back to alias (_who=name||alias)', p.includes('var _who=name||alias;') && p.includes("_nm.textContent=_who;"));
passert('D8: Marcellus greeting CSS untouched', p.includes(".returning-greet{font-family:Marcellus,Georgia,serif;font-size:19px"));
passert('CORNERS: bottom-anchored (bottom:8px, no top:50% centering)', p.includes('bottom:8px;') && !p.includes('.ncorner{\n  position:absolute;\n  top:50%;'));
passert('CORNERS: hover/active transforms drop the -50%', p.includes('.ncorner:hover{transform:translateY(-3px) scale(1.08);}') && p.includes('.ncorner:active{transform:scale(.97);}'));
passert('kept: FIX1 D1 staged agreement (relative /agreement)', pcount("window.location.href='/agreement'") === 4 && pcount("window.location.href = '/agreement'") === 1);
passert('kept: FIX1 D5a deed never hidden', pcount('_deed.hidden=true') === 0);
passert('kept: FIX1 D5b phone move guard', p.includes('if (!stage || !portal || !content || !sentence) return;'));
passert('kept: returning view intact (form/view/jump/fresh)', p.includes("form.hidden=true; view.hidden=false;") && p.includes("document.body.classList.add('fp-returning');"));
passert('kept: CERT-FIX1 D5d + ALIGN1', p.includes('#fpStory.fp-last .fp-story-art{flex:0.7 1 0}') && p.includes('https://official-walkthrough-staging.nayapower.workers.dev/?walk=1'));
{
  const blocks = [...p.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  let bad = [];
  blocks.forEach((code, i) => { try { new vm.Script(code); } catch (e) { bad.push(i + ': ' + e.message); } });
  passert('all ' + blocks.length + ' portal inline scripts compile (vm.Script)', bad.length === 0);
  if (bad.length) console.log('  COMPILE FAILURES: ' + bad.join(' | '));
}
const pOut = Buffer.from(p, 'utf8');
writeFileSync(DIR + 'portal-fix2.html', pOut);
console.log('portal-fix2.html', pOut.length, 'B sha256', sha(pOut));
console.log('portal-base was', pBase.length, 'B; delta', pOut.length - pBase.length, 'B');

// ============================ CERTIFICATE ============================
const iBase = readFileSync(DIR + 'identity-base.html');
const iBaseSha = sha(iBase);
if (iBaseSha !== '846c41c980804b124c68725bb8dd593634f74ea00b6aee2643345f287e0ba743')
  throw new Error('identity-base sha mismatch (staged bytes moved?): ' + iBaseSha);
let s = iBase.toString('utf8');
const icount = (sub) => s.split(sub).length - 1;
const irep = (oldS, newS, n, label) => {
  const c = s.split(oldS).length - 1;
  if (c !== n) throw new Error(label + ': expected ' + n + ' occurrence(s), found ' + c + ' :: ' + oldS.slice(0, 90));
  s = s.split(oldS).join(newS);
};

// --- 7a. walkthroughEntryUrl carries &cert= (arg, else stored). ---
irep(`    function walkthroughEntryUrl(name, alias) {
      var url = WALKTHROUGH_URL;
      url += (url.indexOf('?') === -1 ? '?' : '&') +
        'name=' + encodeURIComponent(name) +
        '&alias=' + encodeURIComponent(alias);`,
`    /* FIX2 (defect 7a) — the cert number travels: &cert=<cert_no> rides
       with the walkthrough handoff whenever it is known (explicit arg,
       else the stored nayanet_smart_cert this device's certificate
       wrote), so the walkthrough can carry it on to the Hub. The
       walkthrough already carries &cert= when supplied. */
    function walkthroughEntryUrl(name, alias, cert) {
      var url = WALKTHROUGH_URL;
      url += (url.indexOf('?') === -1 ? '?' : '&') +
        'name=' + encodeURIComponent(name) +
        '&alias=' + encodeURIComponent(alias);
      try { if (!cert) cert = localStorage.getItem('nayanet_smart_cert'); } catch(e){}
      if (cert) url += '&cert=' + encodeURIComponent(cert);`,
  1, 'I7a-entryurl');

// --- 7a. storeCertNo helper (after formatCertNo). ---
irep(`    function formatCertNo(n) {
      if (n == null || n === '') return '';
      var s = String(n); while (s.length < 6) s = '0' + s; return s;
    }`,
`    function formatCertNo(n) {
      if (n == null || n === '') return '';
      var s = String(n); while (s.length < 6) s = '0' + s; return s;
    }
    /* FIX2 (defect 7a) — the cert number is stored on this device the
       moment it is known, in the Hub's own key name (nayanet_smart_cert,
       sibling of nayanet_smart_name / nayanet_smart_alias), in the
       certificate's canonical six-digit form (Nº 000932). The Portal
       Jump (same origin) reads it and appends &cert=; the walkthrough
       handoff reads it as the fallback above. Cross-origin note: the
       Hub lives on another host, so localStorage never carries there —
       the &cert= query param is what crosses. */
    function storeCertNo(n) {
      try {
        if (n == null || n === '') return;
        var s = String(n); while (s.length < 6) s = '0' + s;
        localStorage.setItem('nayanet_smart_cert', s);
      } catch(e){}
    }`,
  1, 'I7a-storefn');

// --- 7a. Store on own-restore (renderCertRegalia). ---
irep(`        if (state === 'own' && certRegalia && certRegalia.createdAt) {
          if (noEl) noEl.textContent = formatCertNo(certRegalia.certNo);`,
`        if (state === 'own' && certRegalia && certRegalia.createdAt) {
          if (certRegalia.certNo != null) storeCertNo(certRegalia.certNo);
          if (noEl) noEl.textContent = formatCertNo(certRegalia.certNo);`,
  1, 'I7a-regalia');

// --- 7a. Store on claim stamp (direct + registry re-read fallback). ---
irep(`        paintNo(certNo);
        if (wrap) wrap.hidden = false;`,
`        paintNo(certNo);
        if (certNo != null) storeCertNo(certNo);
        if (wrap) wrap.hidden = false;`,
  1, 'I7a-stamp');
irep(`              .then(function(rows){ if (rows && rows.length) { paintNo(rows[0].cert_no); if (cd && rows[0].created_at) cd.textContent = 'Certified · ' + formatCertStamp(rows[0].created_at); } })`,
`              .then(function(rows){ if (rows && rows.length) { paintNo(rows[0].cert_no); storeCertNo(rows[0].cert_no); if (cd && rows[0].created_at) cd.textContent = 'Certified · ' + formatCertStamp(rows[0].created_at); } })`,
  1, 'I7a-stampfetch');

// --- 7a. "This is me" hardcoded URL -> walkthroughEntryUrl (carries cert). ---
irep(`            window.location.href = 'https://official-walkthrough-staging.nayapower.workers.dev/?walk=1&name=' + encodeURIComponent(_nm)
              + '&alias=' + encodeURIComponent(finalAlias);`,
`            /* FIX2 (defect 7a) — this built a hardcoded walkthrough URL
               that bypassed walkthroughEntryUrl, so no &cert= and no
               pending route rode with it. It routes through the helper
               now: same destination, cert + route carried. */
            window.location.href = walkthroughEntryUrl(_nm, finalAlias);`,
  1, 'I7a-thisisme');

// --- 7a. Claim-flow + re-entry call sites pass the cert explicitly. ---
irep(`        setTimeout(function(){ window.location.href = walkthroughEntryUrl(rawName || prettyName(finalAlias), finalAlias); }, 800);`,
`        setTimeout(function(){ window.location.href = walkthroughEntryUrl(rawName || prettyName(finalAlias), finalAlias, (result && result.certNo) || null); }, 800);`,
  1, 'I7a-claimsite');
irep(`          window.location.href = walkthroughEntryUrl(rawName || prettyName(savedAlias), savedAlias);`,
`          window.location.href = walkthroughEntryUrl(rawName || prettyName(savedAlias), savedAlias, (certRegalia && certRegalia.certNo) || null);`,
  1, 'I7a-reentrysite');

// --- Certificate assertions. ---
const iassert = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) process.exitCode = 1; };
iassert('base is the current staged identity (846c41c9...)', iBaseSha.startsWith('846c41c9'));
iassert('7a: walkthroughEntryUrl takes cert + appends &cert=', s.includes('function walkthroughEntryUrl(name, alias, cert)') && s.includes("if (cert) url += '&cert=' + encodeURIComponent(cert);"));
iassert('7a: walkthroughEntryUrl falls back to stored nayanet_smart_cert', s.includes("if (!cert) cert = localStorage.getItem('nayanet_smart_cert');"));
iassert('7a: storeCertNo writes nayanet_smart_cert (six-digit form)', s.includes("localStorage.setItem('nayanet_smart_cert', s);"));
iassert('7a: stored on own-restore + claim stamp + stamp re-read (3 calls)', icount('storeCertNo(') === 4); // 1 def + 3 calls
iassert('7a: hardcoded This-is-me walkthrough URL gone', icount("?walk=1&name=' + encodeURIComponent(_nm)") === 0 && s.includes('window.location.href = walkthroughEntryUrl(_nm, finalAlias);'));
iassert('7a: claim + re-entry sites pass cert explicitly', s.includes("walkthroughEntryUrl(rawName || prettyName(finalAlias), finalAlias, (result && result.certNo) || null)") && s.includes('walkthroughEntryUrl(rawName || prettyName(savedAlias), savedAlias, (certRegalia && certRegalia.certNo) || null)'));
iassert('7a: no walkthroughEntryUrl call site left without cert', icount('walkthroughEntryUrl(') === 4); // 1 def + 3 calls (re-entry, this-is-me, claim)
iassert('kept: live date/time digit tiles (CERT-FIX1 D3)', s.includes('cert-live-date') && s.includes("formatCertStamp"));
iassert('kept: no Jump back in / INSTALL APP on the certificate', !s.includes('Jump back in') && !s.includes('INSTALL APP'));
iassert('kept: HUB_APP_URL dead config untouched (not repointed, never called)', s.includes("var HUB_APP_URL = 'https://nayanet.app/hub';") && icount('hubEntryUrl(') === 1);
{
  const blocks = [...s.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  let bad = [];
  blocks.forEach((code, i) => { try { new vm.Script(code); } catch (e) { bad.push(i + ': ' + e.message); } });
  iassert('all ' + blocks.length + ' certificate inline scripts compile (vm.Script)', bad.length === 0);
  if (bad.length) console.log('  COMPILE FAILURES: ' + bad.join(' | '));
}
const iOut = Buffer.from(s, 'utf8');
writeFileSync(DIR + 'identity-fix2.html', iOut);
console.log('identity-fix2.html', iOut.length, 'B sha256', sha(iOut));
console.log('identity-base was', iBase.length, 'B; delta', iOut.length - iBase.length, 'B');
