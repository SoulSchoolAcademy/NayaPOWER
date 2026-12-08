#!/usr/bin/env python3
"""THE SAVED TEMPLATE SET (Shawn's orders 2026-12-08 ~08:46-08:56 MST):
(1) CHAPTER-PATTERN-TEMPLATE.html — the standalone clonable copy of the pattern
    unit, standing in the story folder: COVER (image.text.image) -> chapter
    announcement -> the breathing pattern F1..F6 -> closing, all seats carrying
    neutral citizen placeholders + mock images. Built from the book's own file
    (same machinery, same family media) with ONLY the seed + title replaced.
(2) ENDING-BLOCK.html — the Ending block in three formats (one-third primary,
    two-thirds, full) as Smart Blocks in the template master's block family:
    the master's own CSS harvested whole; the block's line, button label and
    link are editable fields (data attributes), nothing hard-coded.
(3) CHAPTER-PATTERN-TEMPLATE.json extended with the family + registration, and
    CHAPTER-PATTERN.md updated (dual identity: book chapter pattern AND the
    Add a Story starting template).
"""
import json, hashlib, io, base64, re
from datetime import datetime, timezone
from PIL import Image, ImageDraw, ImageFilter

STORY = '/home/hatch/workspace/team-nitro/wisdom-story-20261207'
BOOK = STORY + '/story-of-wisdom-final-form.html'
MASTER = '/home/hatch/workspace/team-nitro/page-system-20261206/clone-rebuild-20261206/work/page.html'
LANE = STORY + '/pattern-template'
TPL = STORY + '/CHAPTER-PATTERN-TEMPLATE.html'

raw = open(BOOK, 'rb').read()
sha0 = hashlib.sha256(raw).hexdigest()
assert sha0.startswith('a466b2ff'), sha0
data = raw.decode('utf-8')

si = data.find('id="naya-baked-seed"')
ss = data.find('>', si) + 1
se = data.find('</script>', ss)
seed = json.loads(data[ss:se])
stores = seed['stores']
main = json.loads(stores['naya-innovations-fix2-v1'])
clone = json.loads(stores['naya-page-clone-v1'])
assert main['depth'] == {} and main['vid'] == {}
assert len(clone['added']) == 5

# ---------- base GROUPS + simulate (same replay semantics as the book build) ----------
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

book_ops = clone['ops']
deletes = book_ops[:18]                       # the book's own 18 deletes, verbatim
ann_ch = next(op['chapter'] for op in book_ops if (op.get('chapter') or {}).get('announce'))
f_ch = {op['id']: op['chapter'] for op in book_ops if op['id'].startswith('oppat20261208-')}
closing_ch = next(op['chapter'] for op in book_ops if op['id'] == 'opmxee84ba-4')
DEF = {'a': f_ch['oppat20261208-f1']['a'], 'b': f_ch['oppat20261208-f1']['b'], 'd': f_ch['oppat20261208-f1']['d']}

# ---------- mocks: the book's six + three fresh from the same generator ----------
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
    d.ellipse([-260, -340, 380, 300], fill=110)
    ov = ov.filter(ImageFilter.GaussianBlur(140))
    gold = Image.new('RGB', (W, H), glow)
    img = Image.composite(gold, img, ov.point(lambda a: a // 3))
    buf = io.BytesIO(); img.save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()

book_img = main['img']
mocks = {
    '2-A': book_img['2-A'], '3-A': book_img['3-A'], '3-B': book_img['3-B'],
    '5-C': book_img['5-C'], '6-C': book_img['6-C'], '7-C': book_img['7-C'],
    '0-A': mock((46, 24, 88), (20, 10, 34)),
    '0-B': mock((33, 22, 70), (15, 9, 26)),
    '8-C': mock((54, 20, 84), (24, 11, 40)),
}

# ---------- template ops ----------
NAME = "Your Story's Name"
CHNAME = 'Your Chapter Name'
ANN = {'level': 'Chapter One',
       'hook': 'Your chapter hook — the one line that makes a reader stop, and stay.',
       'name': CHNAME,
       'nutshell': 'Your chapter in one sentence: what it is about, and why it matters.'}

def chapter(src, layout, t, **over):
    ch = dict(src); ch['layout'] = layout; ch['t'] = t
    ch.update(over)
    return ch

ops = list(deletes)
ops.append({'id': 'optpl20261208-del0', 'pos': 'delete', 'at': 0})
ops.append({'id': 'optpl20261208-cover', 'pos': 'after', 'at': 0,
            'chapter': chapter(f_ch['oppat20261208-f2'], 'thirds', NAME)})
ann_t = chapter(ann_ch, 'full', CHNAME, announce=ANN, a=DEF['a'], b=DEF['b'], d=DEF['d'])
ops.append({'id': 'optpl20261208-ann', 'pos': 'after', 'at': 1, 'chapter': ann_t})
for n, fid in enumerate(['f1', 'f2', 'f3', 'f4', 'f5', 'f6']):
    src = f_ch[f'oppat20261208-{fid}']
    ops.append({'id': f'optpl20261208-{fid}', 'pos': 'after', 'at': 2 + n,
                'chapter': chapter(src, src['layout'], CHNAME)})
ops.append({'id': 'optpl20261208-closing', 'pos': 'after', 'at': 8,
            'chapter': chapter(closing_ch, 'thirds', CHNAME)})

final = simulate(base_groups, ops)
assert len(final) == 9, len(final)
assert [g.get('layout') for g in final] == ['thirds', 'full', 'tt-right', 'thirds', 'thirds', 'thirds', 'thirds', 'thirds', 'thirds'], [g.get('layout') for g in final]
assert [n for n, g in enumerate(final) if g.get('announce')] == [1]
print('template simulation: 9 slide stations — cover, announcement, F1..F6, closing (plus the family cover screen before them)')

# ---------- template seat stores ----------
SIDE = 'A text board — about forty words fit on a side board like this one.'
BESIDE = 'Words beside a picture — about forty words fit here.'
SAYING = "Your story's opening line goes here."
txt = {
    'cover-saying': SAYING,
    '0-C': NAME,
    '2-C': 'Your chapter opens here. This wide two-thirds board holds about a hundred words at full power — write the opening of your chapter here, then tap forward.',
    '3-C': 'Your words between two pictures — about twenty words fit here.',
    '4-A': SIDE,
    '4-C': 'A text board — about twenty words fit in the middle.',
    '4-B': SIDE,
    '5-A': BESIDE, '5-B': BESIDE,
    '6-A': BESIDE, '6-B': BESIDE,
    '7-A': BESIDE, '7-B': BESIDE,
    '8-A': "The wisdom from this chapter: your chapter's one wisdom line goes here — the line your reader carries away.",
    '8-B': '',
}
img = {
    'cover-img': mocks['0-A'], 'cover-img-r': mocks['0-B'],
    '0-A': mocks['0-A'], '0-B': mocks['0-B'],
    '2-A': mocks['2-A'],
    '3-A': mocks['3-A'], '3-B': mocks['3-B'],
    '5-C': mocks['5-C'], '6-C': mocks['6-C'], '7-C': mocks['7-C'],
    '8-C': mocks['8-C'],
}
behind = {str(n): [] for n in range(9)}

main_t = dict(main)
main_t['txt'], main_t['img'], main_t['behind'] = txt, img, behind
clone_t = dict(clone)
clone_t['ops'] = ops
clone_t['ann'] = {'1': ANN}
stores_t = dict(stores)
stores_t['naya-innovations-fix2-v1'] = json.dumps(main_t, ensure_ascii=False, separators=(',', ':'))
stores_t['naya-page-clone-v1'] = json.dumps(clone_t, ensure_ascii=False, separators=(',', ':'))
seed_t = dict(seed)
seed_t['stores'] = stores_t
seed_t['baked'] = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
tpl_data = data[:ss] + json.dumps(seed_t, ensure_ascii=False, separators=(',', ':')) + data[se:]

old_title = '<title>The Story of the Wisdom Ladder — Christmas 2026</title>'
assert tpl_data.count(old_title) == 1
tpl_data = tpl_data.replace(old_title, '<title>Add a Story — The Chapter Pattern Template</title>', 1)
# neutralize the static cover screen (the family's cover: image . saying . image)
masthead = '<span class="np-tag">THE STORY OF THE WISDOM LADDER — CHRISTMAS 2026</span>'
assert tpl_data.count(masthead) == 1
tpl_data = tpl_data.replace(masthead, '<span class="np-tag">YOUR STORY\'S NAME</span>', 1)
saying_html = '<p class="cover-saying">&ldquo;What If You Were Given the Most Valuable Wisdom in the World?&rdquo;</p>'
assert tpl_data.count(saying_html) == 1
tpl_data = tpl_data.replace(saying_html, '<p class="cover-saying">&ldquo;Your story\'s opening line goes here.&rdquo;</p>', 1)
cover_station = '<div class="pm-cap"><div class="station">INVITATION</div></div>'
assert tpl_data.count(cover_station) == 1
tpl_data = tpl_data.replace(cover_station, '<div class="pm-cap"><div class="station">COVER</div></div>', 1)
print('static cover neutralized: masthead, saying, station label')
out = tpl_data.encode('utf-8')
open(TPL, 'wb').write(out)
print('WROTE', TPL, '| bytes:', len(out), '| sha256:', hashlib.sha256(out).hexdigest())

# ---------- ENDING-BLOCK.html: the master's CSS harvested whole ----------
mdata = open(MASTER, encoding='utf-8').read()
styles = re.findall(r'<style[^>]*>(.*?)</style>', mdata, re.S)
master_css = '\n'.join(styles)
assert '.naya-btn{' in master_css and '.pm-art-frame{' in master_css
print('master css harvested:', len(master_css), 'chars from', len(styles), 'style blocks')

LINE = 'Learn. Create. Connect. And grow with us.'
HOUSE = 'https://nayanet.app/'

def ending_block(size, seat_note):
    return f'''<div class="ending-block" data-smart-block="ending" data-size="{size}" data-line="{LINE}" data-button-label="Join" data-link="{HOUSE}">
  <p class="ending-line" data-edit-field="line">{LINE}</p>
  <a class="naya-btn ending-join" data-edit-field="link" href="{HOUSE}"><span data-edit-field="buttonLabel">Join</span></a>
  <p class="ending-note">{seat_note}</p>
</div>'''

ending_html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<meta name="color-scheme" content="dark" />
<title>Ending Block — Smart Block Library (one-third · two-thirds · full)</title>
<style>
{master_css}
</style>
<style>
/* LANE PREVIEW CHROME — only the stage that presents the blocks; the blocks
   themselves are pure family: graphite board values from .pm-art-frame,
   the button is the family's own .naya-btn. */
body{{margin:0;padding:28px 18px 60px;}}
.eb-stage{{max-width:1180px;margin:0 auto 44px;}}
.eb-label{{font:600 13px/1.4 system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#c9a86a;margin:0 0 12px;}}
.eb-row{{display:flex;gap:14px;align-items:stretch;}}
.eb-seat{{flex:1 1 0;min-width:0;}}
.eb-seat-wide{{flex:2 1 0;min-width:0;}}
.eb-full{{flex:1 1 0;min-width:0;}}
.eb-plain{{height:100%;box-sizing:border-box;border-radius:18px;background:#07070a;box-shadow:0 42px 90px rgba(0,0,0,.78),0 12px 28px rgba(0,0,0,.55);display:flex;align-items:center;justify-content:center;padding:26px;color:#8f8a7d;font:500 15px/1.5 system-ui,sans-serif;text-align:center;}}
.ending-block{{height:100%;box-sizing:border-box;border-radius:18px;background:#07070a;box-shadow:0 42px 90px rgba(0,0,0,.78),0 12px 28px rgba(0,0,0,.55);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:20px;padding:34px 26px;text-align:center;}}
.ending-line{{margin:0;font:600 clamp(19px,2.4vw,27px)/1.35 Georgia,'Times New Roman',serif;color:#f4efe4;}}
.ending-note{{margin:0;font:400 12.5px/1.5 system-ui,sans-serif;color:#8f8a7d;max-width:44ch;}}
@media (max-width:700px){{ .eb-row{{flex-direction:column;}} }}
</style>
</head>
<body>
<div class="eb-stage">
  <p class="eb-label">Ending Block — One-Third (the primary format)</p>
  <div class="eb-row">
    <div class="eb-seat"><div class="eb-plain">Your story board</div></div>
    <div class="eb-seat">{ending_block('one-third', 'Stands in one third of a row, at the end of a story.')}</div>
    <div class="eb-seat"><div class="eb-plain">Your story board</div></div>
  </div>
</div>
<div class="eb-stage">
  <p class="eb-label">Ending Block — Two-Thirds</p>
  <div class="eb-row">
    <div class="eb-seat"><div class="eb-plain">Your story board</div></div>
    <div class="eb-seat-wide">{ending_block('two-thirds', 'Stands in the wide two-thirds seat, at the end of a story.')}</div>
  </div>
</div>
<div class="eb-stage">
  <p class="eb-label">Ending Block — Full Page</p>
  <div class="eb-row">
    <div class="eb-full">{ending_block('full', 'Stands alone on a full page, at the end of a story.')}</div>
  </div>
</div>
</body>
</html>
'''
open(LANE + '/ENDING-BLOCK.html', 'w', encoding='utf-8').write(ending_html)
print('WROTE ENDING-BLOCK.html | bytes:', len(ending_html.encode('utf-8')))

# ---------- registration: extend the JSON ----------
reg = json.load(open(LANE + '/CHAPTER-PATTERN-TEMPLATE.json'))
reg['identity'] = {
    'book': "The chapter pattern of The Story of the Wisdom Ladder (Prologue unit, staged at wisdomladder.nayanet.app).",
    'citizen': "The ADD A STORY starting template (Shawn's ruling 2026-12-08 ~08:47 MST): click Add a Story and the story starts in this pattern — every block changeable, deletable, addable, movable; a starting point, not a cage.",
    'standaloneFile': 'CHAPTER-PATTERN-TEMPLATE.html (story folder root) — the pattern unit standing alone: cover + announcement + F1..F6 + closing, neutral placeholders, mock images.',
}
reg['family'] = {
    'cover': {
        'name': 'Story Cover',
        'arrangement': 'IMAGE · TEXT · IMAGE — the page family\'s own cover screen: two one-third images flanking a middle text board; the name of the book stands in the masthead above the board, the story\'s opening line is the board\'s saying',
        'seats': {'cover-img (img store)': 'left image (mock in the template)', 'cover-saying (txt store)': 'the middle board — the opening line; the book\'s name rides the masthead (np-tag)', 'cover-img-r (img store)': 'right image (mock in the template)'},
        'inTheRun': 'The same arrangement opens the slide run as station 0 (thirds): img seats 0-A / 0-B, name board at txt 0-C.',
        'stands': 'The cover screen of CHAPTER-PATTERN-TEMPLATE.html — the first thing a reader sees, before the chapter pattern. Edited through the same doors as every board (the cover is the owner\'s first page in this family).',
    },
    'endingBlock': {
        'name': 'Ending block',
        'kind': 'Smart Block in the template master\'s block family (same graphite, same doors); file: pattern-template/ENDING-BLOCK.html',
        'formats': [
            {'size': 'one-third', 'primary': True, 'standsIn': 'one seat of a thirds row'},
            {'size': 'two-thirds', 'primary': False, 'standsIn': 'the wide seat of a two-thirds frame'},
            {'size': 'full', 'primary': False, 'standsIn': 'a full page'},
        ],
        'editableFields': {
            'line': {'default': LINE, 'door': "the block's own edit door (tap the block, edit the words in place)"},
            'buttonLabel': {'default': 'Join', 'door': "the block's own edit door"},
            'link': {'default': "the creator's own affiliate link — inserted when the block is added, swapped like an image through the same edit doors; on NayaNET's own stories the house link " + HOUSE,
                     'door': "the block's own edit door"},
        },
        'hardCoded': 'nothing — line, button label and link are all owner-editable fields; a citizen can point the button at their own website or social site instead of NayaNET',
        'libraryRegistration': {
            'library': "the page family's Smart Block library — the clone store's 'added' list in naya-page-clone-v1 (the same list that carries The Thirds Board, Two-Thirds Left, Two-Thirds Right, The Full Board), surfaced by the plus panel's Add Smart Block / Add a board doors",
            'entriesToAdd': [
                {'name': 'Ending Block — One-Third', 'size': 'one-third',
                 'libraryEntry': {'at': None, 'chapter': {'t': 'Ending Block', 'layout': 'thirds', 'block': {'type': 'ending', 'size': 'one-third', 'line': LINE, 'buttonLabel': 'Join', 'link': ''}}}},
                {'name': 'Ending Block — Two-Thirds', 'size': 'two-thirds',
                 'libraryEntry': {'at': None, 'chapter': {'t': 'Ending Block', 'layout': 'tt-right', 'block': {'type': 'ending', 'size': 'two-thirds', 'line': LINE, 'buttonLabel': 'Join', 'link': ''}}}},
                {'name': 'Ending Block — Full', 'size': 'full',
                 'libraryEntry': {'at': None, 'chapter': {'t': 'Ending Block', 'layout': 'full', 'block': {'type': 'ending', 'size': 'full', 'line': LINE, 'buttonLabel': 'Join', 'link': ''}}}},
            ],
            'phase5Wiring': 'Add the three entries to the master library list; the Add a Story and Add a Page template lists offer the Ending block beside the chapter pattern; Add Smart Block offers it anywhere a citizen builds. The block renderer reads chapter.block{type:ending} and renders the graphite board + .naya-btn from ENDING-BLOCK.html; the edit door edits line, buttonLabel and link in place.',
        },
    },
}
json.dump(reg, open(LANE + '/CHAPTER-PATTERN-TEMPLATE.json', 'w'), indent=1, ensure_ascii=False)
print('JSON extended: identity + family (cover + ending block registration)')
print('template sha256:', hashlib.sha256(out).hexdigest())
