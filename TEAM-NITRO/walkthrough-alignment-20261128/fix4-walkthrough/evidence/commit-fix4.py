 # File FIX4 (walkthrough-alignment fix4) to branch walkthrough-official-20261127.
# Blobs via gh-app-api ONLY, base64 piped (no multi-MB JSON staged to disk).
# portal.html (47 MB) + worker-consolidated.js (47 MB) are NOT filed: the blobs
# API 422s them ("input too large") — proven in fix1. They are REBUILDABLE:
# portal-v1.html (pinned sha 88346f9d...) + build scripts + phone parts +
# engine.js + family-orb.css/.js ARE filed here, and the rebuild was proven
# byte-identical by the staged curl (portal 47,470,610 B sha d10e1e16...).
# Parent = current branch head (re-checked at runtime; expected FIX3 d4cc466ad373b5414345865c5cb40a4fe6a57690). The commit message is read from
# evidence/fix4-commit-msg.txt (workspace path — /tmp was full).
import json, subprocess, sys
GH = '/home/hatch/workspace/custom-connectors/custom.legacy-github/bin/gh-app-api'
REPO = 'SoulSchoolAcademy/NayaPOWER'
BRANCH = 'walkthrough-official-20261127'
FIX8 = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/'
ALIGN = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix4-walkthrough/'
EV = ALIGN + 'evidence/'
# (local path, repo path)
FILES = [
    (FIX8 + "engine.js", "TEAM-NITRO/walkthrough-official-20261127/fix8/maker/engine.js"),
    (FIX8 + "build-official.mjs", "TEAM-NITRO/walkthrough-official-20261127/fix8/maker/build-official.mjs"),
    (FIX8 + "phone-style3.html", "TEAM-NITRO/walkthrough-official-20261127/fix8/maker/phone-style3.html"),
    (ALIGN + "MAKER-REPORT-FIX4.md", "TEAM-NITRO/walkthrough-alignment-20261128/fix4-walkthrough/MAKER-REPORT-FIX4.md"),
    (EV + "build-fix4.log", "TEAM-NITRO/walkthrough-alignment-20261128/fix4-walkthrough/evidence/build-fix4.log"),
    (EV + "build-worker-fix4.log", "TEAM-NITRO/walkthrough-alignment-20261128/fix4-walkthrough/evidence/build-worker-fix4.log"),
    (EV + "pw-fix4-probe.py", "TEAM-NITRO/walkthrough-alignment-20261128/fix4-walkthrough/evidence/pw-fix4-probe.py"),
    (EV + "pw-fix4-probe.out", "TEAM-NITRO/walkthrough-alignment-20261128/fix4-walkthrough/evidence/pw-fix4-probe.out"),
    (EV + "pw-fix4-probe-log.json", "TEAM-NITRO/walkthrough-alignment-20261128/fix4-walkthrough/evidence/pw-fix4-probe-log.json"),
    (EV + "pw-fix4-walk.py", "TEAM-NITRO/walkthrough-alignment-20261128/fix4-walkthrough/evidence/pw-fix4-walk.py"),
    (EV + "pw-fix4-walk.out", "TEAM-NITRO/walkthrough-alignment-20261128/fix4-walkthrough/evidence/pw-fix4-walk.out"),
    (EV + "pw-fix4-log.json", "TEAM-NITRO/walkthrough-alignment-20261128/fix4-walkthrough/evidence/pw-fix4-log.json"),
    (EV + "commit-fix4.py", "TEAM-NITRO/walkthrough-alignment-20261128/fix4-walkthrough/evidence/commit-fix4.py"),
    (EV + "fix4-commit-msg.txt", "TEAM-NITRO/walkthrough-alignment-20261128/fix4-walkthrough/evidence/fix4-commit-msg.txt"),
    (EV + "pw-fix4-390-agelang.png", "TEAM-NITRO/walkthrough-alignment-20261128/fix4-walkthrough/evidence/pw-fix4-390-agelang.png"),
    (EV + "pw-fix4-390-favorites.png", "TEAM-NITRO/walkthrough-alignment-20261128/fix4-walkthrough/evidence/pw-fix4-390-favorites.png"),
    (EV + "pw-fix4-cert.png", "TEAM-NITRO/walkthrough-alignment-20261128/fix4-walkthrough/evidence/pw-fix4-cert.png"),
    (EV + "pw-fix4-resume.png", "TEAM-NITRO/walkthrough-alignment-20261128/fix4-walkthrough/evidence/pw-fix4-resume.png"),
    (EV + "pw-fix4-end-after-back.png", "TEAM-NITRO/walkthrough-alignment-20261128/fix4-walkthrough/evidence/pw-fix4-end-after-back.png"),
    (EV + "pw-fix4-end-settled.png", "TEAM-NITRO/walkthrough-alignment-20261128/fix4-walkthrough/evidence/pw-fix4-end-settled.png"),
    (EV + "pw-fix4-end-after-reload.png", "TEAM-NITRO/walkthrough-alignment-20261128/fix4-walkthrough/evidence/pw-fix4-end-after-reload.png"),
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
msg = open(EV + 'fix4-commit-msg.txt', encoding='utf-8').read()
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
