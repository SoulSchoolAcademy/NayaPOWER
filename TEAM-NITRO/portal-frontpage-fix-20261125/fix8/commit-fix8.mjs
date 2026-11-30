// File the CERT-FIX8 + AGREEMENT PHONE-FRAME round to the EXISTING branch
// portal-frontpage-fix-20261125 (head read live at commit time — the fix8
// paths are all new, so there is no collision with anything on the branch).
// Git-data API via gh-app-api. Blobs -> tree (base = head tree) -> commit
// -> ref PATCH. Files >1 MB go through the blob API (base64 -> jq ->
// gh-app-api, no intermediate file). Node only; prints every sha. No raw
// credential anywhere.
import {readFileSync, writeFileSync} from 'node:fs';
import {execFileSync, execSync} from 'node:child_process';
const GH = '/home/hatch/workspace/custom-connectors/custom.legacy-github/bin/gh-app-api';
const REPO = 'SoulSchoolAcademy/NayaPOWER';
const BRANCH = 'portal-frontpage-fix-20261125';
const LANE = new URL('./', import.meta.url).pathname;
const DIR = 'TEAM-NITRO/portal-frontpage-fix-20261125/fix8/';
const MAKER_FILES = ['identity.html', 'identity-base.html', 'portal.html',
  'agreement-fix8.html', 'agreement-base.html',
  'worker-consolidated.js', 'worker-meta.json', 'sw.js',
  'build-fix8.mjs', 'build-worker-fix8.mjs', 'verify-fix8.mjs',
  'deploy-gate-fix8.mjs', 'kv-put-fix8.py', 'probe-fix8.py',
  'probe-taken-retry.py', 'commit-fix8.mjs',
  'MAKER-REPORT-FIX8.md',
  'evidence/build-fix8.log', 'evidence/build-worker-fix8.log',
  'evidence/deploy-gate-fix8.log', 'evidence/kv-put-fix8.log',
  'evidence/worker-put-r10.log', 'evidence/enable-subdomain-r10.log',
  'evidence/delete-r9-worker.log',
  'evidence/verify-fix8-staged.txt',
  'evidence/design-laws-fix8-identity.txt', 'evidence/design-laws-fix7-identity.txt',
  'evidence/design-laws-fix8-agreement.txt', 'evidence/design-laws-r9-agreement.txt',
  'evidence/probe-fix8.json', 'evidence/probe-fix8.log',
  'evidence/probe-taken-retry.json', 'evidence/probe-taken-retry.log',
  'evidence/fix8-phone-cert-rest.png', 'evidence/fix8-phone-cert-after-enter.png',
  'evidence/fix8-phone-cert-after-enter-retry.png', 'evidence/fix8-phone-cert-taken-retry.png',
  'evidence/fix8-desk-cert-rest.png', 'evidence/fix8-desk-cert-after-enter.png',
  'evidence/fix8-desk-cert-after-enter-retry.png', 'evidence/fix8-desk-cert-taken-retry.png',
  'evidence/fix7-phone-cert-rest.png', 'evidence/fix7-phone-cert-after-enter.png',
  'evidence/fix7-phone-cert-after-enter-retry.png',
  'evidence/fix7-desk-cert-rest.png', 'evidence/fix7-desk-cert-after-enter.png',
  'evidence/fix7-desk-cert-after-enter-retry.png',
  'evidence/fix8-phone-agreement-cover.png', 'evidence/fix8-phone-agreement-after-letsgo.png',
  'evidence/fix8-desk-agreement-cover.png', 'evidence/fix8-desk-agreement-after-letsgo.png'];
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
console.log('branch head:', headSha);
const headCommit = api('GET', `/repos/${REPO}/git/commits/${headSha}`);
console.log('head tree:', headCommit.tree.sha);
const treeEntries = [];
for (const f of MAKER_FILES) {
  const buf = readFileSync(LANE + f);
  const blob = buf.length > 1024 * 1024
    ? apiPipe('POST', `/repos/${REPO}/git/blobs`, LANE + f)
    : api('POST', `/repos/${REPO}/git/blobs`, (() => {
        const bodyFile = LANE + 'evidence/.blob-fix8-' + f.replace(/[^a-z0-9]/gi, '_') + '.json';
        writeFileSync(bodyFile, JSON.stringify({content: buf.toString('base64'), encoding: 'base64'}));
        return bodyFile;
      })());
  console.log('blob', f, buf.length, 'B ->', blob.sha);
  treeEntries.push({path: DIR + f, mode: '100644', type: 'blob', sha: blob.sha});
}
const treeFile = LANE + 'evidence/.tree-fix8.json';
writeFileSync(treeFile, JSON.stringify({base_tree: headCommit.tree.sha, tree: treeEntries}));
const tree = api('POST', `/repos/${REPO}/git/trees`, treeFile);
console.log('tree:', tree.sha);
const stagedLine = 'Staged link: https://portal-frontpage-fix-20261125-r10-staging.nayapower.workers.dev/';
const commitFile = LANE + 'evidence/.commit-fix8.json';
writeFileSync(commitFile, JSON.stringify({
  message: "Certificate fix8 + Agreement phone-frame 2026-11-29 — Shawn-ordered voice call ~16:58 MST, staged only.\n\n1. CERTIFICATE — the \"This is me\" / \"it's my name\" button is GONE altogether: button, click handler, spacing <br>, and all three comments naming it (taken-branch comment, scroll comment, CSS comment above #hubNote.fp-taken-green). Byte grep on staged identity: \"This is me\" 0, \"This-is-me\" 0, fpThisIsMe 0, _tim 0, \"Jump back in\" 0, \"my name\" 0. The taken message stays green (\"That alias is already claimed on another device. Pick a different alias to continue.\"); the \"Try again\" retry button in the unconfirmed branch is intact (same .fp-this-is-me class, CSS kept). No CSS change to identity — sizing preserved: full-size on desktop/laptop, collapsed on mobile (probe re-proved geometry vs the r7 baseline). Identity 613267 B sha 630b667b... -> 612478 B sha 289931a6... (delta -789 B).\n2. AGREEMENT — PHONE FRAME around the edge on mobile (<=640px): fixed overlay, pointer-events:none, 6px board-black #050607 bezel, 1.5px chrome inner rim, 28px radius (certificate slab radius), 5px camera lens top-centre, 120x4px white home pill bottom-centre. The royal frame shifts inward 6px and stage/footer margins grow to 22px so the royal frame stays whole inside the phone — nothing sliced, nothing overlapped. Desktop untouched (frame display:none, no rule applies); no JS change; video/deck flow untouched. Agreement live r9 23410606 B sha 4b42ae69... -> 23412751 B sha 000f9c19... (delta +2145 B). Cover + LET'S GO + footer re-proved inside 100dvh on phone (see probe).\n\nProof: build-fix8.mjs 65/65 PASS (exact-reconstruction asserts over all 6 known changes); deploy gate ALL PASS (family vault 436400 B sha 8a25720d..., OFFICIAL N 9da7396c...); staged verifier 23/23 PASS on the NEW r10 worker; Chromium probe 390x844 + 1440x900 (fresh profiles, real taps) — taken state via live registry lookup, sizing vs r7 baseline, phone frame measured + screenshotted. check-design-laws.py: identity 2 FAIL / 1 WARN and agreement 27 violations — identical to the fix7 / live-r9 bases, zero new. Portal FIX3 byte-identical (6284d8ba...).\n\n" + stagedLine + "\nWorker portal-frontpage-fix-20261125-r10-staging PUT 200 (deployment 4e029b63...), subdomain enabled, KV binding WELCOME_ASSETS; agreement from NEW KV key agreement-v26-r10.html (PUT 200, read-back MATCH). Old r9 worker DELETED after r10 verified (Gate 3); old link now 404. Nothing live, nothing to Shawn.\n\nCarried, not fixed here: (a) 189px phone / 225px desk black band Enter-to-I (fix7, captain-eye decision); (b) fresh-alias live claim end-to-end still unproven; (c) name renders in Newsreader, not Marcellus; (d) portal \"Read the agreement\" link 14px not 17px per law (pre-existing FIX3 bytes); (e) one console 404 on identity cold load (single unidentified resource, pre-existing); (f) the phone frame's rounded corners cover the outer tip of the royal frame's corner motifs on mobile (few px, named in the report); (g) in-player audio not provable from headless Chromium.",
  tree: tree.sha, parents: [headSha],
}));
const commit = api('POST', `/repos/${REPO}/git/commits`, commitFile);
console.log('commit:', commit.sha);
const refFile = LANE + 'evidence/.ref-fix8.json';
writeFileSync(refFile, JSON.stringify({sha: commit.sha, force: false}));
const ref = api('PATCH', `/repos/${REPO}/git/refs/heads/${BRANCH}`, refFile);
console.log('ref now:', ref.object.sha);
console.log('COMMIT DONE', commit.sha);
