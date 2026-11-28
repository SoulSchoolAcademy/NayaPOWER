// File the CERT-FIX1 round to the EXISTING branch
// portal-frontpage-fix-20261125-r6 (HEAD b01933b8...), as a new commit on
// top — git-data API via gh-app-api. Blobs -> tree (base = R6 head tree)
// -> commit -> ref PATCH. Files >1 MB go through the blob API; the 23 MB
// agreement file is piped (base64 -> jq -> gh-app-api, no intermediate
// file). Node only; prints every sha. No raw credential anywhere.
import {readFileSync, writeFileSync} from 'node:fs';
import {execFileSync, execSync} from 'node:child_process';
const GH = '/home/hatch/workspace/custom-connectors/custom.legacy-github/bin/gh-app-api';
const REPO = 'SoulSchoolAcademy/NayaPOWER';
const BRANCH = 'portal-frontpage-fix-20261125-r6';
const LANE = new URL('./', import.meta.url).pathname;
const DIR = 'TEAM-NITRO/portal-frontpage-fix-20261125/cert-fix1/maker/';
const FILES = ['identity.html', 'portal.html', 'agreement-certfix1.html',
  'worker-consolidated.js', 'worker-meta.json', 'sw.js',
  'build-certfix1.mjs', 'build-worker-certfix1.mjs',
  'verify-certfix1.mjs', 'commit-certfix1.mjs',
  'MAKER-REPORT-CERT-FIX1.md',
  'evidence/kv-put-certfix1.py',
  'evidence/design-laws-cf1-portal.txt', 'evidence/design-laws-cf1-identity.txt',
  'evidence/design-laws-cf1-agreement.txt',
  'evidence/certfix1-verify-log.json', 'evidence/certfix1-geom-log.json',
  'evidence/certfix1-verify-staged.txt'];
const api = (method, path, bodyFile) => {
  const args = [method, path];
  if (bodyFile) args.push('@' + bodyFile);
  const out = execFileSync(GH, args, {encoding: 'utf8', maxBuffer: 64 * 1024 * 1024});
  return JSON.parse(out);
};
const apiPipe = (method, path, file) => {
  const cmd = `${GH} ${method} ${path} @<(base64 -w0 ${JSON.stringify(file)} | jq -Rs '{content: ., encoding: "base64"}')`;
  const out = execSync(`bash -c ${JSON.stringify(cmd)}`, {encoding: 'utf8', maxBuffer: 64 * 1024 * 1024});
  return JSON.parse(out);
};
const headRef = api('GET', `/repos/${REPO}/git/ref/heads/${BRANCH}`);
const headSha = headRef.object.sha;
console.log('R6 branch head:', headSha);
if (!headSha.startsWith('b01933b8'))
  throw new Error('R6 branch head moved since the round started: ' + headSha);
const headCommit = api('GET', `/repos/${REPO}/git/commits/${headSha}`);
console.log('head tree:', headCommit.tree.sha);
const treeEntries = [];
for (const f of FILES) {
  const buf = readFileSync(LANE + f);
  const blob = buf.length > 1024 * 1024
    ? apiPipe('POST', `/repos/${REPO}/git/blobs`, LANE + f)
    : api('POST', `/repos/${REPO}/git/blobs`, (() => {
        const bodyFile = LANE + 'evidence/.blob-certfix1-' + f.replace(/[^a-z0-9]/gi, '_') + '.json';
        writeFileSync(bodyFile, JSON.stringify({content: buf.toString('base64'), encoding: 'base64'}));
        return bodyFile;
      })());
  console.log('blob', f, buf.length, 'B ->', blob.sha);
  treeEntries.push({path: DIR + f, mode: '100644', type: 'blob', sha: blob.sha});
}
const treeFile = LANE + 'evidence/.tree-certfix1.json';
writeFileSync(treeFile, JSON.stringify({base_tree: headCommit.tree.sha, tree: treeEntries}));
const tree = api('POST', `/repos/${REPO}/git/trees`, treeFile);
console.log('tree:', tree.sha);
const commitFile = LANE + 'evidence/.commit-certfix1.json';
writeFileSync(commitFile, JSON.stringify({
  message: "Certificate fix round CERT-FIX1 2026-11-28 (on R6f, b01933b8)\n\nD1 — 'Jump back in' gone: #returnJump + 'Already have a Smart Name?' label + returning-owner handler IIFE removed from the certificate. 0 occurrences at both widths.\n\nD2 — INSTALL APP top-bar button gone: #installCornerBtn, install veil, install JS IIFE, install CSS, leftover .install-corner rules removed. Manifest link kept — the app stays installable via browser chrome.\n\nD3 — live date/time, CENTRED, day-coloured, Dashboard digit tiles, alive: '#certLiveDate' after 'This certifies that' — weekday + date on one centred line, 6 digit tiles below, --day-color painted by paintLiveDate() from the 1-second tickClock(). Today Saturday Nov 28, 2026 shows in deep indigo #3f51b5; digits take their own digit-tile colours. The first build's 114px block overflowed the head band and hid under the alias field; fixed by compacting to ~59px + the phone seal stepping down 94->72px (its proven panels-state size). Re-proved: all three rows visible above the alias field at 390x844 and 1440x900, time ticking.\n\nD4 — clipped alias line fixed: typing state phone privacy bottom 730 <= plaque 758 (28px spare), face scrollHeight == clientHeight; desk 814 <= 850 (36px spare). The ~100px freed by D1 is what makes the foot fit.\n\nD5c — end-slide body text + franchise image visible ON ARRIVAL: last-slide CSS (.stage.slide-end{height:auto}, #screen-slide.is-end{height:auto}, .panel-body{overflow:visible;flex:none}, .pm-main{overflow:visible}) + is-end toggle in renderSlide. Phone panel 549/549, body 365-410 + franchise image 508-658 in view on arrival; desk panel 608/608. First attempt unclipped the 170%-wide .panel-body::before and blew the viewport to 498x1078 — fixed by hiding ::before on the last slide only, re-proved.\n\nD5d — deed whole AND title whole on arrival at desk: R6f deed-scroll hack removed; #fpStory.fp-last rules widen the board (art flex 1.55->0.7, face img 72->56px, tighter line-heights). Desk: deed 504-640 whole, title 'Your Franchise' 200-231 whole, board 608/646.\n\nD6 — collective agreement VERIFIED present and matching on the Portal same-host root: staged /agreement == lane agreement-certfix1.html (22,937,936 B, sha 4ea96b34...); portal keeps 4/4 agreement navigations on the exact URL https://nayanet.app/agreement; deed verbatim. Nothing in the agreement text invented or rewritten.\n\nKeepers hold: certificate standard intact; name font EXACTLY as it was (Newsreader, Marcellus decision still owed to Shawn); walkthrough handoff intact (portal links to https://nayanet.app/identity.html; staged cert renders 'NayaNET — Smart Identity Activation' with the walk URL). Portal name-entry link untouched.\n\nBuilds: build-certfix1.mjs all assertions pass (identity 304,725 B, sha 73d427b8...; portal 13,888,330 B, sha afaffe6b...; agreement 22,937,936 B, sha 4ea96b34...); verify-certfix1.mjs 18/18 PASS (staged == lane on every route); §11 zero new (portal 81 + 4, agreement 27 + 0, identity 2 + 0 — down from 3, the removed install rule). Staged worker portal-frontpage-fix-20261125-r6-staging: / = afaffe6b..., /identity.html = 73d427b8..., /agreement = 4ea96b34... (KV agreement-v25-r6f.html, verified MATCH). Nothing live, nothing to Shawn. The round ran over its one-hour max by ~40 minutes — stated plainly in the maker report. Vault read (supabase-red-cable, hub_smart_notes): latest 'Settings fix13 — Forward Fixed, Q14 Kept to What You Are Into' (2026-11-28T00:30:34Z); nothing written.",
  tree: tree.sha, parents: [headSha],
}));
const commit = api('POST', `/repos/${REPO}/git/commits`, commitFile);
console.log('commit:', commit.sha);
const refFile = LANE + 'evidence/.ref-certfix1.json';
writeFileSync(refFile, JSON.stringify({sha: commit.sha, force: false}));
const ref = api('PATCH', `/repos/${REPO}/git/refs/heads/${BRANCH}`, refFile);
console.log('ref now:', ref.object.sha);
console.log('COMMIT DONE', commit.sha);
