#!/usr/bin/env python3
"""PATTERN TEMPLATE LANE — restructure ONLY the Prologue unit of the staged book
into Shawn's breathing pattern:
  announcement (kept) -> F1 tt-right (1/3 img + 2/3 text) -> F2 img.text.img ->
  F3 text.text.text -> F4 text.img.text -> F5 text.img.text -> F6 text.img.text ->
  closing wisdom board (content kept, layout thirds as it effectively renders today).
Six mock images in the six image seats. Every other unit's data identical, shifted +3.
Plus: harvest the fixed master's TT GEOMETRY css block verbatim (true 2:1 flex).
"""
import json, hashlib, io, base64, sys
from datetime import datetime, timezone
from PIL import Image, ImageDraw, ImageFilter

BOOK = '/home/hatch/workspace/team-nitro/wisdom-story-20261207/story-of-wisdom-final-form.html'
MASTER = '/home/hatch/workspace/team-nitro/page-system-20261206/clone-rebuild-20261206/work/page.html'
LANE = '/home/hatch/workspace/team-nitro/wisdom-story-20261207/pattern-template'

data = open(BOOK, encoding='utf-8').read()
orig_sha = hashlib.sha256(open(BOOK, 'rb').read()).hexdigest()
assert orig_sha.startswith('7af075ba'), orig_sha

# ---------- extract seed ----------
si = data.find('id="naya-baked-seed"')
seed_start = data.find('>', si) + 1
seed_end = data.find('</script>', seed_start)
seed = json.loads(data[seed_start:seed_end])
stores = seed['stores']
main = json.loads(stores['naya-innovations-fix2-v1'])
clone = json.loads(stores['naya-page-clone-v1'])
audio_raw = stores['naya-page-audio-v1']  # kept byte-identical

# ---------- base GROUPS ----------
k = data.find('GROUPS = [')
depth = 0; i = k + len('GROUPS = '); start = i; in_str = False; esc = False
while i < len(data):
    ch = data[i]
    if in_str:
        if esc: esc = False
        elif ch == '\\': esc = True
        elif ch == '"': in_str = False
    else:
        if ch == '"': in_str = True
        elif ch == '[': depth += 1
        elif ch == ']':
            depth -= 1
            if depth == 0: break
    i += 1
base_groups = json.loads(data[start:i + 1])
assert len(base_groups) == 11

def simulate(groups0, ops):
    groups = list(groups0)
    for op in ops:
        at = max(0, min(op['at'], len(groups)))
        if op['pos'] == 'delete':
            if at < len(groups): groups.pop(at)
            continue
        ch = op.get('chapter')
        if not ch: continue
        if op['pos'] == 'replace': groups[at] = ch
        else: groups.insert(at, ch)
    return groups

old_ops = clone['ops']
old_final = simulate(base_groups, old_ops)
ann_idx_old = sorted(int(x) for x in clone['ann'].keys())
# ground truth checks
assert len(old_final) == 102, len(old_final)
assert [n for n, g in enumerate(old_final) if isinstance(g, dict) and g.get('announce')] == ann_idx_old, ann_idx_old
assert old_final[0]['t'] == 'Invitation'
assert [old_final[n].get('layout') for n in (1, 2, 3, 4, 5)] == ['full', 'thirds', 'thirds', 'thirds', 'tt-left']
assert old_final[6]['t'] == 'Choosing Harm' and old_final[101]['t'] == 'Epilogue'
print('OLD simulation matches ground truth: 102 groups, ann at', ann_idx_old[:3], '...')

# ---------- mock images ----------
def mock(top, bottom, glow=(212, 175, 55)):
    W, H = 720, 1280
    img = Image.new('RGB', (W, H))
    px = img.load()
    for y in range(H):
        f = y / (H - 1)
        c = tuple(int(top[c] + (bottom[c] - top[c]) * f) for c in range(3))
        for x in range(0, W, 4):
            for dx in range(4):
                px[x + dx, y] = c
    ov = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(ov)
    d.ellipse([-260, -340, 380, 300], fill=110)  # gold glow, top-left (the one light source)
    ov = ov.filter(ImageFilter.GaussianBlur(140))
    gold = Image.new('RGB', (W, H), glow)
    img = Image.composite(gold, img, ov.point(lambda a: a // 3))
    buf = io.BytesIO(); img.save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()

PALETTES = [
    ((42, 22, 80), (18, 8, 31)),    # deep violet
    ((29, 20, 64), (13, 7, 22)),    # indigo night
    ((51, 18, 74), (22, 10, 36)),   # plum
    ((36, 22, 64), (14, 8, 25)),    # aubergine
    ((26, 35, 80), (10, 13, 31)),   # twilight indigo
    ((58, 17, 96), (26, 11, 46)),   # royal purple
]
mocks = [mock(t, b) for t, b in PALETTES]
print('mock sizes (chars):', [len(m) for m in mocks])

# ---------- new ops ----------
base_ch = old_ops[19]['chapter']       # a Prologue frame chapter (family defaults)
closing_ch = old_ops[22]['chapter']    # the Prologue closing chapter
DEF_A, DEF_B = base_ch['a'], base_ch['b']

def frame_op(fid, at, layout, src):
    ch = dict(src); ch['layout'] = layout
    return {'id': fid, 'pos': 'after', 'at': at, 'chapter': ch}

new_ops = list(old_ops[:19])  # 18 deletes + announcement op (index 18), untouched
new_ops.append(frame_op('oppat20261208-f1', 2, 'tt-right', base_ch))
new_ops.append(frame_op('oppat20261208-f2', 3, 'thirds', base_ch))
new_ops.append(frame_op('oppat20261208-f3', 4, 'thirds', base_ch))
new_ops.append(frame_op('oppat20261208-f4', 5, 'thirds', base_ch))
new_ops.append(frame_op('oppat20261208-f5', 6, 'thirds', base_ch))
new_ops.append(frame_op('oppat20261208-f6', 7, 'thirds', base_ch))
closing_op = {'id': old_ops[22]['id'], 'pos': 'after', 'at': 8,
              'chapter': dict(closing_ch, layout='thirds')}
new_ops.append(closing_op)
for op in old_ops[23:]:
    assert op['at'] >= 6, op
    new_ops.append(dict(op, at=op['at'] + 3))
assert len(new_ops) == len(old_ops) + 3

new_final = simulate(base_groups, new_ops)
assert len(new_final) == 105, len(new_final)
assert new_final[1] == old_final[1]                       # announcement identical
assert [new_final[n].get('layout') for n in range(2, 8)] == ['tt-right', 'thirds', 'thirds', 'thirds', 'thirds', 'thirds']
assert new_final[8]['t'] == old_final[5]['t'] and new_final[8]['a'] == old_final[5]['a'] \
    and new_final[8]['b'] == old_final[5]['b'] and new_final[8]['layout'] == 'thirds'
for n in range(6, 102):
    assert new_final[n + 3] == old_final[n], f'group mismatch at old index {n}'
ann_idx_new = [n for n, g in enumerate(new_final) if isinstance(g, dict) and g.get('announce')]
assert ann_idx_new == [1] + [x + 3 for x in ann_idx_old if x >= 6], ann_idx_new
print('NEW simulation verified: 105 groups; Prologue = ann + F1..F6 + closing; all later groups identical, +3')

# ---------- stores ----------
txt, img, behind = main['txt'], main['img'], main['behind']

def slide_of(key):
    return int(key.rsplit('-', 1)[0])

def shift_map(m, is_behind=False):
    out = {}
    for kk, vv in m.items():
        n = int(kk) if is_behind else slide_of(kk)
        if 2 <= n <= 5: continue          # Prologue body seats are rebuilt below
        out[str(n + 3) if is_behind else (f"{n + 3}-{kk.rsplit('-', 1)[1]}")] = vv if n >= 6 else vv
        if n < 6: out[kk] = vv            # slides 0,1 keep their keys
    return out

# rebuild carefully (the helper above double-writes for n>=6; do it explicitly instead)
def rebuild(m, is_behind=False):
    out = {}
    for kk, vv in m.items():
        n = int(kk) if is_behind else slide_of(kk)
        if 2 <= n <= 5: continue
        if n >= 6:
            out[str(n + 3) if is_behind else f"{n + 3}-{kk.rsplit('-', 1)[1]}"] = vv
        else:
            out[kk] = vv
    return out

txt_new = rebuild(txt)
img_new = rebuild(img)
behind_new = rebuild(behind, is_behind=True)

# Prologue text seats (reading order preserved; defaults = the family's own board texts)
txt_new['2-C'] = txt['2-A']   # F1 wide seat  <- old frame-1 board 1
txt_new['3-C'] = txt['2-B']   # F2 centre    <- old frame-1 board 2
txt_new['4-A'] = txt['3-C']   # F3 left      <- old frame-2 centre
txt_new['4-B'] = txt['4-C']   # F3 right     <- old frame-3 centre
txt_new['4-C'] = DEF_A        # F3 centre    (explicit entry: even-index centre needs a txt seat to render text)
txt_new['6-A'] = DEF_A        # F5 left      (explicit entries: even-index side seats need txt seats to render text)
txt_new['6-B'] = DEF_B        # F5 right
txt_new['8-A'] = txt['5-A']   # closing left  (verbatim)
txt_new['8-B'] = txt['5-B']   # closing right (verbatim — the empty panel, as today)
# F4 (idx5) and F6 (idx7) side seats carry no entries -> the group default texts render, as on any fresh board.

# Prologue image seats: six mocks in the pattern's six image seats; closing keeps its real image
img_new['2-A'] = mocks[0]     # F1 one-third image
img_new['3-A'] = mocks[1]     # F2 left image
img_new['3-B'] = mocks[2]     # F2 right image
img_new['5-C'] = mocks[3]     # F4 centre image
img_new['6-C'] = mocks[4]     # F5 centre image
img_new['7-C'] = mocks[5]     # F6 centre image
img_new['8-C'] = img['5-C']   # closing image (verbatim)

for n in range(2, 9):
    behind_new[str(n)] = []

ann_new = {}
for kk, vv in clone['ann'].items():
    n = int(kk)
    ann_new[str(n + 3) if n >= 6 else kk] = vv
assert sorted(int(x) for x in ann_new.keys()) == ann_idx_new

main['txt'], main['img'], main['behind'] = txt_new, img_new, behind_new
clone['ops'], clone['ann'] = new_ops, ann_new
stores['naya-innovations-fix2-v1'] = json.dumps(main, ensure_ascii=False, separators=(',', ':'))
stores['naya-page-clone-v1'] = json.dumps(clone, ensure_ascii=False, separators=(',', ':'))
stores['naya-page-audio-v1'] = audio_raw
seed['baked'] = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
seed_json = json.dumps(seed, ensure_ascii=False, separators=(',', ':'))
assert '</script' not in seed_json.lower()
import re
assert not re.search(r'\(\d+\s*words?\s*/\s*\d+\s*characters?\)', seed_json)

new_data = data[:seed_start] + seed_json + data[seed_end:]

# ---------- CSS harvest: the fixed master's TT GEOMETRY block, verbatim ----------
mdata = open(MASTER, encoding='utf-8').read()
ms = mdata.find('/* TT GEOMETRY')
mend = mdata.find('\n}\n', mdata.find('@media (min-width:901px){', ms)) + 3
tt_block = mdata[ms:mend]
assert 'flex:2 1 0' in tt_block and tt_block.rstrip().endswith('}')
anchor = '#slideMain.arr-full .pm-art{flex:1 1 auto}'
assert new_data.count(anchor) == 1
new_data = new_data.replace(anchor, anchor + '\n' + tt_block, 1)
print('TT GEOMETRY block harvested verbatim (%d chars)' % len(tt_block))

out = new_data.encode('utf-8')
open(BOOK, 'wb').write(out)
print('WROTE', BOOK)
print('bytes:', len(out), 'sha256:', hashlib.sha256(out).hexdigest())
print('old bytes:', len(data.encode('utf-8')), 'old sha256:', orig_sha)
log = {'new_sha': hashlib.sha256(out).hexdigest(), 'new_bytes': len(out),
       'ann_new': ann_idx_new, 'tt_block': tt_block}
json.dump(log, open(LANE + '/build-log.json', 'w'), indent=1)
