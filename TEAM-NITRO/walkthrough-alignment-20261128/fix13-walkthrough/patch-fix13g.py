#!/usr/bin/env python3
"""fix13g — Q22/Q23 placeholder clip (eye-walk defect, proven by the
chk13f probe screenshot at 390x844).
The stand input's placeholder "Where you stand, in your own words"
(34 chars) renders clipped to "Where you stand, in your own own" —
the tail "words" is cut off at the field's edge. The field's label
already says "Where you stand", so the placeholder shortens to
"In your own words" (17 chars, fits with room). Exactly-once anchor.
This is the ONLY clip-risk placeholder in the walk (audit: all other
text placeholders are <=30 chars and render whole).
"""
LANE = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/'

def patch(path, old, new, name):
    t = open(path, encoding='utf-8', errors='ignore').read()
    n = t.count(old)
    assert n == 1, '%s: anchor count %d (expected 1) in %s' % (name, n, path)
    open(path, 'w', encoding='utf-8').write(t.replace(old, new, 1))
    print('patched %s: %s' % (path.split('/')[-1], name))

patch(LANE + 'steps.js',
      '"ph":"Where you stand, in your own words"',
      '"ph":"In your own words"',
      'g-stand-placeholder-unclipped')
print('fix13g patch complete')
