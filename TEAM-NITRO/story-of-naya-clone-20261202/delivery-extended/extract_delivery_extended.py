#!/usr/bin/env python3
"""DELIVERY-ONLY transform of story-of-naya-extended.html (the frozen whole-story build).
Same method as ../delivery/extract_delivery.py: decode every inline data-URI image
to its own file (byte-identical), replace each data URI in the shell with /img/<sha16>.<ext>.
Nothing else changes. Round-trip substitution must reproduce the source byte-for-byte."""
import base64, glob, hashlib, json, os, re

BASE = '/home/hatch/workspace/team-nitro/story-of-naya-clone-20261202'
SRC = f'{BASE}/extended/story-of-naya-extended.html'
OUTDIR = f'{BASE}/delivery-extended'
IMGDIR_OUT = f'{OUTDIR}/img'
os.makedirs(IMGDIR_OUT, exist_ok=True)

src = open(SRC, encoding='utf-8').read()
src_bytes = src.encode('utf-8')
src_sha = hashlib.sha256(src_bytes).hexdigest()
print('source bytes', len(src_bytes), 'sha256', src_sha)

EXT = {'image/webp': 'webp', 'image/png': 'png', 'image/jpeg': 'jpg'}
pat = re.compile(r'data:(image/[a-zA-Z0-9.+-]+);base64,([A-Za-z0-9+/=]+)')
files = {}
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
        back = open(path, 'rb').read()
        assert hashlib.sha256(back).hexdigest() == h, f'write verify failed: {name}'
        files[h] = {'file': name, 'mime': mime, 'bytes': len(raw), 'sha256': h, 'occurrences': 0}
    files[h]['occurrences'] += 1
    return f'/img/{files[h]["file"]}'

shell = pat.sub(repl, src)
shell_bytes = shell.encode('utf-8')
shell_path = f'{OUTDIR}/story-of-naya-extended-delivery.html'
with open(shell_path, 'w', encoding='utf-8') as f:
    f.write(shell)
assert open(shell_path, encoding='utf-8').read() == shell, 'shell write verify failed'
print('occurrences replaced', occurrences)
print('unique images', len(files))
print('shell bytes', len(shell_bytes), 'sha256', hashlib.sha256(shell_bytes).hexdigest())
assert len(shell_bytes) < 1_000_000, 'shell over 1MB!'
assert 'data:image' not in shell and 'base64' not in shell, 'a data URI survived!'

# Round-trip: URLs back to data URIs must reproduce the source byte-for-byte.
rt = shell
for h, info in files.items():
    raw = open(f"{IMGDIR_OUT}/{info['file']}", 'rb').read()
    uri = f"data:{info['mime']};base64," + base64.b64encode(raw).decode()
    rt = rt.replace(f"/img/{info['file']}", uri)
assert rt == src, 'ROUND-TRIP FAILED: shell is not the frozen extended build'
print('round-trip: byte-identical to frozen extended build ✓')

# Picture proofs: the 30 story pictures + the 3 Node pictures must be among the files.
IMGDIR = '/home/hatch/workspace/imagine_media'
proof = []
def prove(label, pattern):
    hits = sorted(glob.glob(pattern))
    assert len(hits) == 1, f'{label}: {len(hits)} hits'
    raw = open(hits[0], 'rb').read()
    h = hashlib.sha256(raw).hexdigest()
    ok = h in files
    proof.append({'picture': label, 'source_file': os.path.basename(hits[0]), 'bytes': len(raw),
                  'sha256': h, 'extracted_as': files[h]['file'] if ok else None, 'byte_identical': ok})
    assert ok, f'{label} NOT among extracted images'
for c in range(1, 11):
    for i in range(1, 4):
        prove(f'story ch{c}-{i}', f'{IMGDIR}/media-generation-story-ch{c}-{i}-*.webp')
for n, slug in [(1, 'your-locked-room'), (2, 'matrix-of-vaults'), (3, 'your-world-day-by')]:
    prove(f'node-{n}', f'{IMGDIR}/media-generation-story-node-{n}-{slug}-*.webp')
print('all 33 pictures (30 story + 3 Node) proven byte-identical ✓')

# Cross-check against the extended seat's own img/ folder: same picture set?
their = {}
their_dir = f'{BASE}/extended/img'
for name in sorted(os.listdir(their_dir)):
    raw = open(f'{their_dir}/{name}', 'rb').read()
    their[hashlib.sha256(raw).hexdigest()] = name
mine = set(files.keys())
print('their img files:', len(their), ' my unique images:', len(mine))
print('hashes only in mine:', sorted(h[:12] for h in mine - set(their.keys())))
print('hashes only in theirs:', sorted(h[:12] for h in set(their.keys()) - mine))

manifest = {
    'source': 'extended/story-of-naya-extended.html',
    'source_bytes': len(src_bytes), 'source_sha256': src_sha,
    'shell': 'story-of-naya-extended-delivery.html',
    'shell_bytes': len(shell_bytes), 'shell_sha256': hashlib.sha256(shell_bytes).hexdigest(),
    'round_trip_byte_identical': True,
    'data_uri_occurrences_replaced': occurrences,
    'unique_images': len(files),
    'images_total_bytes': sum(v['bytes'] for v in files.values()),
    'images': sorted(files.values(), key=lambda v: v['file']),
    'picture_proof_33': proof,
    'extended_seat_img_set_compare': {
        'their_files': len(their),
        'only_in_mine': sorted(mine - set(their.keys())),
        'only_in_theirs': sorted(set(their.keys()) - mine),
        'their_names_by_hash': their,
    },
}
with open(f'{OUTDIR}/manifest.json', 'w', encoding='utf-8') as f:
    json.dump(manifest, f, indent=1)
print('manifest written')
