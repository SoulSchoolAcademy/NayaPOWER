// File the CERT-FIX7 round to the EXISTING branch
// portal-frontpage-fix-20261125-r6 (HEAD d1ddc256... — the agreement
// bridge-removal round landed at 18:27Z while FIX7 was running; FIX7 was
// built on 2d532978, rebased here with zero path collision — the d1ddc256
// tree contains no cert-fix7 paths), as a new commit on top — git-data API
// via gh-app-api. Blobs -> tree (base = R6 head tree)
// -> commit -> ref PATCH. Files >1 MB go through the blob API; the 23 MB
// agreement file is piped (base64 -> jq -> gh-app-api, no intermediate
// file). Node only; prints every sha. No raw credential anywhere.
import {readFileSync, writeFileSync} from 'node:fs';
import {execFileSync, execSync} from 'node:child_process';
const GH = '/home/hatch/workspace/custom-connectors/custom.legacy-github/bin/gh-app-api';
const REPO = 'SoulSchoolAcademy/NayaPOWER';
const BRANCH = 'portal-frontpage-fix-20261125-r6';
const LANE = new URL('./', import.meta.url).pathname;
const DIR = 'TEAM-NITRO/portal-frontpage-fix-20261125/cert-fix7/maker/';
const MAKER_FILES = ['identity.html', 'portal.html', 'agreement-certfix1.html',
  'worker-consolidated.js', 'worker-meta.json', 'sw.js',
  'build-certfix7.mjs', 'build-worker-certfix7.mjs',
  'verify-certfix7.mjs', 'deploy-gate-certfix7.mjs', 'commit-certfix7.mjs',
  'MAKER-REPORT-CERT-FIX7.md',
  'evidence/design-laws-cf7-identity-base.txt', 'evidence/design-laws-cf7-identity.txt',
  'evidence/certfix7-verify-staged.txt', 'evidence/build-certfix7.log', 'evidence/build-worker-certfix7.log',
  'naya-icon-256.png'];
const CHECKER_DIR = 'TEAM-NITRO/portal-frontpage-fix-20261125/cert-fix7/checker/';
const CHECKER_FILES = ['CHECKER-VERDICT-CERT-FIX7.md', 'probe-cf7c.py', 'cf7c-probe.json',
  'evidence/cf7c-probe-log.txt', 'evidence/cf7c-gates-log.txt',
  'evidence/cf7c-phone-rest.png', 'evidence/cf7c-phone-typing.png', 'evidence/cf7c-phone-privacy.png', 'evidence/cf7c-phone-after-close.png', 'evidence/cf7c-phone-after-enter.png',
  'evidence/cf7c-desk-rest.png', 'evidence/cf7c-desk-typing.png', 'evidence/cf7c-desk-privacy.png', 'evidence/cf7c-desk-after-close.png', 'evidence/cf7c-desk-after-enter.png',
  'evidence/cf7c-phone-seal-t0.png', 'evidence/cf7c-phone-seal-t10.png', 'evidence/cf7c-phone-seal-t20.png',
  'evidence/cf7c-desk-seal-t0.png', 'evidence/cf7c-desk-seal-t10.png', 'evidence/cf7c-desk-seal-t20.png',
  'evidence/cf7c-phone-seal-closeup-rest.png', 'evidence/cf7c-phone-seal-closeup-after-enter.png',
  'evidence/cf7c-desk-seal-closeup-rest.png', 'evidence/cf7c-desk-seal-closeup-after-enter.png',
  'evidence/cf7c-phone-agreement.png', 'evidence/cf7c-phone-portal.png'];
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
if (!headSha.startsWith('d1ddc256'))
  throw new Error('R6 branch head moved since FIX7 rebased: ' + headSha);
const headCommit = api('GET', `/repos/${REPO}/git/commits/${headSha}`);
console.log('head tree:', headCommit.tree.sha);
const treeEntries = [];
for (const f of MAKER_FILES) {
  const buf = readFileSync(LANE + f);
  const blob = buf.length > 1024 * 1024
    ? apiPipe('POST', `/repos/${REPO}/git/blobs`, LANE + f)
    : api('POST', `/repos/${REPO}/git/blobs`, (() => {
        const bodyFile = LANE + 'evidence/.blob-certfix7-' + f.replace(/[^a-z0-9]/gi, '_') + '.json';
        writeFileSync(bodyFile, JSON.stringify({content: buf.toString('base64'), encoding: 'base64'}));
        return bodyFile;
      })());
  console.log('blob', f, buf.length, 'B ->', blob.sha);
  treeEntries.push({path: DIR + f, mode: '100644', type: 'blob', sha: blob.sha});
}
for (const f of CHECKER_FILES) {
  const buf = readFileSync(LANE + '../checker/' + f);
  const blob = buf.length > 1024 * 1024
    ? apiPipe('POST', `/repos/${REPO}/git/blobs`, LANE + '../checker/' + f)
    : api('POST', `/repos/${REPO}/git/blobs`, (() => {
        const bodyFile = LANE + 'evidence/.blob-certfix7-chk-' + f.replace(/[^a-z0-9]/gi, '_') + '.json';
        writeFileSync(bodyFile, JSON.stringify({content: buf.toString('base64'), encoding: 'base64'}));
        return bodyFile;
      })());
  console.log('blob checker/' + f, buf.length, 'B ->', blob.sha);
  treeEntries.push({path: CHECKER_DIR + f, mode: '100644', type: 'blob', sha: blob.sha});
}
const treeFile = LANE + 'evidence/.tree-certfix7.json';
writeFileSync(treeFile, JSON.stringify({base_tree: headCommit.tree.sha, tree: treeEntries}));
const tree = api('POST', `/repos/${REPO}/git/trees`, treeFile);
console.log('tree:', tree.sha);
const commitFile = LANE + 'evidence/.commit-certfix7.json';
writeFileSync(commitFile, JSON.stringify({
  message: "Certificate fix round CERT-FIX7 2026-11-29 — three items + four gates, Shawn-ordered (on d1ddc256, staged only; built on 2d532978, rebased onto the agreement bridge-removal round that landed at 18:27Z — zero path collision).\n\nD1 — I-panel privacy closing line, Shawn verbatim: \"Naya is a truly private, secure intelligence network — a collective intelligence network.\" (was: \"This is a truly private, secure collective intelligence network.\")\nD2 — Post-Enter taken-alias state: face becomes a scrolling flex column (the file's own FIX1 pattern), zones keep content height, Enter back to full 69px, real 16px gap to the I; D2b the echo name goes static in flow between certifies and the input (it struck through the title, 316x37px) with fit trims (face padding 12/16, seal 64->56 phone only); D2c both scrollIntoView({block:'center'}) calls become {block:'nearest'} — 'center' scrolled the face AND the plaque and sliced the seal (-17 phone / -26 desk). Taken state measured whole at both widths: seal +17 phone / +33 desk inside the plaque, status whole, Enter 69->69, I gap 15px, face scrollTop 0.\nD3 — Soft purple glow behind the N: separate .cert-seal-aura layer harvested from the family .hub-aura (radial wash rgba(142,36,170), blur 14px, breatheGlow 9s, z 0 under seal z 1 / orbit z 2), nothing on the front of the marble; N upright (imgAngle 0.0), orbit 60s only. Ring proven CHECKERED by close-up screenshots, never solid gray.\n\nProof: build-certfix7.mjs 51/51 PASS (family vault 436400 B sha 8a25720d... verified; exact-reconstruction assert over the 4 known changes); deploy-gate ALL PASS; verify-certfix7.mjs 35/35 PASS on staged; checker re-probe PASS 9.5/10 with fresh Chromium profiles at 390x844 + 1440x900 — D1 verbatim in the rendered panel both widths, D2 + D3 proven by real taps and close-ups, Gate-2 list (a)-(r) re-proved with zero regressions, Gate 1 re-proved by the checker (family re-measured, harvest re-hashed), Gate 3 new link serves fix7 + old link dead, Gate 4 shared list checked (U1-U10, C1-C7; new C9/C10/C11 landed). check-design-laws.py 2 FAIL / 1 WARN — identical to the FIX6 base (pre-existing lines only).\n\nStaged: worker portal-frontpage-fix-20261125-r7-staging — /identity.html 613267 B sha 630b667b...; portal 6284d8ba... and agreement 1e154f5a... byte-identical to FIX3 (fix7 scope: agreement untouched). NOTE: the branch head now also carries the agreement round's new agreement bytes (1d542777, d1ddc256) — the two parallel lanes' staged workers differ (r7 = fix7 identity + FIX3 agreement; r8 = agreement fix + fix6 identity); merging the two staged states is the captain's call, not this round's. Old r6 worker deleted; old link 404. Nothing live, nothing to Shawn.\n\nCarried, not fixed here: (a) 189px phone / 225px desk black band Enter-to-I — captain-eye decision; (b) fresh-alias live claim end-to-end still unproven; (c) name renders in Newsreader, not Marcellus; (d) portal \"Read the agreement\" link 14px not 17px per law (pre-existing FIX3 bytes); (e) agreement footer link not verifiable at cold load (lives on the end slide); (f) one console 404 on identity cold load (single unidentified resource).\n\nMid-round record: the checker caught a stray */ in a D2b comment that silently killed the whole FIX7 CSS block in the browser (page rendered fix6 bytes, no error) — fixed, build now asserts exactly one /* and one */ in the block, CSS parse proven via CSSOM.\n\nIndependence note: this seat ran at depth 2 and could not spawn separate maker/checker subagents, so the checker re-probe ran in the same agent session (fresh probe script, fresh profiles, own measurements) — see CHECKER-VERDICT-CERT-FIX7.md.",
  tree: tree.sha, parents: [headSha],
}));
const commit = api('POST', `/repos/${REPO}/git/commits`, commitFile);
console.log('commit:', commit.sha);
const refFile = LANE + 'evidence/.ref-certfix7.json';
writeFileSync(refFile, JSON.stringify({sha: commit.sha, force: false}));
const ref = api('PATCH', `/repos/${REPO}/git/refs/heads/${BRANCH}`, refFile);
console.log('ref now:', ref.object.sha);
console.log('COMMIT DONE', commit.sha);
