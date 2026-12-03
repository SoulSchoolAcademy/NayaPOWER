#!/usr/bin/env python3
"""DELIVERY-ONLY transform of story-of-naya-final.html.
Extracts every inline data-URI image to its own file (byte-identical decode),
replaces each data URI in the shell with /img/<sha16>.<ext>. Nothing else in
the shell changes: same text, same format, same rhythm — only delivery."""
import base64, hashlib, json, os, re, sys

BASE = '/home/hatch/workspace/team-nitro/story-of-naya-clone-20261202'
SRC = f'{BASE}/story-of-naya-final.html'
OUTDIR = f'{BASE}/delivery'
IMGDIR_OUT = f'{OUTDIR}/img'
os.makedirs(IMGDIR_OUT, exist_ok=True)

src = open(SRC, encoding='utf-8').read()
src_bytes = src.encode('utf-8')
print('source bytes', len(src_bytes), 'sha256', hashlib.sha256(src_bytes).hexdigest())

EXT = {'image/webp': 'webp', 'image/png': 'png', 'image/jpeg': 'jpg'}
pat = re.compile(r'data:(image/[a-zA-Z0-9.+-]+);base64,([A-Za-z0-9+/=]+)')

files = {}   # sha256 -> dict
occurrences = 0

def repl(m):
    global occurrences
    occurrences += 1
    mime, b64 = m.group(1), m.group(2)
    raw = base64.b64decode(b64)
    h = hashlib.sha256(raw).hexdigest()
    if h not in files:
        name = f'{h[:16]}.{EXT[mime]}'
        path = f'{IMGDIR_OUT}/{name}'
        with open(path, 'wb') as f:
            f.write(raw)
        # verify the write landed whole (EPERM flake discipline)
        back = open(path, 'rb').read()
        assert hashlib.sha256(back).hexdigest() == h, f'write verify failed: {name}'
        files[h] = {'file': name, 'mime': mime, 'bytes': len(raw), 'sha256': h, 'occurrences': 0}
    files[h]['occurrences'] += 1
    return f'/img/{files[h]["file"]}'

shell = pat.sub(repl, src)
shell_bytes = shell.encode('utf-8')
shell_path = f'{OUTDIR}/story-of-naya-delivery.html'
with open(shell_path, 'w', encoding='utf-8') as f:
    f.write(shell)
back = open(shell_path, encoding='utf-8').read()
assert back == shell, 'shell write verify failed'
print('occurrences replaced', occurrences)
print('unique images', len(files))
print('shell bytes', len(shell_bytes), 'sha256', hashlib.sha256(shell_bytes).hexdigest())
assert len(shell_bytes) < 1_000_000, 'shell over 1MB!'
assert 'data:image' not in shell, 'a data URI survived!'

# Prove the 30 proper story pictures are among the extracted files, byte-identical.
import glob
IMGDIR = '/home/hatch/workspace/imagine_media'
story_proof = []
for c in range(1, 11):
    for i in range(1, 4):
        hits = sorted(glob.glob(f'{IMGDIR}/media-generation-story-ch{c}-{i}-*.webp'))
        assert len(hits) == 1, f'ch{c}-{i}: {len(hits)} hits'
        raw = open(hits[0], 'rb').read()
        h = hashlib.sha256(raw).hexdigest()
        ok = h in files
        story_proof.append({'chapter_image': f'ch{c}-{i}', 'source_file': os.path.basename(hits[0]),
                            'bytes': len(raw), 'sha256': h, 'extracted_as': files[h]['file'] if ok else None,
                            'byte_identical': ok})
        assert ok, f'story image ch{c}-{i} NOT found among extracted images'
print('all 30 story images proven byte-identical to extracted files')

manifest = {
    'source': 'story-of-naya-final.html',
    'source_bytes': len(src_bytes),
    'source_sha256': hashlib.sha256(src_bytes).hexdigest(),
    'shell': 'story-of-naya-delivery.html',
    'shell_bytes': len(shell_bytes),
    'shell_sha256': hashlib.sha256(shell_bytes).hexdigest(),
    'data_uri_occurrences_replaced': occurrences,
    'unique_images': len(files),
    'images_total_bytes': sum(v['bytes'] for v in files.values()),
    'images': sorted(files.values(), key=lambda v: v['file']),
    'story_30_proof': story_proof,
}
with open(f'{OUTDIR}/manifest.json', 'w', encoding='utf-8') as f:
    json.dump(manifest, f, indent=1)
print('manifest written')
