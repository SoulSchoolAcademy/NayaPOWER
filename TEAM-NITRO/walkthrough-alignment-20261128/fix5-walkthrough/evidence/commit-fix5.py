 # File FIX5 (walkthrough-alignment fix5, OVERNIGHT VERIFICATION ROUND) to branch walkthrough-official-20261127.
# Blobs via gh-app-api ONLY, base64 piped (no multi-MB JSON staged to disk).
# No build inputs are filed in this round (none changed). The FIX4 inputs
# already on the branch rebuild the staged bytes byte-identically.
# No build inputs changed in this round: no portal/worker rebuild, no redeploy.
# Staged bytes are still the FIX4 bytes (portal 47,470,610 B sha d10e1e16...,
# re-verified by curl 2026-11-29 ~07:47 UTC). This commit files the report +
# the verification evidence only.
# Parent = current branch head (re-checked at runtime; expected FIX4 4134b6de0e134028c56811a05dbaa2e6fd31dd1e). The commit message is read from
# evidence/fix5-commit-msg.txt (workspace path — /tmp was full).
import json, subprocess, sys
GH = '/home/hatch/workspace/custom-connectors/custom.legacy-github/bin/gh-app-api'
REPO = 'SoulSchoolAcademy/NayaPOWER'
BRANCH = 'walkthrough-official-20261127'
FIX8 = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/'
ALIGN = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix5-walkthrough/'
EV = ALIGN + 'evidence/'
# (local path, repo path)
FILES = [
    (ALIGN + "MAKER-REPORT-FIX5.md", "TEAM-NITRO/walkthrough-alignment-20261128/fix5-walkthrough/MAKER-REPORT-FIX5.md"),
    (EV + "pw-fix5-503.py", "TEAM-NITRO/walkthrough-alignment-20261128/fix5-walkthrough/evidence/pw-fix5-503.py"),
    (EV + "pw-fix5-503.out", "TEAM-NITRO/walkthrough-alignment-20261128/fix5-walkthrough/evidence/pw-fix5-503.out"),
    (EV + "pw-fix5-agmt.py", "TEAM-NITRO/walkthrough-alignment-20261128/fix5-walkthrough/evidence/pw-fix5-agmt.py"),
    (EV + "pw-fix5-agmt.out", "TEAM-NITRO/walkthrough-alignment-20261128/fix5-walkthrough/evidence/pw-fix5-agmt.out"),
    (EV + "pw-fix5-resume.png", "TEAM-NITRO/walkthrough-alignment-20261128/fix5-walkthrough/evidence/pw-fix5-resume.png"),
    (EV + "commit-fix5.py", "TEAM-NITRO/walkthrough-alignment-20261128/fix5-walkthrough/evidence/commit-fix5.py"),
    (EV + "fix5-commit-msg.txt", "TEAM-NITRO/walkthrough-alignment-20261128/fix5-walkthrough/evidence/fix5-commit-msg.txt"),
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
msg = open(EV + 'fix5-commit-msg.txt', encoding='utf-8').read()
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
