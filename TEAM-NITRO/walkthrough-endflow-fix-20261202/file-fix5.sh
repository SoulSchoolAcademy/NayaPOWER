#!/bin/bash
set -u
GH=~/workspace/custom-connectors/custom.legacy-github/bin/gh-app-api
GD="python3 /home/hatch/workspace/team-nitro/gh-direct.py"
REPO=SoulSchoolAcademy/NayaPOWER
BRANCH='walkthrough-endflow-fix-20261202'
DIR=/home/hatch/workspace/team-nitro/walkthrough-endflow-fix-20261202
api() { local out; out="$("$GH" "$@" 2>&1)" || { echo "API FAILED: $* -> ${out:0:300}" >&2; exit 1; }; printf '%s' "$out"; }
gd() { local out; out=$($GD "$@" 2>&1) || { echo "GD FAILED: $* -> ${out:0:300}" >&2; exit 1; }; printf '%s' "$out"; }
jget() { python3 -c "import sys,json; print(json.load(sys.stdin)$1)"; }
TIP="$(api GET "/repos/$REPO/git/ref/heads/$BRANCH" | jget "['object']['sha']")"
echo "branch tip: $TIP"
BASE_TREE="$(api GET "/repos/$REPO/git/commits/$TIP" | jget "['tree']['sha']")"
echo "base tree: $BASE_TREE"
mkblob() { exec 3< <(printf '{"content":"'; base64 -w0 "$1"; printf '","encoding":"base64"}')
  local sha; sha="$(api POST "/repos/$REPO/git/blobs" "@/dev/fd/3" | jget "['sha']")"; exec 3<&-
  eval "$2='$sha'"; echo "blob $1 -> $sha"; }
mkblob "$DIR/readers/skills-fix30.html" B_SKILLS
mkblob "$DIR/settings/settings-fix24.html" B_SETTINGS
mkblob "$DIR/hub-r82-fix4.html" B_HUB
mkblob "$DIR/patch-fix5.py" B_PATCH
python3 - "$BASE_TREE" "$B_SKILLS" "$B_SETTINGS" "$B_HUB" "$B_PATCH" > "$DIR/.gh-tree5.json" <<'PYEOF'
import json, sys
bt, bs, bset, bhub, bpatch = sys.argv[1:6]
P = "TEAM-NITRO/walkthrough-endflow-fix-20261202/"
tree = [{"path": P+"skills-fix30.html","mode":"100644","type":"blob","sha":bs},
        {"path": P+"settings-fix24.html","mode":"100644","type":"blob","sha":bset},
        {"path": P+"hub-r82-fix4.html","mode":"100644","type":"blob","sha":bhub},
        {"path": P+"patch-fix5.py","mode":"100644","type":"blob","sha":bpatch}]
sys.stdout.write(json.dumps({"base_tree": bt, "tree": tree}))
PYEOF
TREE="$(gd POST "/repos/$REPO/git/trees" "@$DIR/.gh-tree5.json" | tail -n +2 | jget "['sha']")"
echo "tree: $TREE"
python3 - "$TREE" "$TIP" > "$DIR/.gh-commit5.json" <<'PYEOF'
import json, sys
msg = "Team 3 fix5 (2026-12-03) - fix4 checker FAILs: Settings PROFILE SETTINGS read-back (FX5 seam in settings-fix24: carried answers -> read-back rows in profile view + fill-only-empty of the page's own store; display only, NO write-back) and Skills stations 7/8 (FX5 seam in skills-fix30: carried answers -> applyCitizen walk 23/24); Hub hub-r82-fix4 forwards the carried answer params to both rooms and points at fix30/fix24. Walk portal unchanged (city fix4 stands). STAGED ONLY, no live."
sys.stdout.write(json.dumps({"message": msg, "tree": sys.argv[1], "parents": [sys.argv[2]]}))
PYEOF
COMMIT="$(gd POST "/repos/$REPO/git/commits" "@$DIR/.gh-commit5.json" | tail -n +2 | jget "['sha']")"
echo "commit: $COMMIT"
python3 - "$COMMIT" > "$DIR/.gh-ref5.json" <<'PYEOF'
import json, sys
sys.stdout.write(json.dumps({"sha": sys.argv[1], "force": False}))
PYEOF
api PATCH "/repos/$REPO/git/refs/heads/walkthrough-endflow-fix-20261202" "@$DIR/.gh-ref5.json" | head -c 200; echo
echo "COMMIT=$COMMIT"
