// File the CERT-FIX4 round to the EXISTING branch
// portal-frontpage-fix-20261125-r6 (HEAD c8099083...), as a new commit on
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
const DIR = 'TEAM-NITRO/portal-frontpage-fix-20261125/cert-fix4/maker/';
const FILES = ['identity.html', 'portal.html', 'agreement-certfix1.html',
  'worker-consolidated.js', 'worker-meta.json', 'sw.js',
  'build-certfix4.mjs', 'build-worker-certfix4.mjs',
  'verify-certfix4.mjs', 'commit-certfix4.mjs',
  'MAKER-REPORT-CERT-FIX4.md',
  'evidence/design-laws-cf4-identity-base.txt', 'evidence/design-laws-cf4-identity.txt',
  'evidence/certfix4-verify-staged.txt', 'naya-icon-256.png',
  'evidence/probe-certfix4.py', 'evidence/cf4-probe-log.json',
  'evidence/cf4-phone-rest.png', 'evidence/cf4-phone-typing.png', 'evidence/cf4-phone-privacy.png',
  'evidence/cf4-desk-rest.png', 'evidence/cf4-desk-typing.png', 'evidence/cf4-desk-privacy.png'];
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
if (!headSha.startsWith('f0f83836'))
  throw new Error('R6 branch head moved since the addition started: ' + headSha);
const headCommit = api('GET', `/repos/${REPO}/git/commits/${headSha}`);
console.log('head tree:', headCommit.tree.sha);
const treeEntries = [];
for (const f of FILES) {
  const buf = readFileSync(LANE + f);
  const blob = buf.length > 1024 * 1024
    ? apiPipe('POST', `/repos/${REPO}/git/blobs`, LANE + f)
    : api('POST', `/repos/${REPO}/git/blobs`, (() => {
        const bodyFile = LANE + 'evidence/.blob-certfix4-' + f.replace(/[^a-z0-9]/gi, '_') + '.json';
        writeFileSync(bodyFile, JSON.stringify({content: buf.toString('base64'), encoding: 'base64'}));
        return bodyFile;
      })());
  console.log('blob', f, buf.length, 'B ->', blob.sha);
  treeEntries.push({path: DIR + f, mode: '100644', type: 'blob', sha: blob.sha});
}
const treeFile = LANE + 'evidence/.tree-certfix4.json';
writeFileSync(treeFile, JSON.stringify({base_tree: headCommit.tree.sha, tree: treeEntries}));
const tree = api('POST', `/repos/${REPO}/git/trees`, treeFile);
console.log('tree:', tree.sha);
const commitFile = LANE + 'evidence/.commit-certfix4.json';
writeFileSync(commitFile, JSON.stringify({
  message: "Certificate fix round CERT-FIX4 ADDITION 2026-11-29 — official assets verbatim (on f0f83836, staged only)\n\nShawn's addition overrides the harvest for these two elements only; everything else from CERT-FIX4 stands.\n\n1 — OFFICIAL N (OFFICAL_N.png, 186,816 B, sha 9da7396c..., 393x306, verified before use): black marble ball, purple veining, brushed silver N, checkered ring. Embedded byte-for-byte as a data URI — not redrawn, not recoloured, file untouched. It replaces the harvested family orb in the seal. The ball (ring ~211px of the 393-wide frame, centre (195,153) vs frame centre (196.5,153)) is scaled to 178.8% of the seal box so the ball renders whole at ~96% of the box, centred; the seal box is the circular window (border-radius 50% + overflow hidden) so only the ball shows while it spins. The seal box sizes (116/102/72/64/56) are the file's own rules, untouched — the img scales with its box, so the FIX4 --s mirror and the purple-flow overrides are removed as dead. Spin: the whole object, 120s linear ambient (laws 60-180s), proven live by render (transform changes over 3s; screenshots catch the N mid-rotation).\n\n2 — NAYA EMBLEM (NAYA_ICON.png, 2,654,505 B, sha 1e3deb55..., 1800x2000, verified before use): purple diamond jewel in a silver winged crown. The 2.6 MB original is NOT embedded whole — a cleanly scaled copy (256x284, LANCZOS, naya-icon-256.png, 94,786 B, sha 33df69a5...) is embedded as a data URI; the original stays the source, never redrawn. It replaces the foot-row family orb beside the I button (43x48 displayed, centred in the row).\n\n3 — I-BUTTON HEADLINE: the in-frame privacy panel now opens with the headline first, Marcellus 25px white layered, centred: 'Claim your smart name — one person, one route, forever.' — then the privacy text already briefed. No 'we never share your name'.\n\nProof: verify-certfix4.mjs 20/20 PASS on staged (staged == lane on /, /identity.html, /agreement, /sw.js + all 1-8 assertions + the three addition assertions); probe-certfix4.py real Chromium renders 390x844 + 1440x900, rest + typing + privacy open/close, checked by eye (screenshots in evidence/): OFFICIAL N whole and centred with the ring visible, spinning (N caught mid-rotation in stills); emblem beside the I; headline first in the panel; name Shawn whole; ENTER green. Seal img natural 393x306 complete, animation seal-spin 120s, spinning true at both widths; emblem natural 256x284 complete. check-design-laws.py 2 FAIL / 1 WARN — identical to the FIX3 base (pre-existing lines only). Zero new violations. Probe limits (same as before): Google Fonts + Supabase fail through the forwarder (ERR_CERT_AUTHORITY_INVALID), so Marcellus renders in fallback serif in the probe and certified/taken states are proven in bytes only.\n\nBuilds: build-certfix4.mjs 29 PASS / 0 FAIL (identity 731,443 B, sha f55090c6...); worker-consolidated.js 14,736,123 B, sha 0f500c4a...; staged worker portal-frontpage-fix-20261125-r6-staging: / = 6284d8ba..., /identity.html = f55090c6..., /agreement = 1e154f5a.... Portal + agreement byte-identical to FIX3. Nothing live, nothing to Shawn.",
  tree: tree.sha, parents: [headSha],
}));
const commit = api('POST', `/repos/${REPO}/git/commits`, commitFile);
console.log('commit:', commit.sha);
const refFile = LANE + 'evidence/.ref-certfix4.json';
writeFileSync(refFile, JSON.stringify({sha: commit.sha, force: false}));
const ref = api('PATCH', `/repos/${REPO}/git/refs/heads/${BRANCH}`, refFile);
console.log('ref now:', ref.object.sha);
console.log('COMMIT DONE', commit.sha);
