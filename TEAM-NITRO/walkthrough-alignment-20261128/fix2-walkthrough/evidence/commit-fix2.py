# File FIX2 (walkthrough-alignment fix2) to branch walkthrough-official-20261127.
# Blobs via gh-app-api ONLY, base64 piped (no multi-MB JSON staged to disk).
# portal.html (47 MB) + worker-consolidated.js (47 MB) are NOT filed: the blobs
# API 422s them ("input too large") — proven in fix1. They are REBUILDABLE:
# portal-v1.html (pinned sha 88346f9d...) + build scripts + phone parts +
# engine.js + family-orb.css/.js ARE filed here, and the rebuild was proven
# byte-identical by the staged curl (portal 47,466,913 B sha 49acf6de...).
# Parent = current branch head (re-checked at runtime; expected FIX1
# 4e8ab05143b0dcc04494e56506fcfb42988a01b1). The commit message is read from
# evidence/fix2-commit-msg.txt (workspace path — /tmp was full).
import json, subprocess, sys
GH = '/home/hatch/workspace/custom-connectors/custom.legacy-github/bin/gh-app-api'
REPO = 'SoulSchoolAcademy/NayaPOWER'
BRANCH = 'walkthrough-official-20261127'
FIX8 = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/'
ALIGN = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix2-walkthrough/'
EV = ALIGN + 'evidence/'
# (local path, repo path)
FILES = [
    (FIX8 + 'phone-section3.html', 'TEAM-NITRO/walkthrough-official-20261127/fix8/maker/phone-section3.html'),
    (FIX8 + 'phone-script3.html', 'TEAM-NITRO/walkthrough-official-20261127/fix8/maker/phone-script3.html'),
    (FIX8 + 'phone-style3.html', 'TEAM-NITRO/walkthrough-official-20261127/fix8/maker/phone-style3.html'),
    (FIX8 + 'engine.js', 'TEAM-NITRO/walkthrough-official-20261127/fix8/maker/engine.js'),
    (FIX8 + 'build-official.mjs', 'TEAM-NITRO/walkthrough-official-20261127/fix8/maker/build-official.mjs'),
    (FIX8 + 'family-orb.css', 'TEAM-NITRO/walkthrough-official-20261127/fix8/maker/family-orb.css'),
    (FIX8 + 'family-orb.js', 'TEAM-NITRO/walkthrough-official-20261127/fix8/maker/family-orb.js'),
    (ALIGN + 'MAKER-REPORT-FIX2.md', 'TEAM-NITRO/walkthrough-alignment-20261128/fix2-walkthrough/MAKER-REPORT-FIX2.md'),
    (EV + 'build-fix2.log', 'TEAM-NITRO/walkthrough-alignment-20261128/fix2-walkthrough/evidence/build-fix2.log'),
    (EV + 'build-fix2-family.log', 'TEAM-NITRO/walkthrough-alignment-20261128/fix2-walkthrough/evidence/build-fix2-family.log'),
    (EV + 'build-worker-fix2-family.log', 'TEAM-NITRO/walkthrough-alignment-20261128/fix2-walkthrough/evidence/build-worker-fix2-family.log'),
    (EV + 'test-gohub-fix2.js', 'TEAM-NITRO/walkthrough-alignment-20261128/fix2-walkthrough/evidence/test-gohub-fix2.js'),
    (EV + 'test-gohub-fix2.out', 'TEAM-NITRO/walkthrough-alignment-20261128/fix2-walkthrough/evidence/test-gohub-fix2.out'),
    (EV + 'fix2-verify.txt', 'TEAM-NITRO/walkthrough-alignment-20261128/fix2-walkthrough/evidence/fix2-verify.txt'),
    (EV + 'fix2-verify-family.txt', 'TEAM-NITRO/walkthrough-alignment-20261128/fix2-walkthrough/evidence/fix2-verify-family.txt'),
    (EV + 'family-diff-proof.txt', 'TEAM-NITRO/walkthrough-alignment-20261128/fix2-walkthrough/evidence/family-diff-proof.txt'),
    (EV + 'hub-reader-patch-fix2.md', 'TEAM-NITRO/walkthrough-alignment-20261128/fix2-walkthrough/evidence/hub-reader-patch-fix2.md'),
    (EV + 'extract-family.js', 'TEAM-NITRO/walkthrough-alignment-20261128/fix2-walkthrough/evidence/extract-family.js'),
    (EV + 'apply-family-style.js', 'TEAM-NITRO/walkthrough-alignment-20261128/fix2-walkthrough/evidence/apply-family-style.js'),
    (EV + 'apply-family-script.js', 'TEAM-NITRO/walkthrough-alignment-20261128/fix2-walkthrough/evidence/apply-family-script.js'),
    (EV + 'apply-family-section.js', 'TEAM-NITRO/walkthrough-alignment-20261128/fix2-walkthrough/evidence/apply-family-section.js'),
    (EV + 'apply-family-build.js', 'TEAM-NITRO/walkthrough-alignment-20261128/fix2-walkthrough/evidence/apply-family-build.js'),
    (EV + 'fix1-to-fix2-section.diff', 'TEAM-NITRO/walkthrough-alignment-20261128/fix2-walkthrough/evidence/fix1-to-fix2-section.diff'),
    (EV + 'fix1-to-fix2-script.diff', 'TEAM-NITRO/walkthrough-alignment-20261128/fix2-walkthrough/evidence/fix1-to-fix2-script.diff'),
    (EV + 'fix1-to-fix2-style.diff', 'TEAM-NITRO/walkthrough-alignment-20261128/fix2-walkthrough/evidence/fix1-to-fix2-style.diff'),
    (EV + 'fix1-to-fix2-engine.diff', 'TEAM-NITRO/walkthrough-alignment-20261128/fix2-walkthrough/evidence/fix1-to-fix2-engine.diff'),
    (EV + 'fix1-to-fix2-build.diff', 'TEAM-NITRO/walkthrough-alignment-20261128/fix2-walkthrough/evidence/fix1-to-fix2-build.diff'),
    (EV + 'commit-fix2.py', 'TEAM-NITRO/walkthrough-alignment-20261128/fix2-walkthrough/evidence/commit-fix2.py'),
]
def api(method, path, body=None):
    args = [GH, method, path]
    if body is not None:
        args.append('@' + body)
    out = subprocess.run(args, capture_output=True, text=True, timeout=300)
    if out.returncode != 0:
        print('API FAIL', method, path, out.stdout[:500], out.stderr[:500]); sys.exit(1)
    return json.loads(out.stdout)
def blob_for(local):
    import base64, tempfile as _tf
    with open(local, 'rb') as fh:
        b64 = base64.b64encode(fh.read()).decode('ascii')
    with _tf.NamedTemporaryFile('w', suffix='.json', delete=False) as tf:
        json.dump({'content': b64, 'encoding': 'base64'}, tf)
        tfpath = tf.name
    out = subprocess.run([GH, 'POST', '/repos/%s/git/blobs' % REPO, '@' + tfpath],
                         capture_output=True, text=True, timeout=300)
    if out.returncode != 0:
        print('BLOB FAIL', local, out.stdout[:500], out.stderr[:500]); sys.exit(1)
    return json.loads(out.stdout)['sha']
head = api('GET', '/repos/%s/git/refs/heads/%s' % (REPO, BRANCH))
parent = head['object']['sha']
print('branch head:', parent)
base_commit = api('GET', '/repos/%s/git/commits/%s' % (REPO, parent))
base_tree = base_commit['tree']['sha']
print('base tree:', base_tree)
entries = []
for local, repo in FILES:
    sha = blob_for(local)
    print('blob', repo, sha)
    entries.append({'path': repo, 'mode': '100644', 'type': 'blob', 'sha': sha})
import tempfile
with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as tf:
    json.dump({'base_tree': base_tree, 'tree': entries}, tf)
    tfpath = tf.name
tree = api('POST', '/repos/%s/git/trees' % REPO, tfpath)
print('tree:', tree['sha'])
msg = open(EV + 'fix2-commit-msg.txt', encoding='utf-8').read()
with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as tf2:
    json.dump({'message': msg, 'parents': [parent], 'tree': tree['sha']}, tf2)
    tf2path = tf2.name
commit = api('POST', '/repos/%s/git/commits' % REPO, tf2path)
print('commit:', commit['sha'])
with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as tf3:
    json.dump({'sha': commit['sha'], 'force': False}, tf3)
    tf3path = tf3.name
api('PATCH', '/repos/%s/git/refs/heads/%s' % (REPO, BRANCH), tf3path)
print('COMMIT DONE', commit['sha'])
