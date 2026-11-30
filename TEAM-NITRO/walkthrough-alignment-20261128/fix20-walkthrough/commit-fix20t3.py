#!/usr/bin/env python3
# File FIX20 lane files (Team 3 fix20 rebase round) to branch
# walkthrough-official-20261127. portal.html (47 MB) + worker-consolidated.js
# (47 MB) + staged copies are NOT filed: the blobs API 422s them
# ("input too large") — proven in fix1. They are REBUILDABLE: the fix19t3
# base portal (sha be30354c..., in the fix19t3 record/commit 2919fc6a) +
# patch-fix20t3.py + build-worker-official.mjs ARE filed, and the rebuild
# was proven byte-identical by the maker (47,004,272 B, sha 4efaa14b...).
# The commit message is read from /tmp/fix20t3-commit-msg.txt.
import json, subprocess, sys, os
GH = '/home/hatch/workspace/custom-connectors/custom.legacy-github/bin/gh-app-api'
REPO = 'SoulSchoolAcademy/NayaPOWER'
BRANCH = 'walkthrough-official-20261127'
ROUND = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix20-walkthrough/'
ROUND_DIR = 'TEAM-NITRO/walkthrough-alignment-20261128/fix20-walkthrough/'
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
    (ROUND + 'MAKER-REPORT-FIX20.md', ROUND_DIR + 'MAKER-REPORT-FIX20.md'),
    (ROUND + 'clean-build/build-worker-official.mjs', ROUND_DIR + 'clean-build/build-worker-official.mjs'),
    (ROUND + 'patch-fix20t3.py', ROUND_DIR + 'patch-fix20t3.py'),
    (ROUND + 'patch-fix20b.py', ROUND_DIR + 'patch-fix20b.py'),
    (ROUND + 'deploy-fix20t3.py', ROUND_DIR + 'deploy-fix20t3.py'),
    (ROUND + 'commit-fix20t3.py', ROUND_DIR + 'commit-fix20t3.py'),
    (ROUND + 'pi-file-fix20-maker.py', ROUND_DIR + 'pi-file-fix20-maker.py'),
    (ROUND + 'evidence/deploy-fix20t3-receipt.json', ROUND_DIR + 'evidence/deploy-fix20t3-receipt.json'),
    (ROUND + 'evidence/s11-fix20t3.txt', ROUND_DIR + 'evidence/s11-fix20t3.txt'),
    (ROUND + 'evidence-chk/probe-fix20-verify.cjs', ROUND_DIR + 'evidence-chk/probe-fix20-verify.cjs'),
    (ROUND + 'evidence-chk/probe-fix20-baseq.cjs', ROUND_DIR + 'evidence-chk/probe-fix20-baseq.cjs'),
    (ROUND + 'evidence-chk/probe-fix20-guard.cjs', ROUND_DIR + 'evidence-chk/probe-fix20-guard.cjs'),
    (ROUND + 'evidence-chk/probe-fix20-w1scroll.cjs', ROUND_DIR + 'evidence-chk/probe-fix20-w1scroll.cjs'),
    (ROUND + 'evidence-chk/probe-fix20-w1diag.cjs', ROUND_DIR + 'evidence-chk/probe-fix20-w1diag.cjs'),
]
head = api('GET', '/repos/%s/git/refs/heads/%s' % (REPO, BRANCH))
parent = head['object']['sha']
print('branch head:', parent)
base_commit = api('GET', '/repos/%s/git/commits/%s' % (REPO, parent))
base_tree = base_commit['tree']['sha']
print('base tree:', base_tree)
entries = []
blobs = {}
for local, repo_path in FILES:
    if not os.path.exists(local):
        print('SKIP (missing):', local)
        continue
    print('blob', repo_path, os.path.getsize(local), 'B...', flush=True)
    sha = blob_for(local)
    print('  ->', sha)
    blobs[repo_path] = sha
    entries.append({'path': repo_path, 'mode': '100644', 'type': 'blob', 'sha': sha})
open('/tmp/fix20t3-tree.json', 'w').write(json.dumps({'base_tree': base_tree, 'tree': entries}))
tree = api('POST', '/repos/%s/git/trees' % REPO, '/tmp/fix20t3-tree.json')
print('tree:', tree['sha'])
msg = open('/tmp/fix20t3-commit-msg.txt', encoding='utf-8').read()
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
receipt = {'commit': commit['sha'], 'tree': tree['sha'], 'parent': parent,
           'branch': BRANCH, 'repo': REPO, 'blobs': blobs}
with open(ROUND + 'evidence/commit-fix20t3-receipt.json', 'w') as f:
    json.dump(receipt, f, indent=1)
print('COMMIT DONE', commit['sha'])
