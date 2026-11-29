#!/usr/bin/env python3
# File FIX11 (build inputs + round record) to branch walkthrough-official-20261127.
# Adapted from fix9's commit-fix9.py. Blobs via gh-app-api ONLY, base64 piped
# (no multi-MB JSON staged to disk). portal.html (47 MB) + worker-consolidated.js
# (47 MB) + staged copies are NOT filed: the blobs API 422s them ("input too
# large") — proven in fix1. They are REBUILDABLE: portal-v1.html + build scripts
# + phone parts + the pictures ARE filed, and the rebuild was proven
# byte-identical by the maker (47,428,030 B, sha 160f4fc0...).
# The commit message is read from /tmp/fix11-commit-msg.txt (written by the
# maker after the live probe, so the message carries the real probe results).
import json, subprocess, sys, os
GH = '/home/hatch/workspace/custom-connectors/custom.legacy-github/bin/gh-app-api'
REPO = 'SoulSchoolAcademy/NayaPOWER'
BRANCH = 'walkthrough-official-20261127'
MAKER = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/'
MAKER_DIR = 'TEAM-NITRO/walkthrough-official-20261127/fix8/maker/'
ROUND = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix11-walkthrough/'
ROUND_DIR = 'TEAM-NITRO/walkthrough-alignment-20261128/fix11-walkthrough/'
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
FILES = [
    (MAKER + 'phone-section3.html', MAKER_DIR + 'phone-section3.html'),
    (MAKER + 'phone-script3.html', MAKER_DIR + 'phone-script3.html'),
    (MAKER + 'phone-style3.html', MAKER_DIR + 'phone-style3.html'),
    (MAKER + 'build-official.mjs', MAKER_DIR + 'build-official.mjs'),
    (ROUND + 'patch-fix11.py', ROUND_DIR + 'patch-fix11.py'),
    (ROUND + 'kill-old-link.py', ROUND_DIR + 'kill-old-link.py'),
    (ROUND + 'commit-fix11.py', ROUND_DIR + 'commit-fix11.py'),
    (ROUND + 'MAKER-REPORT.md', ROUND_DIR + 'MAKER-REPORT.md'),
    (ROUND + 'CHECKER-REPORT.md', ROUND_DIR + 'CHECKER-REPORT.md'),
    (ROUND + 'evidence/chk11b-probe.py', ROUND_DIR + 'evidence/chk11b-probe.py'),
    (ROUND + 'evidence/chk11b-log.json', ROUND_DIR + 'evidence/chk11b-log.json'),
    (ROUND + 'evidence/chk11e-probe.py', ROUND_DIR + 'evidence/chk11e-probe.py'),
    (ROUND + 'evidence/chk11e-log.json', ROUND_DIR + 'evidence/chk11e-log.json'),
    (ROUND + 'evidence/chk11f-probe.py', ROUND_DIR + 'evidence/chk11f-probe.py'),
    (ROUND + 'evidence/chk11f-log.json', ROUND_DIR + 'evidence/chk11f-log.json'),
    (ROUND + 'evidence/chk11h-probe.py', ROUND_DIR + 'evidence/chk11h-probe.py'),
    (ROUND + 'evidence/chk11h-log.json', ROUND_DIR + 'evidence/chk11h-log.json'),
    (ROUND + 'evidence/chk11i-probe.py', ROUND_DIR + 'evidence/chk11i-probe.py'),
    (ROUND + 'evidence/chk11e-end-390.png', ROUND_DIR + 'evidence/chk11e-end-390.png'),
    (ROUND + 'evidence/chk11f-end-390.png', ROUND_DIR + 'evidence/chk11f-end-390.png'),
    (ROUND + 'evidence/chk11f-hub-390.png', ROUND_DIR + 'evidence/chk11f-hub-390.png'),
    (ROUND + 'evidence/chk11f-end-751x445.png', ROUND_DIR + 'evidence/chk11f-end-751x445.png'),
    (ROUND + 'evidence/chk11i-reveal-q26-bottom-390.png', ROUND_DIR + 'evidence/chk11i-reveal-q26-bottom-390.png'),
]
head = api('GET', '/repos/%s/git/refs/heads/%s' % (REPO, BRANCH))
parent = head['object']['sha']
print('branch head:', parent)
base_commit = api('GET', '/repos/%s/git/commits/%s' % (REPO, parent))
base_tree = base_commit['tree']['sha']
print('base tree:', base_tree)
entries = []
for local, repo_path in FILES:
    if not os.path.exists(local):
        print('SKIP (missing):', local)
        continue
    print('blob', repo_path, os.path.getsize(local), 'B...', flush=True)
    sha = blob_for(local)
    print('  ->', sha)
    entries.append({'path': repo_path, 'mode': '100644', 'type': 'blob', 'sha': sha})
open('/tmp/fix11-tree.json', 'w').write(json.dumps({'base_tree': base_tree, 'tree': entries}))
tree = api('POST', '/repos/%s/git/trees' % REPO, '/tmp/fix11-tree.json')
print('tree:', tree['sha'])
msg = open('/tmp/fix11-commit-msg.txt', encoding='utf-8').read()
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
