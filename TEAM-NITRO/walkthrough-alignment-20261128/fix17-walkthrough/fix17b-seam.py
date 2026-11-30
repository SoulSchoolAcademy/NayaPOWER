#!/usr/bin/env python3
"""FIX17b — relocate the entrance-clearance seam from before </html> to
before </body> in build-official.mjs (FIX17 block).

ROOT CAUSE (found by the maker's own probe, 2026-11-30 ~19:30 UTC): the
first fix17 probe measured the entrance Enter clearance UNCHANGED at -2px
(button bottom 484 vs core bottom 482, identical to fix16). A live
diagnostic on the staged bytes proved why: `seamInDom: False` — the
`<style>` seam placed between `</body>` and `</html>` is DROPPED by the
HTML parser (the "after body" insertion mode ignores a <style> start tag
there), so the override rules never entered the DOM and the computed
margin-top stayed 6px / padding-top 10px. The fix7 lesson ("seam AFTER
the last <style> block") means after the last style block *inside* the
document — i.e. immediately before </body>, which is parsed as body
content and applies document-wide. Nothing else changes: same two rules,
same values, same assert. The killed first probe run (chk17, S + A + B
step 4) is discarded — its bytes are superseded; the full probe re-runs
on the rebuilt bytes with the same fresh identities.
"""
import sys

BUILD = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/build-official.mjs'

def main():
    src = open(BUILD, encoding='utf-8').read()
    if 'fix17b-seam' in src:
        print('PATCH fix17b: already applied — refusing to double-patch')
        sys.exit(1)
    old1 = "if ((s.match(/<\\/html>/g) || []).length !== 1) throw new Error('FIX17: expected exactly one </html> in the assembled portal');"
    new1 = "if ((s.match(/<\\/body>/g) || []).length !== 1) throw new Error('FIX17: expected exactly one </body> in the assembled portal');"
    old2 = "s = s.replace('</html>', seam17 + '</html>');"
    new2 = "s = s.replace('</body>', seam17 + '</body>');"
    old3 = "Seam goes before </html>, AFTER the last <style> block (fix7 lesson: an early seam loses to later equal-specificity rules). No other rule moves. */"
    new3 = "Seam goes before </body> — AFTER the last <style> block (fix7 lesson) AND inside the body (FIX17b: a <style> between </body> and </html> is dropped by the HTML parser, proven by the first fix17 probe). No other rule moves. */"
    for old, new in ((old1, new1), (old2, new2), (old3, new3)):
        n = src.count(old)
        if n != 1:
            print('PATCH fix17b: anchor found %d times, expected 1 — writing NOTHING: %s' % (n, old[:70]))
            sys.exit(1)
        src = src.replace(old, new, 1)
    # mark the correction in the block comment so the lineage is visible
    anchor = "/* FIX17 (2026-11-30) — idempotent Vault save + flag observability + entrance Enter clearance."
    assert src.count(anchor) == 1
    src = src.replace(anchor, anchor + " FIX17b seam relocation (see fix17b-seam.py).", 1)
    with open(BUILD, 'w', encoding='utf-8') as f:
        f.write(src)
    print('PATCH fix17b applied to build-official.mjs (seam </html> -> </body>)')

if __name__ == '__main__':
    main()
