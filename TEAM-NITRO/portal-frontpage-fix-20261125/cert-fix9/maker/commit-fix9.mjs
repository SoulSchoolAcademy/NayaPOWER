// File the CERT-FIX9 round to the EXISTING branch portal-frontpage-fix-20261125
// (head read live at commit time — the cert-fix9 paths are all new, so there
// is no collision with anything on the branch). Git-data API via gh-app-api.
// Blobs -> tree (base = head tree) -> commit -> ref PATCH. Files >1 MB go
// through the blob API (base64 -> jq -> gh-app-api, no intermediate file).
// Node only; prints every sha. No raw credential anywhere.
// Adapted from commit-fix8.mjs; layout differs (maker/ + checker/ + evidence/
// siblings under cert-fix9/), so files are [local, repo] pairs.
import {readFileSync, writeFileSync} from 'node:fs';
import {execFileSync, execSync} from 'node:child_process';
const GH = '/home/hatch/workspace/custom-connectors/custom.legacy-github/bin/gh-app-api';
const REPO = 'SoulSchoolAcademy/NayaPOWER';
const BRANCH = 'portal-frontpage-fix-20261125';
const LANE = new URL('./', import.meta.url).pathname;
const DIR = 'TEAM-NITRO/portal-frontpage-fix-20261125/cert-fix9/';
const FILES = [
  ['identity.html', 'maker/identity.html'],
  ['identity-live.html', 'maker/identity-live.html'],
  ['portal.html', 'maker/portal.html'],
  ['sw.js', 'maker/sw.js'],
  ['build-certfix9.mjs', 'maker/build-certfix9.mjs'],
  ['build-worker-fix9.mjs', 'maker/build-worker-fix9.mjs'],
  ['verify-fix9.mjs', 'maker/verify-fix9.mjs'],
  ['deploy-gate-fix9.mjs', 'maker/deploy-gate-fix9.mjs'],
  ['enable-subdomain-r11.py', 'maker/enable-subdomain-r11.py'],
  ['probe-fix9.py', 'maker/probe-fix9.py'],
  ['worker-consolidated.js', 'maker/worker-consolidated.js'],
  ['worker-meta.json', 'maker/worker-meta.json'],
  ['commit-fix9.mjs', 'maker/commit-fix9.mjs'],
  ['MAKER-REPORT-FIX9.md', 'maker/MAKER-REPORT-FIX9.md'],
  ['../checker/probe-checker.py', 'checker/probe-checker.py'],
  ['../checker/CHECKER-VERDICT-FIX9.md', 'checker/CHECKER-VERDICT-FIX9.md'],
  ['../evidence/deploy-gate-fix9.log', 'evidence/deploy-gate-fix9.log'],
  ['../evidence/build-worker-fix9.log', 'evidence/build-worker-fix9.log'],
  ['../evidence/worker-put-r11.log', 'evidence/worker-put-r11.log'],
  ['../evidence/enable-subdomain-r11.log', 'evidence/enable-subdomain-r11.log'],
  ['../evidence/verify-fix9-staged.txt', 'evidence/verify-fix9-staged.txt'],
  ['../evidence/probe-fix9.json', 'evidence/probe-fix9.json'],
  ['../evidence/probe-fix9.log', 'evidence/probe-fix9.log'],
  ['../checker/evidence/probe-checker.json', 'checker/evidence/probe-checker.json'],
  ['../checker/evidence/probe-checker.log', 'checker/evidence/probe-checker.log'],
  ['../evidence/delete-r10-worker.log', 'evidence/delete-r10-worker.log'],
  ['../evidence/fix9-phone-cert-rest.png', 'evidence/fix9-phone-cert-rest.png'],
  ['../evidence/fix9-phone-cert-privacy.png', 'evidence/fix9-phone-cert-privacy.png'],
  ['../evidence/fix9-phone-cert-after-enter.png', 'evidence/fix9-phone-cert-after-enter.png'],
  ['../evidence/fix9-desk-cert-rest.png', 'evidence/fix9-desk-cert-rest.png'],
  ['../evidence/fix9-desk-cert-privacy.png', 'evidence/fix9-desk-cert-privacy.png'],
  ['../evidence/fix9-desk-cert-after-enter.png', 'evidence/fix9-desk-cert-after-enter.png'],
  ['../evidence/fix9-750-certified.png', 'evidence/fix9-750-certified.png'],
  ['../checker/evidence/check-phone-rest.png', 'checker/evidence/check-phone-rest.png'],
  ['../checker/evidence/check-phone-privacy.png', 'checker/evidence/check-phone-privacy.png'],
  ['../checker/evidence/check-phone-after-enter.png', 'checker/evidence/check-phone-after-enter.png'],
  ['../checker/evidence/check-desk-rest.png', 'checker/evidence/check-desk-rest.png'],
  ['../checker/evidence/check-desk-privacy.png', 'checker/evidence/check-desk-privacy.png'],
  ['../checker/evidence/check-desk-after-enter.png', 'checker/evidence/check-desk-after-enter.png'],
  ['../checker/evidence/check-desk-install-modal.png', 'checker/evidence/check-desk-install-modal.png'],
  ['../checker/evidence/check-750-certified.png', 'checker/evidence/check-750-certified.png'],
];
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
for (const [local, repo] of FILES) {
  const buf = readFileSync(LANE + local);
  const blob = buf.length > 1024 * 1024
    ? apiPipe('POST', `/repos/${REPO}/git/blobs`, LANE + local)
    : api('POST', `/repos/${REPO}/git/blobs`, (() => {
        const bodyFile = LANE + '.blob-fix9-' + repo.replace(/[^a-z0-9]/gi, '_') + '.json';
        writeFileSync(bodyFile, JSON.stringify({content: buf.toString('base64'), encoding: 'base64'}));
        return bodyFile;
      })());
  console.log('blob', repo, buf.length, 'B ->', blob.sha);
  treeEntries.push({path: DIR + repo, mode: '100644', type: 'blob', sha: blob.sha});
}
const treeFile = LANE + '.tree-fix9.json';
writeFileSync(treeFile, JSON.stringify({base_tree: headCommit.tree.sha, tree: treeEntries}));
const tree = api('POST', `/repos/${REPO}/git/trees`, treeFile);
console.log('tree:', tree.sha);
const stagedLine = 'Staged link: https://portal-frontpage-fix-20261125-r11-staging.nayapower.workers.dev/';
const commitFile = LANE + '.commit-fix9.json';
writeFileSync(commitFile, JSON.stringify({
  message: "Certificate fix9 — official-set rollout on the LIVE base 2026-11-29/30, staged only.\n\nRe-based on LIVE nayanet.app/identity.html (310,386 B, v2.4, sha 1b721d5c...) and rolled onto the OFFICIAL N-icon set (preview 367,183 B sha a3ddfeac..., lock 556,933 B sha ee06238a...) harvested byte-for-byte: D5 N ball (static letter, marble spins), icon balls, enter pill. Pink-9 tile in the set as approved — untouched, 0 hits. \"This is me\" GONE altogether; \"Jump back in\" GONE altogether; date/time OUT of the middle (formatCertStamp + all 3 paint sites + certDate span removed; top-right sysClock is the one date); header \"CERTIFICATE OF THE COLLECTIVE AGREEMENT\" white, bigger, centred; one ENTER pill \"Enter NayaNET\", obsidian, thin green edge; bottom JUST the I, centred alone, opening the privacy panel with Shawn's 2026-11-29 words. Corner jewels purple by eye, no hue shift. Identity 310,386 B -> 352,919 B sha e53ce926... (delta +42,533 B).\n\nProof: build-certfix9.mjs BUILD PASS (enumerated ops, exact-count asserts, inverse ops reproduce live bytes exactly); deploy-gate-fix9.mjs ALL PASS (fingerprints, harvest byte-identity, markers, content, portal/sw unchanged); staged verifier ALL PASS on the NEW r11 worker; maker probe + independent checker probe (fresh scripts, fresh profiles, Chromium 390x844 + 1440x900 + certified-750 by real taps) — header/seal/ENTER/I/privacy all measured + screenshotted; N letter transform none at 0/3/6s; certified state shows \"Certificate Nº 424242\" only. check-design-laws.py: 3 FAILs identical to the live baseline (pre-existing), 3 WARNs color:transparent from the harvested N-letter (intentional background-clip:text). Portal FIX3 byte-identical (6284d8ba...); agreement fix8 r10 bytes unchanged (KV key agreement-v26-r10.html, NOT re-PUT).\n\n" + stagedLine + "\nWorker portal-frontpage-fix-20261125-r11-staging PUT 200 (created 2026-11-30T02:40:21Z), subdomain enabled, KV binding WELCOME_ASSETS. Old r10 worker DELETED after r11 verified by maker + checker (Gate 3); old link now 404. Nothing live, nothing to Shawn.\n\nCarried, not fixed here: (a) taken-state tap proof NOT established — registry read fires, response never lands from this VM (3 REQ / 0 RES, status stuck unknown, ENTER fail-opens to the walk; same as fix8); needs a seat where Supabase answers; (b) clock/Nº -> DIG tiles deferred (own round + Shawn's eye); (c) initial ball beside certified name unasked, not added; (d) Try-again retry button — live has none, unasked; (e) ENTER border computes 1px vs set's 1.5px (visible thin green edge either way); (f) hubNote staging placeholder mentions HUB_APP_URL (staging-only). Maker overran the 1h max (~1h58m, named in the maker report).",
  tree: tree.sha, parents: [headSha],
}));
const commit = api('POST', `/repos/${REPO}/git/commits`, commitFile);
console.log('commit:', commit.sha);
const refFile = LANE + '.ref-fix9.json';
writeFileSync(refFile, JSON.stringify({sha: commit.sha, force: false}));
const ref = api('PATCH', `/repos/${REPO}/git/refs/heads/${BRANCH}`, refFile);
console.log('ref now:', ref.object.sha);
console.log('COMMIT DONE', commit.sha);
