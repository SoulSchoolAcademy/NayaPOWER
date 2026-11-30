#!/usr/bin/env python3
"""FIX16 patch — Walkthrough Vault-save (V-15-1) + text-size pass (W-15-1).
Edits the lane build script build-official.mjs IN PLACE (pattern: patch-fix14.py).
Every insertion is verified by the build itself: once() throws unless the anchor
occurs exactly once; the build's node --check parses the assembled portal;
FIX16 asserts run before the write. The patch writes NOTHING to the build
script unless all anchors are found first (verified before any write).

FRAME (Fountain Law + Rule #1, Shawn 2026-11-30): the frame is the fix15
portal, verified byte-identical BEFORE this patch — local portal.html
46,995,136 B sha 7dd9fade143dd69c35339df4c5b2ee4225a99ac8d0270765b1e986c00a2dffe5,
== checker's staged copy evidence-chk/staged-fix15.html (same bytes + sha),
== live staged prefix (41,482,010 B downloaded just now, byte-identical prefix).
No new components, no new fonts, no new pages: the Vault write adds no UI at
all (it writes rows into hub_smart_notes so the Vault can live inside the Hub
frame — no standalone Vault page is built or linked); the text pass changes
only the SIZE of existing rules to the family small size 17px.

Scope (brief only):
  V-15-1. At walk completion (postComplete OK + world verified), fire
    saveWalkToVault(): one insert-only POST per answered question to
    Supabase hub_smart_notes, exact Vault contract proven by fix2/fix3
    ({ib_id, title, nutshell, human_note, source:'vault-citizen-save',
    author, note_created}). The anon key is read from /identity.html at
    runtime, the same way certifyAlias() already does — no key is baked
    into this build. Fire-and-forget: the end screen never waits on the
    Vault and never fails because of it; results land on
    window.__vaultSave for the probe. Only at completion (0 rows mid-walk).
    No DELETE/PUT/PATCH anywhere.
  W-15-1. Raise every sub-17px font-size in the assembled portal to 17px.
    The §11 machine checker scans the raw bytes, so an override seam cannot
    move the count — the declarations themselves change. fix15 measured
    81 FAILs, all in the entrance/agreement CSS; the count is asserted (81).
  NOT IN SCOPE: D-14-3 Hub display (Team 1). No Hub files touched.
"""
import sys

MAKER = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/'
BUILD = MAKER + 'build-official.mjs'
ANCHOR = "const out = Buffer.from(s, 'utf8');"

VAULT_FN = """    /* FIX16 V-15-1 — Vault save (Shawn 2026-11-30 08:49 MST; Fountain Law: no standalone Vault page — the Vault lives inside the Hub frame; this writes the completed walk's answers into the Vault store hub_smart_notes so the One Flow step 1→2 is real). Exact Vault contract (fix2/fix3 proven): one insert-only POST per answered question, row {ib_id, title, nutshell, human_note, source:'vault-citizen-save', author, note_created}. The anon key is read from /identity.html at runtime, the same way certifyAlias() already does — no key is baked into this build. Fire-and-forget: the end screen never waits on the Vault and never fails because of it; results are recorded on window.__vaultSave for the probe. Only runs at completion (0 rows mid-walk, by design). No DELETE/PUT/PATCH anywhere. */
    function saveWalkToVault(){
      try {
        var rows = [];
        var seen = {};
        (QUESTIONS || []).forEach(function(q){
          var v = S.answers ? S.answers[q.key] : undefined;
          if (v === undefined || v === null) return;
          var a = (typeof v === 'string') ? v.trim() : JSON.stringify(v);
          if (!a) return;
          if (seen[q.key]) return; seen[q.key] = true;
          rows.push({question: q.q || q.key, answer: a});
        });
        if (!rows.length) return;
        var citizen = String(S.alias || '').toLowerCase();
        window.__vaultSave = {attempted: rows.length, landed: 0, ib_ids: []};
        fetch('/identity.html', {cache: 'no-store'}).then(function(r){ return r.ok ? r.text() : ''; }).then(function(t){
          var ki = t.indexOf('SB_ANON_KEY');
          if (ki < 0) return null;
          var eq = t.indexOf('=', ki);
          if (eq < 0) return null;
          var q1 = -1, qc = '';
          for (var i = eq + 1; i < eq + 40 && i < t.length; i++) { if (t[i] === "'" || t[i] === '"') { q1 = i; qc = t[i]; break; } }
          if (q1 < 0) return null;
          var q2 = t.indexOf(qc, q1 + 1);
          if (q2 <= q1) return null;
          return t.slice(q1 + 1, q2);
        }).then(function(k){
          if (!k) return;
          var sb = 'https://dahisasgpfvziswqvmvm.supabase.co/rest/v1/hub_smart_notes';
          var hh = {'apikey': k, 'Authorization': 'Bearer ' + k, 'Content-Type': 'application/json', 'Prefer': 'return=representation'};
          var now = new Date().toISOString();
          rows.forEach(function(r, idx){
            var ib = 'IB-VAULT-' + Date.now() + '-' + idx + '-' + Math.floor(Math.random()*1000);
            window.__vaultSave.ib_ids.push(ib);
            fetch(sb, {method: 'POST', headers: hh, body: JSON.stringify({ib_id: ib, title: r.question, nutshell: r.answer, human_note: r.answer, source: 'vault-citizen-save', author: citizen, note_created: now})}).then(function(res){ if (res.ok) window.__vaultSave.landed++; }).catch(function(){});
          });
          try { localStorage.setItem('naya_vault_save_fix16', JSON.stringify(window.__vaultSave)); } catch(e){}
        }).catch(function(){});
      } catch(e){}
    }
"""

FIX16_BLOCK = """
/* FIX16 (2026-11-30) — V-15-1 Vault save at completion + W-15-1 text-size pass. */
once('fix16-vault-save-fn', `    function certifyAlias(){`, `""" + VAULT_FN + """    function certifyAlias(){`);
once('fix16-vault-save-hook', `      Promise.race([post, timer]).then(function(out){ finish(out && out.failed ? 'failed' : 'ready'); });`, `      Promise.race([post, timer]).then(function(out){ if (!out || !out.failed) { try { saveWalkToVault(); } catch(e){} } finish(out && out.failed ? 'failed' : 'ready'); });`);
/* FIX16 W-15-1 — text laws 25/19/17: raise every sub-17px font-size in the assembled portal to 17px. The §11 machine checker scans the raw bytes, so an override seam cannot move the count — the declarations themselves change. fix15 measured 81 FAILs, all in the entrance/agreement CSS; the count is asserted. No new fonts, no new text: same rules, family size 17px. */
{
  let raised16 = 0;
  s = s.replace(/font-size\\s*:\\s*(\\d+(?:\\.\\d+)?)px/g, (m, n) => {
    if (parseFloat(n) < 17) { raised16++; return 'font-size:17px'; }
    return m;
  });
  console.log('FIX16 W-15-1 text-size pass: raised', raised16, 'sub-17px font-size declarations to 17px');
  if (raised16 !== 81) throw new Error('FIX16 W-15-1: expected to raise 81 sub-17px declarations, raised ' + raised16);
}
assert('FIX16 V-15-1 Vault save: function + hook + exact contract present', s.includes('function saveWalkToVault()') && s.includes('hub_smart_notes') && s.includes("source: 'vault-citizen-save'") && s.includes('saveWalkToVault();') && s.includes("method: 'POST', headers: hh"));
assert('FIX16 W-15-1 text laws: no sub-17px font-size remains in the assembled portal', !/font-size\\s*:\\s*(?:[0-9](?:\\.\\d+)?|1[0-6](?:\\.\\d+)?)px/.test(s));
"""

def main():
    src = open(BUILD, encoding='utf-8').read()
    if 'fix16-vault-save-fn' in src:
        print('PATCH fix16: already applied — refusing to double-patch')
        sys.exit(1)
    n = src.count(ANCHOR)
    if n != 1:
        print('PATCH fix16: anchor %r found %d times, expected 1 — writing NOTHING' % (ANCHOR, n))
        sys.exit(1)
    # sanity: the two once() anchors must exist in the build file's patch
    # stream (they are inserted by the fix9 patches, so they are present in s
    # at this point in the file); the build's once() will enforce exact-once.
    for needle in ["function certifyAlias(){", "Promise.race([post, timer])"]:
        if needle not in src:
            print('PATCH fix16: expected anchor text missing from build script: %s' % needle[:50])
            sys.exit(1)
    out = src.replace(ANCHOR, FIX16_BLOCK + "\n" + ANCHOR, 1)
    with open(BUILD, 'w', encoding='utf-8') as f:
        f.write(out)
    print('PATCH fix16 applied to build-official.mjs')

if __name__ == '__main__':
    main()
