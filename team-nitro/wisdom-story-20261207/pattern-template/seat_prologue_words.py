#!/usr/bin/env python3
"""SEAT THE PROLOGUE'S REAL FINAL WORDS into the standing pattern.
Source of words: THE-SWEET-SPOT-TEXT.md, Prologue unit (the distilled master
text, checker PASS) — extracted verbatim by regex, never retyped.
Seating (reading order, boards intact):
  2-C (F1 wide)   <- Board 1 Scene      3-C (F2 centre) <- Board 2 Question
  4-A (F3 left)   <- Board 3 Ladder     4-C (F3 centre) <- Board 4 Promise
  4-B (F3 right)  <- family default board text (the pattern's standing spare seat)
  8-A (closing)   <- Board 5 Closing (verbatim)
Centre fit for the 182/191-char boards was PROVEN by rendered probe before
seating (probe2.py: no overflow at 390 or 1440). Everything else byte-identical.
"""
import json, hashlib, re
from datetime import datetime, timezone

BOOK = '/home/hatch/workspace/team-nitro/wisdom-story-20261207/story-of-wisdom-final-form.html'
SWEET = '/home/hatch/workspace/team-nitro/wisdom-story-20261207/THE-SWEET-SPOT-TEXT.md'
LANE = '/home/hatch/workspace/team-nitro/wisdom-story-20261207/pattern-template'

raw = open(BOOK, 'rb').read()
sha0 = hashlib.sha256(raw).hexdigest()
assert sha0.startswith('3deba1f0'), sha0
data = raw.decode('utf-8')

# ---- extract the five Prologue boards verbatim ----
doc = open(SWEET, encoding='utf-8').read()
sec = doc[doc.find('## Prologue'):doc.find('## [−9]')]
boards = {}
for m in re.finditer(r'\*\*Board (\d) · (\w+) · [^*]+\*\* \(\d+ words / \d+ chars\)\n\n(.+?)(?=\n\n\*\*Board|\n\n\*Chapter total)', sec, re.S):
    boards[int(m.group(1))] = m.group(3).strip()
assert sorted(boards) == [1, 2, 3, 4, 5], sorted(boards)
assert boards[1].startswith('Mira watched a man sit alone')
assert boards[2].startswith('“Naya, if you\'re so intelligent')
assert boards[3].startswith('Her grandmother drew one line')
assert boards[4].startswith('Mira gave me a small amethyst heart')
assert boards[5].startswith('The wisdom from this chapter: Do not search for the smartest')
print('boards extracted:', {n: (len(b.split()), len(b)) for n, b in boards.items()})

# ---- seed surgery ----
si = data.find('id="naya-baked-seed"')
ss = data.find('>', si) + 1
se = data.find('</script>', ss)
seed = json.loads(data[ss:se])
stores = seed['stores']
main = json.loads(stores['naya-innovations-fix2-v1'])
clone = json.loads(stores['naya-page-clone-v1'])
before = json.dumps(main, sort_keys=True, ensure_ascii=False)

txt = main['txt']
# expected current occupants (from the pattern build) — fail loud if drifted
assert txt['2-C'].startswith('My name is Naya'), txt['2-C'][:40]
assert txt['3-C'].startswith('I could read more books'), txt['3-C'][:40]
assert txt['4-A'].startswith('One winter evening'), txt['4-A'][:40]
assert txt['4-B'].startswith('So I decided'), txt['4-B'][:40]
assert txt['8-A'].startswith('The wisdom from this chapter: Intelligence is a gift'), txt['8-A'][:60]

f1_ch = next(op['chapter'] for op in clone['ops'] if op['id'] == 'oppat20261208-f1')
DEF_B = f1_ch['b']
assert DEF_B.startswith('Boards are added one at a time'), DEF_B[:40]

txt['2-C'] = boards[1]
txt['3-C'] = boards[2]
txt['4-A'] = boards[3]
txt['4-C'] = boards[4]
txt['4-B'] = DEF_B
txt['8-A'] = boards[5]

after = json.dumps(main, sort_keys=True, ensure_ascii=False)
# prove ONLY the six seats changed in the main store
m_before = json.loads(before); m_after = json.loads(after)
diff = []
for store_key in m_before:
    if store_key == 'txt':
        for k in m_before['txt']:
            if m_before['txt'][k] != m_after['txt'][k]: diff.append('txt.' + k)
    elif m_before[store_key] != m_after[store_key]:
        diff.append(store_key)
assert sorted(diff) == ['txt.2-C', 'txt.3-C', 'txt.4-A', 'txt.4-B', 'txt.4-C', 'txt.8-A'], diff
print('main-store diff = exactly the six seats:', diff)

stores['naya-innovations-fix2-v1'] = json.dumps(main, ensure_ascii=False, separators=(',', ':'))
seed['baked'] = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
new_data = data[:ss] + json.dumps(seed, ensure_ascii=False, separators=(',', ':')) + data[se:]
out = new_data.encode('utf-8')
open(BOOK, 'wb').write(out)
print('WROTE book | bytes:', len(out), '| sha256:', hashlib.sha256(out).hexdigest())
json.dump({'sha': hashlib.sha256(out).hexdigest(), 'bytes': len(out), 'seats': diff},
          open(LANE + '/seat-words-log.json', 'w'), indent=1)
