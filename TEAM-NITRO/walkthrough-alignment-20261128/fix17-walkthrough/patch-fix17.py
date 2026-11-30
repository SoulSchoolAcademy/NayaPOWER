#!/usr/bin/env python3
"""FIX17 patch — Walkthrough idempotent Vault save + flag observability +
entrance Enter clearance + (via commit-fix17.py) the owed branch commit.
Edits the lane build script build-official.mjs IN PLACE (pattern:
patch-fix16.py). Nothing is written unless every anchor verifies first.

FRAME (Fountain Law + Rule #1, Shawn 2026-11-30): the frame is the fix16
portal, verified byte-identical BEFORE this patch — local portal.html
46,998,195 B sha 8a8478d14f4d610439688b47689f5eb39c5b3c7cddeec7fdc966c217df54eef4,
== the brief + the fix16 scorer's staged download (same bytes + sha).
No new components, no new fonts, no new pages, no new UI at all.

Scope (fix16 scorer verdict §9, brief only):
  1. IDEMPOTENT SAVE (the go-back): fix16's own walk + read-back showed
     55 Vault rows for ONE walk in 3 bursts (22 @ 18:59:42, 22 @ 19:00:22,
     11 @ 19:00:42) — the hook fires saveWalkToVault() from every
     complete() run with NO guard, random ib_id per call. The fix17
     function adds THREE guards: (a) in-memory __vaultSaveDone /
     __vaultSaveInFlight per alias; (b) durable localStorage
     naya_vault_save_fix17 with saved:true per alias, read before POSTing;
     (c) a STABLE dedupe key per (alias, question index):
     ib_id = 'IB-VAULT-<alias>-<idx>' — a re-run that reaches the POSTs
     (e.g. a reload mid-flight, before saved:true) re-issues the SAME
     ib_ids, so Supabase answers 409 on rows that already landed instead
     of duplicating them. One walk = exactly 22 rows TOTAL across
     completion + any number of hired reloads. Named limit: the same alias
     re-walking with different answers keeps its FIRST saved set (the
     guard keys on alias, not on answer content).
  2. FLAG OBSERVABILITY: fix16 wrote window.__vaultSave + localStorage
     only after the identity-key fetch resolved, and both read null while
     22 rows landed. The flag + localStorage are now written
     SYNCHRONOUSLY at entry (before any fetch), refreshed on every
     settled POST, and finalised with saved:true when all POSTs settle.
  3. ENTRANCE ENTER -2px CLIP (fix16 scorer: Enter button bottom 484 vs
     core bottom 482, text visibly clipped by the circle rim). The
     entrance stack inside .core (a circle, overflow:hidden) is 2px
     taller than the core, so the stack is shrunk ABOVE the button: the
     Enter margin-top (12/8px -> 2px) and the main-N top padding
     (10px -> 2px), via a FIX17 override <style> seam inserted before
     </html> — i.e. AFTER the last <style> block, per the fix7 lesson
     (an override seam appended to an early <style> block loses to later
     rules of equal specificity). No other rule moves.
  NOT IN SCOPE: D-14-3 Hub display (Team 1). No Hub files touched.
  No DELETE/PUT/PATCH anywhere. No key baked in (anon key still read
  from /identity.html at runtime, as in fix16).
"""
import sys

MAKER = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/'
BUILD = MAKER + 'build-official.mjs'
PORTAL = MAKER + 'portal.html'
FIX16_SHA = '8a8478d14f4d610439688b47689f5eb39c5b3c7cddeec7fdc966c217df54eef4'
ANCHOR = "const out = Buffer.from(s, 'utf8');"

import hashlib
def sha256(b):
    return hashlib.sha256(b).hexdigest()

NEW_FN = """    function saveWalkToVault(){
      try {
        var citizen = String(S.alias || '').toLowerCase();
        /* FIX17 IDEMPOTENT SAVE — one walk = 22 rows TOTAL across completion + any hired reloads (fix16 scorer: 55 rows in 3 bursts, hook re-fired saveWalkToVault() from every complete() run with no guard). Guard 1 (in-memory): a completed or in-flight save for this alias returns at once. Guard 2 (durable): localStorage naya_vault_save_fix17 with saved:true for this alias returns at once. Guard 3 (stable dedupe key): ib_id is deterministic per (alias, question index), so a re-run that reaches the POSTs (e.g. a reload mid-flight, before saved:true) re-issues the SAME ib_ids and Supabase answers 409 on rows that already landed instead of duplicating them. Named limit: the same alias re-walking with different answers keeps its FIRST saved set. */
        if (window.__vaultSaveDone && window.__vaultSaveDone.alias === citizen) { window.__vaultSave = window.__vaultSaveDone; return; }
        if (window.__vaultSaveInFlight === citizen) return;
        var prev = null;
        try { prev = JSON.parse(localStorage.getItem('naya_vault_save_fix17') || 'null'); } catch(e){}
        if (prev && prev.saved && prev.alias === citizen && prev.attempted > 0 && prev.ib_ids && prev.ib_ids.length === prev.attempted) { window.__vaultSave = prev; window.__vaultSaveDone = prev; return; }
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
        /* FIX17 FLAG OBSERVABILITY — fix16 wrote window.__vaultSave + localStorage only after the identity-key fetch resolved, and both read null while 22 rows landed. The flag + localStorage are now written SYNCHRONOUSLY at entry (before any fetch), refreshed on every settled POST, and finalised with saved:true when all POSTs settle — so the save state is readable from the probe window at any moment. */
        var ibIds = rows.map(function(r, idx){ return 'IB-VAULT-' + citizen + '-' + idx; });
        window.__vaultSave = {attempted: rows.length, landed: 0, ib_ids: ibIds, saved: false, alias: citizen};
        window.__vaultSaveInFlight = citizen;
        var persistSave = function(){ try { localStorage.setItem('naya_vault_save_fix17', JSON.stringify(window.__vaultSave)); } catch(e){} };
        persistSave();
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
          if (!k) { window.__vaultSaveInFlight = null; return; }
          var sb = 'https://dahisasgpfvziswqvmvm.supabase.co/rest/v1/hub_smart_notes';
          var hh = {'apikey': k, 'Authorization': 'Bearer ' + k, 'Content-Type': 'application/json', 'Prefer': 'return=representation'};
          var now = new Date().toISOString();
          var settled = 0;
          rows.forEach(function(r, idx){
            var ib = ibIds[idx];
            fetch(sb, {method: 'POST', headers: hh, body: JSON.stringify({ib_id: ib, title: r.question, nutshell: r.answer, human_note: r.answer, source: 'vault-citizen-save', author: citizen, note_created: now})}).then(function(res){ if (res.ok) window.__vaultSave.landed++; }).catch(function(){}).then(function(){
              settled++;
              persistSave();
              if (settled === rows.length) {
                window.__vaultSave.saved = true;
                window.__vaultSave.savedAt = new Date().toISOString();
                window.__vaultSaveDone = window.__vaultSave;
                window.__vaultSaveInFlight = null;
                persistSave();
              }
            });
          });
        }).catch(function(){ window.__vaultSaveInFlight = null; });
      } catch(e){ try { window.__vaultSaveInFlight = null; } catch(e2){} }
    }
"""

FIX17_BLOCK = """
/* FIX17 (2026-11-30) — idempotent Vault save + flag observability + entrance Enter clearance. The save function above was replaced in place (fix16 -> fix17); the hook is unchanged (the guard lives inside saveWalkToVault). */
{
  /* FIX17 ENTRANCE ENTER -2px CLIP: the entrance stack inside .core (a circle, overflow:hidden) is 2px taller than the core, so the stack is shrunk ABOVE the button — Enter margin-top 12/8px -> 2px, main-N top padding 10px -> 2px. Seam goes before </html>, AFTER the last <style> block (fix7 lesson: an early seam loses to later equal-specificity rules). No other rule moves. */
  const seam17 = `<style>
/* FIX17 ENTRANCE ENTER -2px CLIP (fix16 scorer: Enter button bottom 484 vs core bottom 482, text visibly clipped by the circle rim) */
.portal .core .content .fp-deed .enter{margin-top:2px !important}
.portal .core .content .fp-main-n{padding-top:2px !important}
</style>`;
  if ((s.match(/<\\/html>/g) || []).length !== 1) throw new Error('FIX17: expected exactly one </html> in the assembled portal');
  s = s.replace('</html>', seam17 + '</html>');
}
assert('FIX17 idempotent Vault save: guard + stable ib_id + observable flag present, random ib_id gone', s.includes("naya_vault_save_fix17") && s.includes("__vaultSaveDone") && s.includes("__vaultSaveInFlight") && s.includes("'IB-VAULT-' + citizen + '-' + idx") && s.includes("saved: false") && !s.includes("'IB-VAULT-' + Date.now()"));
assert('FIX17 entrance Enter clearance: override seam present after the last style block', s.includes('FIX17 ENTRANCE ENTER') && s.includes('.portal .core .content .fp-deed .enter{margin-top:2px !important}') && s.includes('.portal .core .content .fp-main-n{padding-top:2px !important}'));
assert('FIX17 text laws hold after the seam: no sub-17px font-size', !/font-size\\s*:\\s*(?:[0-9](?:\\.\\d+)?|1[0-6](?:\\.\\d+)?)px/.test(s));
"""

def main():
    # 0. Frame proof BEFORE any write: the local portal must still be fix16.
    portal = open(PORTAL, 'rb').read()
    if len(portal) != 46998195 or sha256(portal) != FIX16_SHA:
        print('PATCH fix17: REFUSING — local portal is %d B sha %s..., expected fix16 46998195 B %s...' % (len(portal), sha256(portal)[:12], FIX16_SHA[:12]))
        sys.exit(1)
    print('PATCH fix17: frame OK — local portal is fix16 (46998195 B sha 8a8478d1...)')
    src = open(BUILD, encoding='utf-8').read()
    if 'fix17-vault-save' in src or 'naya_vault_save_fix17' in src:
        print('PATCH fix17: already applied — refusing to double-patch')
        sys.exit(1)
    # 1. Replace the fix16 save function in place (exact splice).
    i = src.find('    function saveWalkToVault(){')
    if i < 0:
        print('PATCH fix17: saveWalkToVault() not found in build script — writing NOTHING')
        sys.exit(1)
    j = src.find('    function certifyAlias(){', i)
    if j < 0:
        print('PATCH fix17: certifyAlias() anchor after saveWalkToVault not found — writing NOTHING')
        sys.exit(1)
    old = src[i:j]
    if 'naya_vault_save_fix16' not in old or 'Date.now()' not in old:
        print('PATCH fix17: segment between anchors is NOT the fix16 function — writing NOTHING')
        sys.exit(1)
    src = src[:i] + NEW_FN + src[j:]
    # 2. Insert the FIX17 block before the `const out` anchor (exactly once).
    n = src.count(ANCHOR)
    if n != 1:
        print('PATCH fix17: anchor %r found %d times, expected 1 — writing NOTHING' % (ANCHOR, n))
        sys.exit(1)
    src = src.replace(ANCHOR, FIX17_BLOCK + "\n" + ANCHOR, 1)
    with open(BUILD, 'w', encoding='utf-8') as f:
        f.write(src)
    print('PATCH fix17 applied to build-official.mjs (function replaced %d chars -> %d chars; FIX17 block inserted)' % (len(old), len(NEW_FN)))

if __name__ == '__main__':
    main()
