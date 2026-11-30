#!/usr/bin/env python3
# File FIX17 (build inputs + round record) to branch walkthrough-official-20261127.
# ALSO files FIX16: fix16 was never committed (its commit-fix16.py was never
# run), so this commit carries the fix16 lane files too — build-official.mjs
# now carries FIX16+FIX17, and the fix16 reports/scripts are part of the
# lineage. portal.html (47 MB) + worker-consolidated.js (47 MB) + staged
# copies are NOT filed: the blobs API 422s them ("input too large") —
# proven in fix1. They are REBUILDABLE: portal-v1.html + build scripts +
# phone parts + the pictures ARE filed, and the rebuild was proven
# byte-identical by the maker (fix17: 47,000,857 B, sha b820af16...).
# Adapted from fix13's commit-fix13.py. Blobs via gh-app-api ONLY, base64 piped
# (no multi-MB JSON staged to disk). portal.html (47 MB) + worker-consolidated.js
# (47 MB) + staged copies are NOT filed: the blobs API 422s them ("input too
# large") — proven in fix1. They are REBUILDABLE: portal-v1.html + build scripts
# + phone parts + the pictures ARE filed, and the rebuild was proven
# byte-identical by the maker (46,998,195 B, sha 8a8478d1...).
# FIX17 changes build-official.mjs only (saveWalkToVault replaced in place
# with the idempotent fix17 version + FIX17 block with the entrance seam).
# portal-v1.html is UNCHANGED (sha pin held).
# The commit message is read from /tmp/fix17-commit-msg.txt (written by the
# maker after the live probe, so the message carries the real probe results).
import json, subprocess, sys, os
GH = '/home/hatch/workspace/custom-connectors/custom.legacy-github/bin/gh-app-api'
REPO = 'SoulSchoolAcademy/NayaPOWER'
BRANCH = 'walkthrough-official-20261127'
MAKER = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/'
CLEAN_BUILD = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix17-walkthrough/clean-build/'  # FIX18: clean fix17 build script (FIX18-free, sha 1ba5cbb9...)
MAKER_DIR = 'TEAM-NITRO/walkthrough-official-20261127/fix8/maker/'
ROUND = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix17-walkthrough/'
ROUND16 = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix16-walkthrough/'
ROUND18 = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix18-walkthrough/'
ROUND18_DIR = 'TEAM-NITRO/walkthrough-alignment-20261128/fix18-walkthrough/'
ROUND_DIR = 'TEAM-NITRO/walkthrough-alignment-20261128/fix17-walkthrough/'
ROUND16_DIR = 'TEAM-NITRO/walkthrough-alignment-20261128/fix16-walkthrough/'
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
    (CLEAN_BUILD + 'build-official.mjs', MAKER_DIR + 'build-official.mjs'),  # FIX18 (commit fix): the CLEAN copy, NOT the shared file (shared now also carries the living-orb seat's FIX18/FIX18B blocks)
    (ROUND + 'patch-fix17.py', ROUND_DIR + 'patch-fix17.py'),
    (ROUND + 'fix17b-seam.py', ROUND_DIR + 'fix17b-seam.py'),
    (ROUND + 'fix17c-seam.py', ROUND_DIR + 'fix17c-seam.py'),
    (ROUND + 'deploy-fix17.py', ROUND_DIR + 'deploy-fix17.py'),
    (ROUND + 'kill-fix16-link.py', ROUND_DIR + 'kill-fix16-link.py'),
    (ROUND + 'commit-fix17.py', ROUND_DIR + 'commit-fix17.py'),
    (ROUND18 + 'commit-fix17-clean.py', ROUND18_DIR + 'commit-fix17-clean.py'),
    (ROUND + 'MAKER-REPORT-FIX17.md', ROUND_DIR + 'MAKER-REPORT-FIX17.md'),
    (ROUND + 'evidence/deploy-fix17-receipt.json', ROUND_DIR + 'evidence/deploy-fix17-receipt.json'),
    (ROUND + 'evidence/s11-fix17.txt', ROUND_DIR + 'evidence/s11-fix17.txt'),
    (ROUND + 'evidence/vault-readback-fix17chk1.json', ROUND_DIR + 'evidence/vault-readback-fix17chk1.json'),
    (ROUND + 'evidence/build-fix17.log', ROUND_DIR + 'evidence/build-fix17.log'),
    (ROUND + 'evidence-chk/chk17-probe.py', ROUND_DIR + 'evidence-chk/chk17-probe.py'),
    (ROUND + 'evidence-chk/chk17-run.log', ROUND_DIR + 'evidence-chk/chk17-run.log'),
    (ROUND16 + 'patch-fix16.py', ROUND16_DIR + 'patch-fix16.py'),
    (ROUND16 + 'deploy-fix16.py', ROUND16_DIR + 'deploy-fix16.py'),
    (ROUND16 + 'kill-fix15-link.py', ROUND16_DIR + 'kill-fix15-link.py'),
    (ROUND16 + 'commit-fix16.py', ROUND16_DIR + 'commit-fix16.py'),
    (ROUND16 + 'MAKER-REPORT.md', ROUND16_DIR + 'MAKER-REPORT.md'),
    (ROUND16 + 'evidence/deploy-fix16-receipt.json', ROUND16_DIR + 'evidence/deploy-fix16-receipt.json'),
    (ROUND16 + 'evidence/s11-fix16.txt', ROUND16_DIR + 'evidence/s11-fix16.txt'),
    (ROUND16 + 'evidence/vault-readback-fix16chk1.json', ROUND16_DIR + 'evidence/vault-readback-fix16chk1.json'),
    (ROUND16 + 'evidence-chk/chk16-probe.py', ROUND16_DIR + 'evidence-chk/chk16-probe.py'),
    (ROUND16 + 'evidence-chk/chk16-run.log', ROUND16_DIR + 'evidence-chk/chk16-run.log'),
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
open('/tmp/fix17-tree.json', 'w').write(json.dumps({'base_tree': base_tree, 'tree': entries}))
tree = api('POST', '/repos/%s/git/trees' % REPO, '/tmp/fix17-tree.json')
print('tree:', tree['sha'])
msg = open('/tmp/fix17-commit-msg.txt', encoding='utf-8').read()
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
