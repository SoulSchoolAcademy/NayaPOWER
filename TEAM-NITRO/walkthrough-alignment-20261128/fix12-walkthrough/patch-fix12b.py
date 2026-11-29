#!/usr/bin/env python3
"""FIX12b — companion to patch-fix12.py (which holds the STYLE/ENGINE/
BUILD _sv3 edits, already applied).

patch-fix12.py first wrote the N2/N4 portal edits DIRECTLY into
portal-v1.html — the build then refused: it pins the v1 base sha
(88346f9d...), and the direct edit moved it. portal-v1.html is NEVER
edited directly. This script:
 1. REVERTS the four direct portal-v1.html edits (deed guard x3, portal
    288, N4 script insert) so the v1 base sha is pinned again.
 2. Adds the same N2/N4 changes as once() patches in build-official.mjs
    (they transform the assembled string, like every earlier fix round).
 3. Updates two stale asserts that still demand the old reveal-card
    `max-height:82%` (FIX10 D12, FIX8 R1) to the new fill shape.
All anchors verified exactly-once before any write (except the revert
markers, verified by presence + single span).
"""
import sys

MAKER = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/'
PORTAL = MAKER + 'portal-v1.html'
BUILD = MAKER + 'build-official.mjs'

ONCE_BLOCK = """// FIX12 — portal-v1 once-patches (N2 + N4). portal-v1.html is NEVER edited
// directly: the build pins its sha (v1 base). These transform the assembled
// string, like every earlier fix round.
once('fix12-deed-guard', `  if (!stage || !portal || !content || !sentence || !reader) return;`, `  if (!stage || !portal || !content || !sentence) return; /* FIX12 N2 — #fpDeedReader does not exist in this document, so requiring it bailed the whole move and the deed sentence stayed in the circle, clipping Enter by 40px. The reader is optional now, looked up lazily in place(). */`);
once('fix12-deed-move-reader', `        stage.insertBefore(reader, sentence.nextSibling);`, `        if (reader) stage.insertBefore(reader, sentence.nextSibling);`);
once('fix12-deed-move-back-reader', `        content.insertBefore(reader, returning);`, `        if (reader) content.insertBefore(reader, returning);`);
once('fix12-portal-288', `  .portal{width:min(72vw,248px);height:min(72vw,248px)}`, `  .portal{width:min(72vw,288px);height:min(72vw,288px)} /* FIX12 N2 — 248 -> 288: with the deed sentence moved out, the stack (~276px) fits the circle and Enter sits whole inside it. */`);
once('fix12-n4-early', `})();
</script>
<div class="returning" id="returningView" hidden>`, `})();
</script>
<script>
/* FIX12 N4 — EARLY delegated entrance-name save + restore: runs at parse time, right after the entry form, long before the 33 MB walk script parses. A name typed in the first seconds is saved; the restore poll runs until the live node carries the saved name (90s cap, clears on success) and never re-restores after the user types. The later _sv3 poll stays as a backup. */
(function(){
  try {
    document.addEventListener('input', function(e){ try { if (e.target && e.target.id === 'userName') { if (!window.__n4restoring) window.__n4typed = true; localStorage.setItem('nayanet_smart_name', (e.target.value || '').trim()); } } catch(err){} }, true);
    var _n4t = 0;
    var _n4iv = setInterval(function(){ _n4t++;
      try { var _n = document.getElementById('userName'); var _sv = localStorage.getItem('nayanet_smart_name');
        if (window.__n4typed) { clearInterval(_n4iv); return; }
        if (_n && _sv) { if (!_n.value) { window.__n4restoring = true; _n.value = _sv; _n.dispatchEvent(new Event('input')); window.__n4restoring = false; } clearInterval(_n4iv); }
      } catch(err){}
      if (_n4t > 225) clearInterval(_n4iv);
    }, 400);
  } catch(e){}
})();
</script>
<div class="returning" id="returningView" hidden>`);
"""

def main():
    # ---- 1. Revert portal-v1.html ----
    with open(PORTAL, encoding='utf-8') as f:
        v = f.read()
    # 1a. Remove the inserted N4 script block (span from its <script> to </script>).
    n4_start = v.find('<script>\n/* FIX12 N4')
    if n4_start < 0:
        print('REVERT FAIL: N4 script block not found in portal-v1.html')
        sys.exit(1)
    n4_end = v.find('</script>', n4_start)
    if n4_end < 0:
        print('REVERT FAIL: N4 script block has no closing </script>')
        sys.exit(1)
    n4_end += len('</script>\n')
    if v.count('<script>\n/* FIX12 N4') != 1:
        print('REVERT FAIL: N4 script block occurs != 1 time')
        sys.exit(1)
    v = v[:n4_start] + v[n4_end:]
    # 1b. Reverse the deed-guard + portal-size edits.
    reversals = [
        ("        if (reader) stage.insertBefore(reader, sentence.nextSibling);",
         "        stage.insertBefore(reader, sentence.nextSibling);"),
        ("        if (reader) content.insertBefore(reader, returning);",
         "        content.insertBefore(reader, returning);"),
    ]
    # The guard + portal lines carry long trailing comments: revert line-wise.
    lines = v.split('\n')
    guard_idx = [i for i, ln in enumerate(lines) if 'FIX12 N2' in ln and 'DeedReader does not exist' in ln]
    if len(guard_idx) != 1:
        print('REVERT FAIL: guard comment line occurs %d times' % len(guard_idx))
        sys.exit(1)
    lines[guard_idx[0]] = "  if (!stage || !portal || !content || !sentence || !reader) return;"
    portal_idx = [i for i, ln in enumerate(lines) if 'min(72vw,288px)' in ln]
    if len(portal_idx) != 1:
        print('REVERT FAIL: portal 288 line occurs %d times' % len(portal_idx))
        sys.exit(1)
    lines[portal_idx[0]] = "  .portal{width:min(72vw,248px);height:min(72vw,248px)}"
    v = '\n'.join(lines)
    for new, old in reversals:
        if v.count(new) != 1:
            print('REVERT FAIL: %r occurs %d times' % (new[:60], v.count(new)))
            sys.exit(1)
        v = v.replace(new, old, 1)
    # The guard reversal replaced only the prefix; restore the full line tail.
    # (The inserted comment ran to end-of-line; the original line ends after
    # 'return;' — the replacement above already restores it exactly, because
    # the comment was appended after 'return;' on the same line. Verify:)
    if 'FIX12 N2' in v and 'DeedReader does not exist' in v:
        print('REVERT FAIL: N2 comment still present in portal-v1.html')
        sys.exit(1)
    with open(PORTAL, 'w', encoding='utf-8') as f:
        f.write(v)
    print('reverted portal-v1.html to pinned v1 base')

    # ---- 2. Add once() block to build-official.mjs ----
    with open(BUILD, encoding='utf-8') as f:
        b = f.read()
    anchor = "assert('FIX11 D19 no unescaped fx10 retry handler anywhere'"
    if b.count(anchor) != 1:
        print('ANCHOR FAIL: FIX11 D19 assert anchor occurs %d times' % b.count(anchor))
        sys.exit(1)
    if 'fix12-deed-guard' in b:
        print('ANCHOR FAIL: fix12 once() block already present')
        sys.exit(1)
    b = b.replace(anchor, ONCE_BLOCK + anchor, 1)
    # ---- 3. Update the two stale max-height:82% asserts ----
    if b.count("s.includes('max-height:82%')") != 1:
        print('ANCHOR FAIL: FIX10 D12 assert occurs %d times' % b.count("s.includes('max-height:82%')"))
        sys.exit(1)
    b = b.replace("s.includes('max-height:82%')",
                  "s.includes('max-height:none;flex:1 1 auto') /* FIX12 — reveal card fills the overlay now (was 82% cap) */", 1)
    old_card = ".bd-reveal-card{position:relative;pointer-events:auto;max-height:82%;overflow-y:auto;"
    if b.count(old_card) != 2:
        print('ANCHOR FAIL: FIX8 R1 card shape occurs %d times (want 2)' % b.count(old_card))
        sys.exit(1)
    b = b.replace(old_card,
                  ".bd-reveal-card{position:relative;pointer-events:auto;max-height:none;flex:1 1 auto;min-height:0;overflow-y:auto;")
    with open(BUILD, 'w', encoding='utf-8') as f:
        f.write(b)
    print('added FIX12 once() block + updated 2 stale asserts in build-official.mjs')
    print('FIX12b applied clean')

if __name__ == '__main__':
    main()
