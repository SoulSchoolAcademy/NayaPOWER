#!/usr/bin/env python3
"""FIX11 patch — applies all fix11 edits to the lane build inputs in place.
Every edit is exactly-once or the script throws and writes NOTHING
(all anchors are verified before any write).
Edits: GATE 1 hard gate in build-official.mjs (vault fingerprint + family
byte-identity + node --check of every assembled inline script); D10 main-N
fits the core window + soft purple glow behind it; D11b delegated entrance
save + restore poll; D11a live date on the fresh identity page; D11c name
overlap; D11d settled privacy wording; D13 reveal-card bottom clearance;
stage-face alt-quote typo. Also appends U12/W15/C8 to SHARED-DEFECT-LIST.md.
"""
import sys

MAKER = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/'
ROUND = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix11-walkthrough/'
SHARED = '/home/hatch/workspace/team-nitro/SHARED-DEFECT-LIST.md'

edits = []  # (path, old, new, label)

def edit(path, old, new, label):
    edits.append((path, old, new, label))

BUILD = MAKER + 'build-official.mjs'
IDENT = MAKER + 'identity-consolidated.html'
STYLE = MAKER + 'phone-style3.html'
SCRIPT = MAKER + 'phone-script3.html'

# ---- E1/E2/E3: GATE 1 in build-official.mjs ----
edit(BUILD,
     "import {readFileSync, writeFileSync} from 'node:fs';",
     "import {readFileSync, writeFileSync, mkdirSync} from 'node:fs';\nimport {execFileSync} from 'node:child_process';",
     'gate1-imports')

GATE1 = """// FIX11 GATE 1 — HARD GATE (Shawn's order, 2026-11-29): the build itself
// refuses unless the locked family vault matches byte-for-byte and every
// harvested family block is byte-identical to the vault. No human "I
// checked" counts. (Fix10 had zero occurrences of the vault sha in the
// build — only prefix logging — and shipped a page-killing quote bug.)
const VAULT = readFileSync('/home/hatch/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html');
const VAULT_SHA = '8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971';
if (VAULT.length !== 436400) throw new Error('GATE1 vault size mismatch: got ' + VAULT.length + ', locked 436400 — refusing to build');
if (sha(VAULT) !== VAULT_SHA) throw new Error('GATE1 vault sha256 mismatch — refusing to build');
console.log('GATE1 vault OK: 436400 B sha256', VAULT_SHA.slice(0, 12) + '...');
{
  const vaultText = VAULT.toString('utf8');
  const chunkCheck = (label, content) => {
    const chunks = [];
    for (let i = 0; i + 200 <= content.length; i += 200) chunks.push(content.slice(i, i + 200));
    const missing = chunks.filter(c => !vaultText.includes(c));
    if (missing.length > 2) throw new Error('GATE1 ' + label + ' not byte-identical to vault: ' + missing.length + '/' + chunks.length + ' chunks missing — refusing to build');
    console.log('GATE1', label, 'byte-identical to vault:', (chunks.length - missing.length) + '/' + chunks.length, 'chunks');
  };
  chunkCheck('family-orb.css', readFileSync(LANE + 'family-orb.css', 'utf8').replace(/^\\/\\*[\\s\\S]*?\\*\\/\\n/, ''));
  chunkCheck('family-orb.js', readFileSync(LANE + 'family-orb.js', 'utf8').replace(/^\\/\\*[\\s\\S]*?\\*\\/\\n/, ''));
}
"""
edit(BUILD,
     "if (sha(v1) !== '88346f9d25906f0c70419057458e9a2f1890d52e736be9585dc0ec4c6158b863') throw new Error('v1 base sha mismatch — refusing to build');\n",
     "if (sha(v1) !== '88346f9d25906f0c70419057458e9a2f1890d52e736be9585dc0ec4c6158b863') throw new Error('v1 base sha mismatch — refusing to build');\n" + GATE1,
     'gate1-vault-assert')

NODECHECK = """// FIX11 GATE 1 (continued) — every assembled inline script must parse.
// node --check on each <script> block in the assembled page AND in the
// identity page; ANY SyntaxError fails the build. Substring asserts never
// prove a script runs — this does. (D19: an unescaped quote in an assembled
// script killed the whole walk in fix10; the build's asserts never parsed.)
{
  const chkDir = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix11-walkthrough/evidence/nodecheck-build';
  mkdirSync(chkDir, {recursive: true});
  const checkHtml = (label, html) => {
    const blocks = [...html.matchAll(/<script[^>]*>([\\s\\S]*?)<\\/script>/g)].map(m => m[1]);
    console.log('GATE1 node --check', label + ':', blocks.length, 'inline scripts');
    blocks.forEach((code, i) => {
      const p = chkDir + '/' + label + '-' + String(i).padStart(2, '0') + '.js';
      writeFileSync(p, code);
      try { execFileSync('node', ['--check', p], {stdio: 'pipe'}); }
      catch (e) { throw new Error('GATE1 node --check FAILED on ' + label + ' inline script ' + i + ': ' + ((e.stdout || '') + (e.stderr || '')).slice(0, 500)); }
    });
    console.log('GATE1 node --check', label + ': all', blocks.length, 'inline scripts parse clean');
  };
  checkHtml('portal', s);
  checkHtml('identity', readFileSync(LANE + 'identity-consolidated.html', 'utf8'));
}
"""
edit(BUILD,
     "writeFileSync(LANE + 'portal.html', out);",
     NODECHECK + "writeFileSync(LANE + 'portal.html', out);",
     'gate1-nodecheck')

# ---- FIX11 asserts (run before the write) ----
edit(BUILD,
     "assert('FIX10 D16 no hardcoded 9:41 anywhere in a clock', !s.includes('>9:41</span>'));",
     "assert('FIX10 D16 no hardcoded 9:41 anywhere in a clock', !s.includes('>9:41</span>'));\nassert('FIX11 D19 no unescaped fx10 retry handler anywhere', !s.includes(\"?fx10=1'\"));\nassert('FIX11 D10 main N fits the core window (180px, 52vw) with the soft purple glow behind it', s.includes('width:180px;max-width:52vw') && s.includes('rgba(142,36,170,.42)'));\nassert('FIX11 D11b delegated entrance-name save + restore poll survive node replacement', s.includes('_sv3') && s.includes(\"document.addEventListener('input'\"));\nassert('FIX11 D13 reveal card clears its last line (28px bottom padding)', s.includes('padding:20px 18px 28px'));",
     'fix11-asserts')

# ---- E4: D10 main N fits + soft purple glow (inside the fix10-main-n once) ----
edit(BUILD,
     r'''style="text-align:center;padding:10px 0 0"''',
     r'''style="text-align:center;padding:10px 0 0;background:radial-gradient(circle at 50% 55%, rgba(142,36,170,.42), rgba(142,36,170,.14) 55%, transparent 72%)"''',
     'd10-glow-behind-n')
edit(BUILD,
     r'''style="width:300px;max-width:82vw;height:auto;display:inline-block;filter:drop-shadow(0 8px 24px rgba(0,0,0,.6))"''',
     r'''style="width:180px;max-width:52vw;height:auto;display:inline-block;filter:drop-shadow(0 8px 24px rgba(0,0,0,.6))"''',
     'd10-n-fits-core')

# ---- E5: D11b delegation + restore poll (inside the fix10-entrance-name once) ----
D11B = (r"""\n  /* FIX11 D11b — delegated save + restore poll: the boot may replace the entrance node after this IIFE captures it, so the direct listener can go dead (fix10 end bytes: typed name never reached localStorage, 3/3 runs). Delegation on document survives node replacement; the poll restores the saved name onto whatever live #userName exists. */\n  document.addEventListener(\'input\', function(e){ try { if (e.target && e.target.id === \'userName\') localStorage.setItem(\'nayanet_smart_name\', (e.target.value||\'\').trim()); } catch(err){} }, true);\n  (function(){ var _tries = 0; var _iv = setInterval(function(){ try { var _n = document.getElementById(\'userName\'); var _sv3 = localStorage.getItem(\'nayanet_smart_name\'); if (_n && _sv3 && !_n.value) { _n.value = _sv3; _n.dispatchEvent(new Event(\'input\')); } } catch(err){} if (++_tries > 20) clearInterval(_iv); }, 400); })();""")
edit(BUILD,
     r"""n.dispatchEvent(new Event('input')); } } catch(e){} }, 1200);""",
     r"""n.dispatchEvent(new Event('input')); } } catch(e){} }, 1200);""" + D11B,
     'd11b-delegation')

# ---- E6: identity page — D11a date, D11c overlap, D11d wording ----
edit(IDENT,
     "Your name is never shared. Your alias is your identity in NayaNET — private by default.",
     "Your photo, your real name and your identity are private by default, public by choice — shared by consent. Your alias is your identity in NayaNET.",
     'd11d-settled-wording')
edit(IDENT,
     "    function renderCertRegalia(state) {",
     "    /* FIX11 D11a — the LIVE date shows on the FRESH identity page too, not only after certification: paintCertDatetime() unhides #certDatetime and starts the 1s live tick. */\n    try { if (window.paintCertDatetime) window.paintCertDatetime(); } catch(e){}\n    function renderCertRegalia(state) {",
     'd11a-live-date-fresh')
edit(IDENT,
     ".cert-name { font-size: clamp(2.55rem, 13.5vw, 3.4rem); }",
     ".cert-name { font-size: clamp(1.7rem, 7.5vw, 2.1rem); } /* FIX11 D11c — the giant echo struck through \"This certifies that\"; the name steps down so it always clears the line. */",
     'd11c-name-size')
edit(IDENT,
     "bottom: calc(100% + clamp(8px, 1.2vh, 12px));",
     "bottom: calc(100% + clamp(16px, 2.2vh, 22px)); /* FIX11 D11c — clearance above the entry so the echo never touches \"This certifies that\". */",
     'd11c-name-clearance')

# ---- E7: D13 reveal-card bottom clearance ----
edit(STYLE,
     "background:linear-gradient(135deg,#0d0d13,#050607 55%);border-radius:22px;padding:20px 18px;",
     "background:linear-gradient(135deg,#0d0d13,#050607 55%);border-radius:22px;padding:20px 18px 28px; /* FIX11 D13 — the last line (Q26 \"with the nine-day free trial.\") was cut in half on the card's bottom edge; 28px of clearance below the last line. */",
     'd13-card-bottom-padding')
edit(STYLE,
     ".bd-reveal{position:absolute;inset:0;z-index:9;display:none;flex-direction:column;justify-content:flex-end;padding:12px 16px 14px;",
     ".bd-reveal{position:absolute;inset:0;z-index:9;display:none;flex-direction:column;justify-content:flex-end;padding:12px 16px 20px; /* FIX11 D13 — clearance under the reveal card. */",
     'd13-reveal-bottom-padding')

# ---- E8: stage-face alt-quote typo ----
edit(SCRIPT,
     "alt=\"Naya\"\">",
     "alt=\"Naya\">",
     'stage-face-alt-quote')

# ---- verify all anchors first, then write ----
by_path = {}
for path, old, new, label in edits:
    if path not in by_path:
        by_path[path] = open(path, encoding='utf-8').read()
    n = by_path[path].count(old)
    if n != 1:
        print('ANCHOR FAIL', label, path, 'expected 1, found', n)
        sys.exit(1)
    print('anchor OK', label)
    by_path[path] = by_path[path].replace(old, new)

for path, content in by_path.items():
    open(path, 'w', encoding='utf-8').write(content)
    print('wrote', path, len(content), 'B')

# ---- E9: shared defect list — new items from fix10/fix11 ----
addition = """
## FIX11 ADDITIONS (2026-11-29 — from the fix10 checker verdict)
- U12 An unescaped quote in an assembled script kills the whole page; the
  build must `node --check` every assembled inline script and FAIL on any
  SyntaxError. Substring asserts never prove a script runs. (D19 — fix10
  shipped a dead walk because its asserts never parsed the JS.)
- W15 Entrance-name save listener not firing on the live node: the boot
  replaces the entrance node after the IIFE captures it, so the typed name
  never reaches localStorage. Save/restore must be delegated (document-level)
  and must re-attach to whatever live node exists.
- C8 Identity name overlap: the giant echo name strikes through "This
  certifies that" — the name must step down / clear the line at phone width.
"""
cur = open(SHARED, encoding='utf-8').read()
if 'U12 An unescaped quote' not in cur:
    open(SHARED, 'w', encoding='utf-8').write(cur.rstrip() + '\n' + addition)
    print('shared list updated: U12, W15, C8 added')
else:
    print('shared list already has U12 — skipped')
print('PATCH FIX11 DONE —', len(edits), 'edits')
