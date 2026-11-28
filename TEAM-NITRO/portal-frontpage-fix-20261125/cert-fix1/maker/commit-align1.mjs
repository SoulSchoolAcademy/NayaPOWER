// File the WALKTHROUGH ALIGNMENT round (ALIGN1) to the EXISTING branch
// portal-frontpage-fix-20261125-r6 (HEAD 5bdda499, the CERT-FIX1 commit),
// as a new commit on top — git-data API via gh-app-api. Blobs -> tree
// (base = CERT-FIX1 head tree) -> commit -> ref PATCH. Files >1 MB go
// through the blob API; the 23 MB agreement file is piped (base64 -> jq
// -> gh-app-api, no intermediate file). Node only; prints every sha.
// No raw credential anywhere.
import {readFileSync, writeFileSync} from 'node:fs';
import {execFileSync, execSync} from 'node:child_process';
const GH = '/home/hatch/workspace/custom-connectors/custom.legacy-github/bin/gh-app-api';
const REPO = 'SoulSchoolAcademy/NayaPOWER';
const BRANCH = 'portal-frontpage-fix-20261125-r6';
const LANE = new URL('./', import.meta.url).pathname;
const DIR = 'TEAM-NITRO/portal-frontpage-fix-20261125/cert-fix1/maker/';
const FILES = ['identity.html', 'portal.html', 'agreement-certfix1.html',
  'worker-consolidated.js', 'worker-meta.json', 'sw.js',
  'build-align1.mjs', 'build-worker-certfix1.mjs',
  'verify-align1.mjs', 'commit-align1.mjs',
  'MAKER-REPORT-ALIGN1.md',
  'evidence/align1-verify-staged.txt',
  'evidence/design-laws-align1-portal.txt', 'evidence/design-laws-align1-identity.txt',
  'evidence/design-laws-align1-agreement.txt'];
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
if (!headSha.startsWith('5bdda499'))
  throw new Error('R6 branch head moved since the round started: ' + headSha);
const headCommit = api('GET', `/repos/${REPO}/git/commits/${headSha}`);
console.log('head tree:', headCommit.tree.sha);
const treeEntries = [];
for (const f of FILES) {
  const buf = readFileSync(LANE + f);
  const blob = buf.length > 1024 * 1024
    ? apiPipe('POST', `/repos/${REPO}/git/blobs`, LANE + f)
    : api('POST', `/repos/${REPO}/git/blobs`, (() => {
        const bodyFile = LANE + 'evidence/.blob-align1-' + f.replace(/[^a-z0-9]/gi, '_') + '.json';
        writeFileSync(bodyFile, JSON.stringify({content: buf.toString('base64'), encoding: 'base64'}));
        return bodyFile;
      })());
  console.log('blob', f, buf.length, 'B ->', blob.sha);
  treeEntries.push({path: DIR + f, mode: '100644', type: 'blob', sha: blob.sha});
}
const treeFile = LANE + 'evidence/.tree-align1.json';
writeFileSync(treeFile, JSON.stringify({base_tree: headCommit.tree.sha, tree: treeEntries}));
const tree = api('POST', `/repos/${REPO}/git/trees`, treeFile);
console.log('tree:', tree.sha);
const commitFile = LANE + 'evidence/.commit-align1.json';
writeFileSync(commitFile, JSON.stringify({
  message: "Walkthrough Alignment round ALIGN1 2026-11-28 (on CERT-FIX1, 5bdda499)\n\n1 — LINK BUG FIXED (staged portal): the name-entry submit handler AND the 'This is me' click both sent to the LIVE old certificate (https://nayanet.app/identity.html) under a stale comment claiming the path was relative. Both now go to the same-host relative certificate: /identity.html?name=... on submit, /identity.html on the click. Staged portal: 0 live identity URLs. No live URL anywhere in the portal->certificate path.\n\n2 — END-TO-END FLOW, ONE ALIGNED CHAIN: the certificate's WALKTHROUGH_URL was same-host /?walk=1, which serves the portal's superseded 15-question walk — NOT the official walkthrough. It is now the official walkthrough staging host (https://official-walkthrough-staging.nayapower.workers.dev/?walk=1) in walkthroughEntryUrl and in the taken-alias 'This is me' handler; no same-host /?walk=1 handoff remains. The portal's own ?walk=1 now location.replace()s to the official walkthrough host, preserving name + alias; the old 15-question walk code stays in the file verbatim as the record and never presents. Consequence, named: localStorage does NOT cross origins — the ?name=...&alias=... query is now the whole identity handoff. Walkthrough -> Hub unchanged (fix8): 'See my world' -> pricing sheet -> https://nayanet.app/hub; no 'Get My Certificate' first screen (0 occurrences); finish is deterministic.\n\n4a — END-SLIDE BACK/FORWARD CUT OFF (agreement file, not the certificate file — the certificate has no slides): the D5c growth makes the last slide taller than the viewport, and .floatnav sits in-flow after the panel, so it fell below the fold on desktop. Last slide only: #screen-slide.is-end .floatnav{position:sticky;bottom:0} with an obsidian background. Same buttons, same place, always reachable. D5c rules intact.\n\n4b — 'WELCOME HOME' BLACK SCREEN WITH JUST A RED N (agreement file): the only mechanism in the bytes is goToPortal()'s hold, which sailed to the LIVE portal after 2s with no fallback if the navigation was swallowed. It now goes to this same staging host's portal root (/?from=agreement#userName), the hold is tappable to go now, and a 5-second re-assign covers a swallowed navigation. The hold can no longer strand the citizen. The 'stuck' itself could not be reproduced from bytes alone (no live browser in this seat) — named, not claimed.\n\n4c — AGREEMENT FIRST SLIDE LANDS IN A DIFFERENT SPOT EACH TIME (agreement file): show() reset the panel scroll but never the window scroll, so entering from a scrolled cover landed the first slide wherever the cover had been scrolled to. show() now does window.scrollTo(0, 0) on every screen switch.\n\n4d — DEAD i 'READ THE FULL AGREEMENT' BUTTON: NOT PRESENT in any staged file — the phrase occurs 0 times in staged portal, staged certificate, and staged agreement. The staged deed's info button is the circle-N and it IS wired (click -> https://nayanet.app/agreement). The dead button lives on the LIVE old entrance (nayanet.app/, old v2) only; nothing to fix in staged bytes.\n\n4e — WALKTHROUGH FINISH INCONSISTENT: retired at the root — the two screens were the OLD portal walk's two faces (bare black end screen with six buttons; 'See my world' to /world/<alias> on walkthrough-15 staging). Retiring the old walk retires both; the official finish is deterministic.\n\n3 — VISUAL ALIGNMENT, PARTIAL, HONEST: the walkthrough phone IS the Settings phone cloned verbatim and its ball IS the Settings fix13 ball (sha d5890238..., 39,360 B, 3x in the walkthrough bundle). BUT the brief's 'same ball on all four' is WRONG on the bytes: the shared ball occurs 0 times in the portal, certificate, agreement, and Hub R23. The portal and agreement share a DIFFERENT ball — the RED N ball, 182,452 B webp, sha 2a4b10fd... (agreement EMBED.ball, alt 'The red N'; portal corner N / fpCircleNImg). The certificate carries neither ball (its N is the seal); Hub R23 carries neither (its N is the emblem, NAYA_ICON). The red N is the agreement/deed's settled identity, so swapping it is Shawn's call, not this round's. NOT aligned: one N ball across all four. Carried variance: walkthrough deck-end nextBtn2 still reads 'Read the full agreement' where the portal reads 'The agreement' — a once-patch in build-official.mjs + 47 MB redeploy, deliberately NOT done here so the fix8 PASS 9.5 bytes stand untouched.\n\nProof: build-align1.mjs 25/25 asserts; verify-align1.mjs 30/30 PASS on staged bytes (staged == lane on /, /identity.html, /agreement, /sw.js); section-11 zero new (portal 81 + 4, agreement 27 + 0, identity 2 + 0 — counts identical to CERT-FIX1 baselines, normalized FAIL sets diff empty). Diff-exact: only the intended hunks. Staged: portal 13,889,125 B sha 4249c7d5..., identity 305,033 B sha 846c41c9..., agreement 22,939,256 B sha 48420f96... (KV agreement-v25-r6f.html re-PUT, re-GET matched). Worker 14,217,663 B sha c8440684.... Walkthrough + Hub untouched. NOT proven here: live browser tap-through, rendered geometry of 4a/4c, Hub answer-seeding from /api/welcome/complete — named in the maker report, never claimed. Nothing live, nothing to Shawn. The round ran over its one-hour max — stated plainly in the maker report.",
  tree: tree.sha, parents: [headSha],
}));
const commit = api('POST', `/repos/${REPO}/git/commits`, commitFile);
console.log('commit:', commit.sha);
const refFile = LANE + 'evidence/.ref-align1.json';
writeFileSync(refFile, JSON.stringify({sha: commit.sha, force: false}));
const ref = api('PATCH', `/repos/${REPO}/git/refs/heads/${BRANCH}`, refFile);
console.log('ref now:', ref.object.sha);
console.log('COMMIT DONE', commit.sha);
