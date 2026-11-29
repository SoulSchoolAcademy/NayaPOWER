// Patch build-official.mjs for FIX9 (walkthrough end-screen fix, 2026-11-29).
// Run once: node patch-build-fix9.mjs — every replacement is checked
// exactly-once; a miss throws and writes nothing.
import {readFileSync, writeFileSync} from 'node:fs';
const P = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/build-official.mjs';
let b = readFileSync(P, 'utf8');
function rep(name, from, to) {
  const n = b.split(from).length - 1;
  if (n !== 1) throw new Error('PATCH ' + name + ': expected 1 occurrence, found ' + n);
  b = b.replace(from, to);
  console.log('patched', name);
}
function repAssert(name, labelPrefix, newAssert) {
  const start = b.indexOf("assert('" + labelPrefix);
  if (start < 0) throw new Error('ASSERT ' + name + ': label not found: ' + labelPrefix);
  const end = b.indexOf(');', start);
  if (end < 0) throw new Error('ASSERT ' + name + ': unterminated');
  b = b.slice(0, start) + newAssert + b.slice(end + 2);
  console.log('assert', name);
}

// ---- FIX9 once() patches, inserted after the fix4-complete-reset line ----
const anchor = "once('fix4-complete-reset',";
const ai = b.indexOf(anchor);
if (ai < 0) throw new Error('anchor fix4-complete-reset not found');
const aEnd = b.indexOf('\n', ai);
if (aEnd < 0) throw new Error('anchor line unterminated');
const fix9Block = `
// FIX9 (walkthrough end-screen fix, 2026-11-29) — TWO BUTTONS ONLY +
// SELF-CERTIFY + RETRY. Smart hub / Dashboard / Info are gone from the
// end screen (settled: "See my world" + "Choose plan" only); their v1
// listeners are neutralised below so nothing throws on load. D2: an
// alias with no Supabase row 404s complete() — complete() now certifies
// server-side first (the certificate page's own claim) and retries once.
once('fix9-hub-listener-gone', \`  document.getElementById('fpWalkHub').addEventListener('click', function(){
    /* FIX1 (alignment 2026-11-28) — 'Smart hub' goes to the STAGED Hub R23, carrying the claimed identity — never the live Hub. */
    if (window.nayaGoHub) window.nayaGoHub();
    else window.nayaHubFallback();
  });\`, \`  /* FIX9 (2026-11-29) — 'Smart hub' is GONE: the two-button end screen carries "See my world" + "Choose plan" only. No listener, no navigation. */\`);
once('fix9-dash-listener-gone', \`  document.getElementById('fpWalkDash').addEventListener('click', function(){
    /* FIX2 (alignment 2026-11-28) — 'Dashboard' goes to the STAGED Dashboard rebuild, never live nayanet.app/dashboard. */
    window.location.href = 'https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fdashboard-rebuild-20261128%2Fdashboard-rebuild.html&ref=dashboard-rebuild-20261128&cb=640bcb280151aa1bd2acfb75677b752697e8f4a0c6820d5308b99a449c80bcf7';
  });\`, \`  /* FIX9 (2026-11-29) — 'Dashboard' is GONE: the two-button end screen carries "See my world" + "Choose plan" only. No listener, no navigation. */\`);
once('fix9-certify-helper', \`    function vaultKey(){ try { return localStorage.getItem('nayanet_vault_key') || ''; } catch(e){ return ''; } }\`, \`    function vaultKey(){ try { return localStorage.getItem('nayanet_vault_key') || ''; } catch(e){ return ''; } }
    /* FIX9 — self-certify, then retry complete() once. Same claim as the
       certificate page (same table, same device-key mint, same 409
       discipline: a row owned by another device is NEVER overwritten).
       The anon key is read at runtime from this origin's /identity.html,
       which already serves it — it is not baked into this build. */
    function certifyAlias(){
      var key = vaultKey();
      if (!key) { key = 'nayanet_key_' + Math.random().toString(36).substring(2, 15); try { localStorage.setItem('nayanet_vault_key', key); } catch(e){} }
      function withKey(k){
        var sb = 'https://dahisasgpfvziswqvmvm.supabase.co/rest/v1/nayanet_identities';
        var hh = {'apikey': k, 'Authorization': 'Bearer ' + k, 'Content-Type': 'application/json'};
        return fetch(sb, {method: 'POST', headers: Object.assign({}, hh, {'Prefer': 'return=representation'}), body: JSON.stringify({alias: S.alias, name: pname, device_key: key})}).then(function(res){
          if (res.status === 200 || res.status === 201) return true;
          if (res.status !== 409) return false;
          return fetch(sb + '?alias=eq.' + encodeURIComponent(S.alias) + '&select=device_key', {headers: hh, cache: 'no-store'}).then(function(r2){ return r2.ok ? r2.json() : null; }).then(function(rows){ return !!(rows && rows.length && rows[0].device_key === key); }).catch(function(){ return false; });
        }).catch(function(){ return false; });
      }
      return fetch('/identity.html', {cache: 'no-store'}).then(function(r){ return r.ok ? r.text() : ''; }).then(function(t){
        var ki = t.indexOf('SB_ANON_KEY');
        if (ki < 0) return false;
        var eq = t.indexOf('=', ki);
        if (eq < 0) return false;
        var q1 = -1, qc = '';
        for (var i = eq + 1; i < eq + 40 && i < t.length; i++) { if (t[i] === "'" || t[i] === '"') { q1 = i; qc = t[i]; break; } }
        if (q1 < 0) return false;
        var q2 = t.indexOf(qc, q1 + 1);
        if (q2 <= q1) return false;
        return withKey(t.slice(q1 + 1, q2));
      }).catch(function(){ return false; });
    }\`);
once('fix9-postcomplete-fn', \`      var post = fetch('https://naya-walkthrough-15-staging.nayapower.workers.dev/api/welcome/complete'\`, \`      var __certTried = false;
      function postComplete(){ return fetch('https://naya-walkthrough-15-staging.nayapower.workers.dev/api/welcome/complete'\`);
once('fix9-certify-retry', \`        .then(function(r){ return r.ok ? r.json().then(function(d){ return {failed:false, reveal:d}; }).catch(function(){ return {failed:false, reveal:null}; }) : {failed:true}; })\`, \`        .then(function(r){ if (r.ok) return r.json().then(function(d){ return {failed:false, reveal:d}; }).catch(function(){ return {failed:false, reveal:null}; }); if (r.status === 404 || r.status === 403) { __certTried = true; return certifyAlias().then(function(ok){ if (!ok) return {failed:true}; return postComplete(); }); } return {failed:true}; })\`);
once('fix9-postcomplete-close', \`        .catch(function(){ return {failed:true}; });
      Promise.race([post, timer]).then(function(out){ finish(out && out.failed ? 'failed' : 'ready'); });\`, \`        .catch(function(){ return {failed:true}; }); }
      var post = postComplete();
      Promise.race([post, timer]).then(function(out){ finish(out && out.failed ? 'failed' : 'ready'); });\`);
once('fix9-timer-25s', \`      var timer = new Promise(function(resolve){ setTimeout(function(){ resolve({failed:true}); }, 10000); });\`, \`      var timer = new Promise(function(resolve){ setTimeout(function(){ resolve({failed:true}); }, 25000); });\`);
`;
b = b.slice(0, aEnd + 1) + fix9Block + b.slice(aEnd + 1);
console.log('inserted FIX9 once() block');

// ---- Asserts ----
repAssert('fix9-end-grid', 'FIX5 end grid: World wide, Choose plan, then Smart Hub UNDER it, Dashboard, Personal only',
  `assert('FIX9 end grid: TWO BUTTONS ONLY — See my world + Choose plan, both full-width, orb beside the label; no Smart hub, no Dashboard, no Info, no Business, no Space', s.includes('.fp-walk-endgrid{display:grid;grid-template-columns:1fr 1fr;') && s.includes('See my world') && s.includes('Choose plan') && !s.includes('Smart hub &rarr;') && !s.includes('Dashboard &rarr;') && !s.includes('id="fpWalkHub"') && !s.includes('id="fpWalkDash"') && !s.includes('id="fpWalkInfoBtn"') && !s.includes('id="fpWalkEndGuide"') && !s.includes('id="fpWalkBiz"') && !s.includes('id="fpWalkSpace"') && s.indexOf('id="fpWalkWorld"') < s.indexOf('id="fpWalkPricing"') && (s.match(/fp-walk-endgrid-wide/g) || []).length >= 4);`);
repAssert('fix9-no-info', 'FIX5 end Info button + in-frame guide that explains it all',
  `assert('FIX9 no end Info button or guide: the hired message lives in the ready line, not behind Info', !s.includes('id="fpWalkInfoBtn"') && !s.includes('id="fpWalkEndGuide"') && !s.includes('What just happened'));`);
repAssert('fix9-no-dashboard', 'FIX2 Dashboard button goes to the STAGED Dashboard rebuild, never live',
  `assert('FIX9 no Dashboard door on the end screen and no dashboard navigation anywhere in the walk', !s.includes('id="fpWalkDash"') && !s.includes("location.href = 'https://nayanet.app/dashboard'") && !s.includes('dashboard-rebuild-20261128'));`);
repAssert('fix9-ends', 'FIX2 FAMILY ends: one obsidian button, Choose plan BEFORE Smart Hub (Hub UNDER pricing)',
  `assert('FIX9 ends: one obsidian button, See my world BEFORE Choose plan, both full-width', !s.includes('bdEndPulse') && !s.includes('#fpWalkHub{--ec:') && s.includes('.btn-obs{') && s.includes('fp-walk-endjewel') && s.indexOf('id="fpWalkWorld"') < s.indexOf('id="fpWalkPricing"'));`);
repAssert('fix9-info-grid-gone', 'FIX2 FAMILY Info button lives IN the grid beside Dashboard, above the foot',
  `assert('FIX9 Info is gone from the grid too', !s.includes('id="fpWalkInfoBtn"'));`);
rep('fix9-orbs-count', `(s.match(/data-orb="n"/g) || []).length >= 7`, `(s.match(/data-orb="n"/g) || []).length >= 4`);
rep('fix9-orbs-label', `ball + info + plus + chevR + 6 grid N orbs`, `ball + info + plus + chevR + 2 grid N orbs + retry N orb`);
rep('fix9-btnobs-count', `(s.match(/btn-obs/g) || []).length >= 6`, `(s.match(/btn-obs/g) || []).length >= 4`);
rep('fix9-foot-padding', `.bd-endphone .bd-foot{padding:2px 8px 2px;margin:0 12px 8px;justify-content:center}`, `.bd-endphone .bd-foot{padding:6px 8px 6px;margin:0 12px 8px;justify-content:center}`);
rep('fix9-info-comment', `// FIX2 FAMILY SUPERSEDES FIX6 D1's violet: the Info button still lives
// IN the grid beside Dashboard, above the foot — but it is the family's
// ONE BUTTON now (.btn-obs), not its own violet.`, `// FIX9 SUPERSEDES the above: the end Info button is gone with the two-button end screen.`);

// ---- New FIX9 asserts, before the write ----
const outAnchor = `const out = Buffer.from(s, 'utf8');`;
if (!b.includes(outAnchor)) throw new Error('write anchor not found');
b = b.replace(outAnchor, `// ---- FIX9 asserts (end-screen fix, 2026-11-29) ----
assert('FIX9 end ball whole in its board: end orb 112 / button 116 / foot padding 6px, board visible on all sides', s.includes('.bd-endphone .bd-ball{height:116px}') && s.includes('.bd-endphone .bd-ball .orb{--s:112px}') && s.includes('.bd-endphone .bd-foot{padding:6px 8px 6px;'));
assert('FIX9 self-certify + retry: complete() certifies an uncertified alias server-side (same table, same device-key mint, 409 never overwrites) then retries once; 25s race', s.includes('function certifyAlias()') && s.includes('function postComplete()') && s.includes('r.status === 404 || r.status === 403') && s.includes('__certTried') && s.includes('}, 25000);') && s.includes('device_key === key') && s.includes('nayanet_identities'));
${outAnchor}`);
console.log('appended FIX9 asserts');

writeFileSync(P, b);
console.log('build-official.mjs patched OK');
