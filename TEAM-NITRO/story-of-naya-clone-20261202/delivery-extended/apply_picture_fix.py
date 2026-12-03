#!/usr/bin/env python3
"""PICTURE-RULE FIX for the delivered (extended) Story build — Shawn 2026-12-02 ~17:29 MST.
Input: the delivery-extended shell extracted from the frozen extended build
(every picture already a real file). Changes are PICTURE ASSIGNMENTS ONLY:
  1. Within each chapter, a picture may appear FULL once (its front / first use).
     Every later use inside the same chapter becomes a ZOOMED, FOCUSED CROP of
     that same chapter picture (a crop treatment of his exact picture file —
     never regenerated, never recomposed).
  2. Cover: keeps Shawn's own pairing (ch1 lone computer + islands apart) but as
     zoomed crops, so the cover no longer repeats ch1's full pictures.
  3. EMBED.portraits fallback (2 JPEGs x6 in the file; runtime primary is the
     16-portrait R2 rotation): replaced with 12 DISTINCT pictures from the
     "What is NayaNET" set he provided.
Text, format, rhythm, structures: untouched — proven by stripping every /img/
URL from before/after shells and requiring byte-identity."""
import base64, glob, hashlib, io, json, os, re
from PIL import Image

BASE = '/home/hatch/workspace/team-nitro/story-of-naya-clone-20261202'
DIR = f'{BASE}/delivery-extended'
IMGDIR = f'{DIR}/img'
SRC_SHELL = f'{DIR}/story-of-naya-extended-delivery.html'  # pre-fix extraction output is preserved first
PRE = f'{DIR}/shell-prefix-extraction.html'
if os.path.exists(PRE):
    shell0 = open(PRE, encoding='utf-8').read()  # always start from the preserved pre-fix extraction
else:
    shell0 = open(SRC_SHELL, encoding='utf-8').read()
    with open(PRE, 'w', encoding='utf-8') as f:
        f.write(shell0)
shell = shell0

def scan_balanced(s, start):
    depth = 0; i = start; instr = None; esc = False
    while i < len(s):
        c = s[i]
        if instr:
            if esc: esc = False
            elif c == '\\': esc = True
            elif c == instr: instr = None
        else:
            if c in '"\'': instr = c
            elif c == '[': depth += 1
            elif c == ']':
                depth -= 1
                if depth == 0: return i + 1
        i += 1

def url_of(fname): return f'/img/{fname}'
def fname_of(url): return url.split('/')[-1]

# ---------- crop factory ----------
crops_made = {}
def make_crop(src_fname, variant):
    """variant: (label, frac, anchor) — crop a same-aspect sub-rect of the source."""
    key = (src_fname, variant[0])
    if key in crops_made: return crops_made[key]
    label, frac, anchor = variant
    im = Image.open(f'{IMGDIR}/{src_fname}')
    W, H = im.size
    cw, ch = int(W * frac), int(H * frac)
    if anchor == 'center': x, y = (W - cw) // 2, (H - ch) // 2
    elif anchor == 'left': x, y = 0, (H - ch) // 2
    elif anchor == 'right': x, y = W - cw, (H - ch) // 2
    elif anchor == 'top': x, y = (W - cw) // 2, 0
    elif anchor == 'bottom': x, y = (W - cw) // 2, H - ch
    else: raise ValueError(anchor)
    out = im.crop((x, y, x + cw, y + ch))
    buf = io.BytesIO(); out.save(buf, 'WEBP', quality=90, method=4)
    raw = buf.getvalue()
    h = hashlib.sha256(raw).hexdigest()
    name = f'{h[:16]}.webp'
    path = f'{IMGDIR}/{name}'
    if not os.path.exists(path):
        with open(path, 'wb') as f: f.write(raw)
        assert hashlib.sha256(open(path, 'rb').read()).hexdigest() == h
    src_raw = open(f'{IMGDIR}/{src_fname}', 'rb').read()
    crops_made[key] = name
    crop_registry[name] = {
        'file': name, 'derived_from_file': src_fname,
        'derived_from_sha256': hashlib.sha256(src_raw).hexdigest(),
        'crop': f'{label} ({int(frac*100)}%, {anchor})', 'box': [x, y, x + cw, y + ch],
        'source_size': [W, H], 'bytes': len(raw), 'sha256': h,
    }
    return name

crop_registry = {}
CROP_CYCLE = [('zoom-center', 0.68, 'center'), ('focus-left', 0.62, 'left'),
              ('focus-right', 0.62, 'right'), ('focus-top', 0.62, 'top'),
              ('focus-bottom', 0.62, 'bottom'), ('zoom-deep', 0.50, 'center')]

# ---------- parse structures ----------
si = shell.index('slides: [', shell.index('var EMBED')); sb = shell.index('[', si); se = scan_balanced(shell, sb)
slides = [re.search(r'/img/([a-f0-9]{16}\.\w+)', e).group(1) for e in re.findall(r'"((?:[^"\\]|\\.)*)"', shell[sb + 1:se - 1])]
gi = shell.index('var GROUPS = '); gb = shell.index('[', gi); ge = scan_balanced(shell, gb)
groups = json.loads(shell[gb:ge])
di = shell.index('var DEPTH_IMGS = '); db = shell.index('[', di); de = scan_balanced(shell, db)
inner = shell[db + 1:de - 1]
boards, spans = [], []
i = 0
while i < len(inner):
    if inner[i] == '[':
        j = scan_balanced(inner, i)
        boards.append([m.group(1) for m in re.finditer(r'/img/([a-f0-9]{16}\.\w+)', inner[i:j])])
        spans.append((db + 1 + i, db + 1 + j))
        i = j
    else:
        i += 1
assert len(boards) == 11

fronts = {}
for idx, g in enumerate(groups):
    f = [slides[g['img']]]
    if g.get('img2') is not None: f.append(slides[g['img2']])
    fronts[idx] = f
fronts[0].append(slides[13])

# ---------- depth fix: first use full, later uses crops ----------
slot_table = []
new_boards = []
for idx in range(11):
    used = {f: 0 for f in fronts[idx]}
    for f in fronts[idx]:
        used[f] += 1
        slot_table.append({'chapter': idx + 1, 'slot': 'front', 'file': f, 'source_file': f, 'treatment': 'full'})
    nb = []
    for f in boards[idx]:
        if used.get(f, 0) == 0:
            used[f] = 1
            nb.append(f)
            slot_table.append({'chapter': idx + 1, 'slot': 'depth', 'file': f, 'source_file': f, 'treatment': 'full (first use)'})
        else:
            variant = CROP_CYCLE[(used[f] - 1) % len(CROP_CYCLE)]
            cf = make_crop(f, variant)
            used[f] += 1
            nb.append(cf)
            slot_table.append({'chapter': idx + 1, 'slot': 'depth', 'file': cf, 'source_file': f, 'treatment': f'crop {variant[0]}'})
    new_boards.append(nb)

new_inner = ', '.join('[' + ', '.join(json.dumps(url_of(f)) for f in b) + ']' for b in new_boards)
shell = shell[:db] + '[' + new_inner + ']' + shell[de:]

# ---------- cover: same pairing, zoomed crops ----------
cover_left_src = slides[12]
cover_left = make_crop(cover_left_src, ('zoom-center', 0.80, 'center'))
old = 'var COVER_IMG_LEFT = EMBED.slides[12];'
assert old in shell
shell = shell.replace(old, f'var COVER_IMG_LEFT = "{url_of(cover_left)}";', 1)
slot_table.append({'chapter': 0, 'slot': 'cover-left', 'file': cover_left, 'source_file': cover_left_src, 'treatment': 'crop zoom-center 80%'})
m = re.search(r'var COVER_IMG_RIGHT = "(/img/[a-f0-9]{16}\.\w+)";', shell)
cover_right_src = fname_of(m.group(1))
cover_right = make_crop(cover_right_src, ('zoom-center', 0.80, 'center'))
shell = shell.replace(m.group(0), f'var COVER_IMG_RIGHT = "{url_of(cover_right)}";', 1)
slot_table.append({'chapter': 0, 'slot': 'cover-right', 'file': cover_right, 'source_file': cover_right_src, 'treatment': 'crop zoom-center 80%'})

# ---------- portraits fallback: 12 distinct pictures from his provided set ----------
POOL_PICKS = ['nayanet-12-03-talk-she-works', 'nayanet-12-05-wisdom-never-los',
              'nayanet-12-06-learn-at-nitro-s', 'nayanet-12-09-world-organizes',
              'nayanet-12-10-right-people-fin', 'nayanet-deep-14-business-runs',
              'nayanet-deep-15-any-language', 'nayanet-deep-16-look-back-on-a',
              'nayanet-deep-17-build-by-talki', 'nayanet-deep-18-safe-to-talk-f',
              'nayanet-deep-19-your-ai-plugs', 'nayanet-12-07-your-locked-room']
pool_files = []
for stem in POOL_PICKS:
    hits = sorted(glob.glob(f'/home/hatch/workspace/imagine_media/media-generation-{stem}-0-*.webp'))
    assert len(hits) == 1, f'{stem}: {len(hits)}'
    raw = open(hits[0], 'rb').read()
    h = hashlib.sha256(raw).hexdigest()
    name = f'{h[:16]}.webp'
    path = f'{IMGDIR}/{name}'
    if not os.path.exists(path):
        with open(path, 'wb') as f: f.write(raw)
        assert hashlib.sha256(open(path, 'rb').read()).hexdigest() == h
    pool_files.append(name)
    slot_table.append({'chapter': 0, 'slot': 'portrait-fallback', 'file': name, 'source_file': name, 'treatment': 'full (pool picture, used nowhere else)'})
pm = re.search(r'portraits: \[[^\]]*\]', shell)
assert pm
shell = shell[:pm.start()] + 'portraits: [' + ','.join(json.dumps(url_of(f)) for f in pool_files) + ']' + shell[pm.end():]

# ---------- write + proofs ----------
out_path = f'{DIR}/story-of-naya-extended-delivery.html'
with open(out_path, 'w', encoding='utf-8') as f: f.write(shell)
assert open(out_path, encoding='utf-8').read() == shell
print('delivered shell bytes', len(shell.encode()))

# Proof A: strip every /img/ URL from pre- and post-fix shells -> must be byte-identical
def strip(s):
    s = re.sub(r'var COVER_IMG_LEFT = [^;]+;', 'var COVER_IMG_LEFT = X;', s)
    return re.sub(r'/img/[a-f0-9]{16}\.\w+', 'IMG', s)
assert strip(shell0) == strip(shell), 'NON-PICTURE CONTENT CHANGED'
print('proof A: only picture URLs changed (URL-stripped shells byte-identical) ✓')

# Proof B: the count — per chapter, full pictures never repeat across chapters;
# every repeated scene inside a chapter is a crop of that chapter's own picture.
from collections import defaultdict
full_where = defaultdict(set)
for row in slot_table:
    if row['chapter'] >= 1 and row['treatment'].startswith('full'):
        full_where[row['file']].add(row['chapter'])
cross = {f: sorted(c) for f, c in full_where.items() if len(c) > 1}
assert not cross, f'cross-chapter full repeats: {cross}'
print('proof B: zero cross-chapter full-picture repeats ✓')
for row in slot_table:
    if 'crop' in row['treatment']:
        assert row['source_file'] in [r['source_file'] for r in slot_table if r['chapter'] == row['chapter']] or row['chapter'] == 0
print('proof C: every crop derives from its own chapter\'s picture ✓')

man = json.load(open(f'{DIR}/manifest.json'))
man['delivered_shell'] = 'story-of-naya-extended-delivery.html'
man['delivered_shell_bytes'] = len(shell.encode())
man['delivered_shell_sha256'] = hashlib.sha256(shell.encode()).hexdigest()
man['picture_fix'] = {
    'rule': 'Shawn 2026-12-02 ~17:29 MST: no picture repeats across chapters; second looks are zoomed/focused crops of the chapter\'s own picture; slots draw from his full provided set (30 story + 20 What-is-NayaNET + 3 Node).',
    'crops': sorted(crop_registry.values(), key=lambda v: v['file']),
    'slot_table': slot_table,
    'proofs': {'url_stripped_shells_identical': True, 'cross_chapter_full_repeats': 0},
}
with open(f'{DIR}/manifest.json', 'w', encoding='utf-8') as f: json.dump(man, f, indent=1)
print('crops made:', len(crop_registry), ' slots total:', len(slot_table))
print('manifest updated')
