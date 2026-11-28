# File FIX8 (small files + rebuild inputs) to branch walkthrough-official-20261127.
# Blobs via gh-app-api ONLY, base64 piped (no multi-MB JSON staged to disk).
# portal.html (47 MB) + worker-consolidated.js (47 MB) are NOT filed: the blobs
# API 422s them ("input too large") — proven in fix1. They are REBUILDABLE:
# portal-v1.html + build scripts + phone parts + the 14 pictures ARE filed
# here, and the rebuild was proven byte-identical (portal d48ae1a7...,
# worker 931949ee...). Parent = current branch head.
# The commit message is read from /tmp/fix8-commit-msg.txt (written by the
# maker after the live probe, so the message carries the real probe results).
import json, subprocess, sys, os
GH = '/home/hatch/workspace/custom-connectors/custom.legacy-github/bin/gh-app-api'
REPO = 'SoulSchoolAcademy/NayaPOWER'
BRANCH = 'walkthrough-official-20261127'
DIR = 'TEAM-NITRO/walkthrough-official-20261127/fix8/maker/'
LANE = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/'
def api(method, path, body=None):
    args = [GH, method, path]
    if body is not None:
        args.append('@' + body)
    out = subprocess.run(args, capture_output=True, text=True, timeout=300)
    if out.returncode != 0:
        print('API FAIL', method, path, out.stdout[:500], out.stderr[:500]); sys.exit(1)
    return json.loads(out.stdout)
def blob_for(local):
    cmd = ("base64 -w0 %s | jq -Rs '{content: ., encoding: \"base64\"}' | %s POST /repos/%s/git/blobs @/dev/stdin" % (local, GH, REPO))
    out = subprocess.run(['bash', '-c', cmd], capture_output=True, text=True, timeout=300)
    if out.returncode != 0:
        print('BLOB FAIL', local, out.stdout[:500], out.stderr[:500]); sys.exit(1)
    return json.loads(out.stdout)['sha']
FILES = ['portal-v1.html', 'identity.html', 'identity-consolidated.html', 'worker-meta.json', 'sw.js',
 'build-official.mjs', 'build-worker-official.mjs', 'commit-fix8.py',
 'phone-section3.html', 'phone-style3.html', 'phone-script3.html', 'steps.js', 'engine.js',
 'media/1_THE_VAULT.jpg', 'media/2_HOW_WE_SNYC.jpg', 'media/3_NANOVERSE.jpg',
 'media/4_HOW_IT_WORKS.jpg', 'media/5_SMART_VAULT.jpg', 'media/6_AUTO_MATCH.jpg',
 'media/7_AUTO_ORGINIZED.jpg',
 'media/a3/a3903dafe3e9ee81ac66c6bb14104fdffcd7483550bd521a141f1c1ea6e538c4.png',
 'media/c0/c017eea7acbc2527b07efa2e61e9233bd0fb61f793b45882c7a867c562a0a8b7.png',
 'media/77/7702f98780b5dec46e146997451f61a4172de44cd93dee9fe6ccf1da37a882da.png',
 'media/f0/f0e21717d412807e5ad25bc58ded1b38be42a1b5f872ae27688c5c7daf1dfcef.png',
 'media/b6/b6cfaacab406f5213c1893c6f305b1f910dc1428a78dcb413004e335b7db4bb2.png',
 'media/42/4248188b4ea181ac848b727c30c7671c5243006cda8f62935241fcf2c2a5dae7.png',
 'media/fa/fa45cb8958e4aa3832c2622936988e8955e620a4c40264a0cd5fc5d940f86cfb.png', 'media/ball-n.webp',
 'MAKER-REPORT.md',
 'evidence/probe-fix8.py', 'evidence/probe-fix8a.py', 'evidence/probe-fix8a.log',
 'evidence/probe-fix8b.py', 'evidence/probe-fix8b.log', 'evidence/probe-fix8c.py', 'evidence/probe-fix8c.log',
 'evidence/fix8-390-portal.png', 'evidence/fix8-390-portal-nametyped.png', 'evidence/fix8-390-cert.png',
 'evidence/fix8-390-walk-start.png', 'evidence/fix8-390-favorites.png', 'evidence/fix8-390-city-gold.png',
 'evidence/fix8-390-reveal-goal.png', 'evidence/fix8-390-reveal-promise.png', 'evidence/fix8-390-reveal-promise-bottom.png',
 'evidence/fix8-390-reveal-gift.png', 'evidence/fix8-390-reveal-benefit.png', 'evidence/fix8-390-reveal-benefit-bottom.png',
 'evidence/fix8-390-reveal-unique.png', 'evidence/fix8-390-reveal-unique-bottom.png', 'evidence/fix8-390-reveal-work.png',
 'evidence/fix8-390-guide-goal.png', 'evidence/fix8-390-end.png', 'evidence/fix8-1440-end.png']
head = api('GET', '/repos/%s/git/refs/heads/%s' % (REPO, BRANCH))
parent = head['object']['sha']
print('branch head:', parent)
base_commit = api('GET', '/repos/%s/git/commits/%s' % (REPO, parent))
base_tree = base_commit['tree']['sha']
print('base tree:', base_tree)
entries = []
for f in FILES:
    p = LANE + f
    if not os.path.exists(p):
        print('SKIP (missing):', f)
        continue
    print('blob', f, os.path.getsize(p), 'B...', flush=True)
    sha = blob_for(p)
    print('  ->', sha)
    entries.append({'path': DIR + f, 'mode': '100644', 'type': 'blob', 'sha': sha})
open('/tmp/fix8-tree.json', 'w').write(json.dumps({'base_tree': base_tree, 'tree': entries}))
tree = api('POST', '/repos/%s/git/trees' % REPO, '/tmp/fix8-tree.json')
print('tree:', tree['sha'])
msg = open('/tmp/fix8-commit-msg.txt', encoding='utf-8').read()
import tempfile
with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, dir='/tmp') as tf:
    json.dump({'message': msg, 'tree': tree['sha'], 'parents': [parent]}, tf)
    tfpath = tf.name
commit = api('POST', '/repos/%s/git/commits' % REPO, tfpath)
print('commit:', commit['sha'])
with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, dir='/tmp') as tf2:
    json.dump({'sha': commit['sha'], 'force': False}, tf2)
    tfpath2 = tf2.name
ref = api('PATCH', '/repos/%s/git/refs/heads/%s' % (REPO, BRANCH), tfpath2)
print('ref updated:', ref['object']['sha'])
print('COMMIT DONE', commit['sha'])
