// File the CERT-FIX6 round to the EXISTING branch
// portal-frontpage-fix-20261125-r6 (HEAD 85361d4c...), as a new commit on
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
const DIR = 'TEAM-NITRO/portal-frontpage-fix-20261125/cert-fix6/maker/';
const FILES = ['identity.html', 'portal.html', 'agreement-certfix1.html',
  'worker-consolidated.js', 'worker-meta.json', 'sw.js',
  'build-certfix6.mjs', 'build-worker-certfix6.mjs',
  'verify-certfix6.mjs', 'commit-certfix6.mjs',
  'MAKER-REPORT-CERT-FIX6.md',
  'evidence/design-laws-cf6-identity-base.txt', 'evidence/design-laws-cf6-identity.txt',
  'evidence/certfix6-verify-staged.txt', 'naya-icon-256.png', 'evidence/family-outline.cjs',
  'evidence/probe-certfix6.py', 'evidence/cf6-probe-log.json',
  'evidence/cf6-phone-rest.png', 'evidence/cf6-phone-typing.png', 'evidence/cf6-phone-privacy.png', 'evidence/cf6-phone-certsim.png',
  'evidence/cf6-desk-rest.png', 'evidence/cf6-desk-typing.png', 'evidence/cf6-desk-privacy.png', 'evidence/cf6-desk-certsim.png',
  'evidence/cf6-phone-seal-t0.png', 'evidence/cf6-phone-seal-t10.png', 'evidence/cf6-phone-seal-t20.png',
  'evidence/cf6-desk-seal-t0.png', 'evidence/cf6-desk-seal-t10.png', 'evidence/cf6-desk-seal-t20.png'];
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
if (!headSha.startsWith('85361d4c'))
  throw new Error('R6 branch head moved since FIX6 started: ' + headSha);
const headCommit = api('GET', `/repos/${REPO}/git/commits/${headSha}`);
console.log('head tree:', headCommit.tree.sha);
const treeEntries = [];
for (const f of FILES) {
  const buf = readFileSync(LANE + f);
  const blob = buf.length > 1024 * 1024
    ? apiPipe('POST', `/repos/${REPO}/git/blobs`, LANE + f)
    : api('POST', `/repos/${REPO}/git/blobs`, (() => {
        const bodyFile = LANE + 'evidence/.blob-certfix6-' + f.replace(/[^a-z0-9]/gi, '_') + '.json';
        writeFileSync(bodyFile, JSON.stringify({content: buf.toString('base64'), encoding: 'base64'}));
        return bodyFile;
      })());
  console.log('blob', f, buf.length, 'B ->', blob.sha);
  treeEntries.push({path: DIR + f, mode: '100644', type: 'blob', sha: blob.sha});
}
const treeFile = LANE + 'evidence/.tree-certfix6.json';
writeFileSync(treeFile, JSON.stringify({base_tree: headCommit.tree.sha, tree: treeEntries}));
const tree = api('POST', `/repos/${REPO}/git/trees`, treeFile);
console.log('tree:', tree.sha);
const commitFile = LANE + 'evidence/.commit-certfix6.json';
writeFileSync(commitFile, JSON.stringify({
  message: "Certificate fix round CERT-FIX6 2026-11-29 — Shawn's addition, same morning (on 85361d4c, staged only). SUPERSEDES FIX5 item 3 (emblem bigger).\n\n1 — Emblem OUT of the bottom entirely. Bottom is JUST the I, centred, nothing beside it, nothing below it. The emblem img + its data URI + every emblem CSS rule are gone (identity 733,120 -> 609,245 B). The I (44px, untouched) is bottom-anchored: the foot zone stretches to its band and the foot row takes the free space above it (margin-top:auto), so ENTER stays directly beneath the input (harness gate) and the I sits at the frame's bottom edge — phone rest 35px above the plaque bottom, desk rest 21px, phone certified 35px, desk certified 21px. Probe fix in-round: the certified phone I floated 101px above the frame until the stretch was extended to every state.\n\n2 — The RIGHT PHONE FRAME. The family file holds no phone-frame element to harvest (its 'shell' is boards-within-boards — what the plaque already is), so the phone frame IS the plaque (ONE-BUILD: same frame, same parts). Desktop: the plaque is a centred phone-width slab — 430px, rounded 28px, floating below the full-width top bar — instead of a full-bleed void; inside it the page renders at phone sizes, so the desk view IS the phone view (slab x505-935, y64-884, whole phone visible, no page scroll). Phone: the plaque fills the screen. Long documents scroll INSIDE the phone instead of clipping (no state needs it — certified desk fits). The I panel pops up INTO the phone frame as a framed obsidian card — dimmed backdrop (the phone's labels and frame stay visible around it), 342px board with ENTER's own 6-layer depth, the I button's own pearl for the X, spring pop-in. Card inside the plaque both widths; exact headline + privacy text; X closes cleanly.\n\n3 — THE RIGHT N, NOT SPINNING UPSIDE DOWN. No code change: FIX5 already built exactly this — OFFICIAL N (OFFICAL_N.png, sha 9da7396c..., re-verified) byte-for-byte, upright, never rotating; only the orbit ring flows (white + royal-purple arcs, 60s linear). Re-proven on FIX6 bytes by timed renders: orbit 12.1° -> 75.0° -> 136.2° (phone) and 11.5° -> 74.4° -> 137.3° (desk) over 20s, N at 0.0° throughout. The 'spinning N' Shawn saw was FIX4's 120s whole-image spin in a tab opened before the FIX5 deploy (worker serves no-store, no service worker registered); a reload shows the still N with the moving orbit.\n\n4 — ENTER reads 'Enter NayaNET', not just 'ENTER'. HTML label + _unclaim restore updated; the .ab-title uppercase transform is lifted for this button only (it would have rendered 'ENTER NAYANET'). Still the black obsidian pill, thin green edge (rgb(7,146,95) measured both widths), white text.\n\n5 — PRO and professional. No flat buttons: ENTER, I, input well and link/mail lines already carry layered depth; the one flat control — the privacy X — is now the I button's own pearl. Everything centred to the Enter button (cx 195 phone / 720 desk, all blocks, all states). Desk title steps 40px -> 28px because the desk view is now a phone — the same frame, the same size as the phone title.\n\nStanding items still holding: date/time gone altogether (0 occurrences of sysClock/tickClock/formatCertStamp/formatCertDate/UTC/November/setInterval in staged bytes and in the rendered face text); heading clearly bigger (28px); name whole/unclipped; fresh claim form proven in a FRESH profile — type 'Shawn', name whole, all four blocks same aligned style, ENTER green.\n\nProof: build-certfix6.mjs 28/28 PASS (identity 609,245 B, sha 30dfeafe...); verify-certfix6.mjs 25/25 PASS on staged (staged == lane on /, /identity.html, /agreement, /sw.js + all FIX6 assertions); probe-certfix6.py real Chromium renders 390x844 + 1440x900, rest + timed seal clips + typing + privacy + certified-layout simulation, two build->deploy->probe cycles, checked by eye (screenshots in evidence/). check-design-laws.py 2 FAIL / 1 WARN — identical to the FIX5 base (pre-existing lines only). Zero new violations. Probe limits: Google Fonts + Supabase fail through the forwarder (ERR_CERT_AUTHORITY_INVALID), so Marcellus renders in fallback serif in the probe and certified/taken registry states are proven in bytes + DOM simulation only.\n\nBuilds: worker-consolidated.js 14,614,203 B, sha 6c19958e...; staged worker portal-frontpage-fix-20261125-r6-staging: / = 6284d8ba..., /identity.html = 30dfeafe..., /agreement = 1e154f5a.... Portal + agreement byte-identical to FIX3. Nothing live, nothing to Shawn.",
  tree: tree.sha, parents: [headSha],
}));
const commit = api('POST', `/repos/${REPO}/git/commits`, commitFile);
console.log('commit:', commit.sha);
const refFile = LANE + 'evidence/.ref-certfix6.json';
writeFileSync(refFile, JSON.stringify({sha: commit.sha, force: false}));
const ref = api('PATCH', `/repos/${REPO}/git/refs/heads/${BRANCH}`, refFile);
console.log('ref now:', ref.object.sha);
console.log('COMMIT DONE', commit.sha);
