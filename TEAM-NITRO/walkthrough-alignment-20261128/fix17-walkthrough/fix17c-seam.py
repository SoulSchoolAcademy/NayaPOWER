#!/usr/bin/env python3
"""FIX17c — move the entrance-clearance seam from before </body> to
immediately after the FIRST </style> in build-official.mjs (FIX17 block).

ROOT CAUSE (found by the maker's own diagnostics, 2026-11-30 ~19:40 UTC):
the 47 MB portal streams slowly through the proxy — `document.readyState`
was still 'loading' with only ~41 MB parsed when `window.bdPhone` was
already set, so a seam at the END of the file (before </body>, fix17b)
had not arrived when the entrance was measured (or first painted). The
seam must parse BEFORE first paint, not after the whole stream.
The fix7 lesson ("seam AFTER the last <style> block") was written for
plain overrides, where a later equal-specificity rule wins. These two
rules carry !important, and a grep of the portal proves NO competing
!important exists on `.enter` margin-top or `.fp-main-n` padding-top
(90 !important in the file — botbar, intel-board, misc — none on these
two properties), so order against later non-important rules is safe:
the seam goes right after the FIRST </style> (char ~565,543, in the head;
the base .enter rule sits at char ~10,764 inside that same first block),
parses before first paint, and wins everywhere. Same two rules, same
values. The probe's A section measures at bdPhone-ready as before — with
the seam in the head, first paint IS the settled state.
"""
import sys

BUILD = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/build-official.mjs'

def main():
    src = open(BUILD, encoding='utf-8').read()
    if 'fix17c-seam' in src:
        print('PATCH fix17c: already applied — refusing to double-patch')
        sys.exit(1)
    old1 = "if ((s.match(/<\\/body>/g) || []).length !== 1) throw new Error('FIX17: expected exactly one </body> in the assembled portal');"
    new1 = "const firstStyleClose17 = s.indexOf('</style>');\n  if (firstStyleClose17 < 0) throw new Error('FIX17: no </style> in the assembled portal');"
    old2 = "s = s.replace('</body>', seam17 + '</body>');"
    new2 = "s = s.slice(0, firstStyleClose17 + 8) + seam17 + s.slice(firstStyleClose17 + 8);"
    old3 = "Seam goes before </body> — AFTER the last <style> block (fix7 lesson) AND inside the body (FIX17b: a <style> between </body> and </html> is dropped by the HTML parser, proven by the first fix17 probe). No other rule moves. */"
    new3 = "Seam goes immediately after the FIRST </style> (FIX17c: the 47 MB portal streams slowly — readyState still 'loading' at ~41 MB parsed when bdPhone is set — so an end-of-file seam has not arrived at first paint; !important makes early placement order-safe, and a grep proves no competing !important on these two properties). No other rule moves. */"
    for old, new in ((old1, new1), (old2, new2), (old3, new3)):
        n = src.count(old)
        if n != 1:
            print('PATCH fix17c: anchor found %d times, expected 1 — writing NOTHING: %s' % (n, old[:70]))
            sys.exit(1)
        src = src.replace(old, new, 1)
    anchor = "/* FIX17 (2026-11-30) — idempotent Vault save + flag observability + entrance Enter clearance."
    assert src.count(anchor) == 1
    src = src.replace(anchor, anchor + " FIX17c seam relocation (see fix17c-seam.py).", 1)
    with open(BUILD, 'w', encoding='utf-8') as f:
        f.write(src)
    print('PATCH fix17c applied to build-official.mjs (seam after first </style>)')

if __name__ == '__main__':
    main()
