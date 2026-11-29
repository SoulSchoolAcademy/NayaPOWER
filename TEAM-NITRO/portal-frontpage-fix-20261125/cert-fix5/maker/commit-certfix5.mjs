// File the CERT-FIX5 round to the EXISTING branch
// portal-frontpage-fix-20261125-r6 (HEAD e4cedd58...), as a new commit on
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
const DIR = 'TEAM-NITRO/portal-frontpage-fix-20261125/cert-fix5/maker/';
const FILES = ['identity.html', 'portal.html', 'agreement-certfix1.html',
  'worker-consolidated.js', 'worker-meta.json', 'sw.js',
  'build-certfix5.mjs', 'build-worker-certfix5.mjs',
  'verify-certfix5.mjs', 'commit-certfix5.mjs',
  'MAKER-REPORT-CERT-FIX5.md',
  'evidence/design-laws-cf5-identity-base.txt', 'evidence/design-laws-cf5-identity.txt',
  'evidence/certfix5-verify-staged.txt', 'naya-icon-256.png',
  'evidence/probe-certfix5.py', 'evidence/cf5-probe-log.json',
  'evidence/cf5-phone-rest.png', 'evidence/cf5-phone-typing.png', 'evidence/cf5-phone-privacy.png', 'evidence/cf5-phone-certsim.png',
  'evidence/cf5-desk-rest.png', 'evidence/cf5-desk-typing.png', 'evidence/cf5-desk-privacy.png', 'evidence/cf5-desk-certsim.png',
  'evidence/cf5-phone-seal-t0.png', 'evidence/cf5-phone-seal-t10.png', 'evidence/cf5-phone-seal-t20.png',
  'evidence/cf5-desk-seal-t0.png', 'evidence/cf5-desk-seal-t10.png', 'evidence/cf5-desk-seal-t20.png'];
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
if (!headSha.startsWith('e4cedd58'))
  throw new Error('R6 branch head moved since FIX5 started: ' + headSha);
const headCommit = api('GET', `/repos/${REPO}/git/commits/${headSha}`);
console.log('head tree:', headCommit.tree.sha);
const treeEntries = [];
for (const f of FILES) {
  const buf = readFileSync(LANE + f);
  const blob = buf.length > 1024 * 1024
    ? apiPipe('POST', `/repos/${REPO}/git/blobs`, LANE + f)
    : api('POST', `/repos/${REPO}/git/blobs`, (() => {
        const bodyFile = LANE + 'evidence/.blob-certfix5-' + f.replace(/[^a-z0-9]/gi, '_') + '.json';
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
  message: "Certificate fix round CERT-FIX5 2026-11-29 — captain's eye walk 09:18-09:20 MST, items 1-6 (on e4cedd58, staged only)\n\n1 — Date AND time GONE altogether. Header clock deleted (sys-clock HTML+CSS, tickClock, the file's only setInterval). Certificate-line date/time deleted (formatCertStamp — the \"NOVEMBER 28, 2026 · 20:13 UTC\" painter — plus dead formatCertDate); all three paint sites now paint just 'Certified'. Regalia keeps \"Certificate Nº 000927 · Certified\". 0 occurrences of sysClock/tickClock/formatCertStamp/formatCertDate/UTC/November/setInterval in staged bytes and in the rendered face text at both widths. No live clock anywhere.\n\n2 — The N visibly spins, slow, equal both sides — AND stays upright. The two halves cannot both be met by rotating the baked PNG (a rotating PNG is tilted most of the time and reads like a Z — FIX4's own stills caught it at ~35°). The OFFICIAL N (OFFICAL_N.png, sha 9da7396c..., re-verified) stays byte-for-byte, upright, never rotating; the spin is the orbit ring around the seal (laws §1: circles get flow) — white + royal-purple arcs, 60s linear, same phone and desktop. The 120s whole-image spin (seal-spin) is deleted. Timed renders: orbit 11° → 73° → 134° over 20s at both widths, N at 0.0° throughout. (Why the eye saw \"no spin\" in FIX4: 120s is 3°/s — static over a glance — and the animation restarts at 0° on every load.) Probe fix: the old centring lived in the spin keyframes, so the static rule now carries translate(-50%,-50%) itself — without it the seal went black.\n\n3 — Bottom: I just ABOVE a MUCH bigger emblem, centred column. Emblem 48px -> 120px phone / 150px desk. The extra round gem below (plaque frame-stone) and the footer bar are removed (eye-named bottom clutter under \"bottom is JUST an I\", identity.html only). Certified-state guard (probe-measured): the welcome-back document is fuller, so on desk the emblem steps to 60px and the foot zone margin eases 32 -> 24, so the whole row ends at 895 inside the 900 plaque (it ran 48-70px past and was visibly sliced); phone certified fits at 120px (783 vs 808).\n\n4 — Heading clearly bigger: 25px -> 28px phone / 40px desk, Marcellus white layered, centred. Phone caps at 28px for a measured reason: \"COLLECTIVE AGREEMENT\" is 364px at 30px against the 352px column, so 30px wraps to three lines and overflows into \"This certifies that\" (caught by probe twice); 28px holds two lines with 12px slack in the fallback serif. Deviation from law §2.3 (headlines 25) by Shawn's newer word via the eye walk; named in the report.\n\n5 — KEPT EXACTLY: name whole/unclipped; ENTER black obsidian pill, thin green edge (rgb(7,146,95) measured both widths), white ENTER; I-panel in-frame with the exact headline + privacy text, X closes cleanly.\n\n6 — Fresh claim form proven in a FRESH browser profile (empty localStorage): type \"Shawn\", name whole/unclipped (phone 352x52 cx 195, desk 920x64 cx 720), all four blocks same aligned style (phone 352 wide, desk 460 wide, all centred), ENTER green. No code change needed — the eye had only ever seen the welcome-back state on a device with a saved alias.\n\nProof: build-certfix5.mjs 24/24 PASS (identity 733,120 B, sha 9a8ad085...); verify-certfix5.mjs 22/22 PASS on staged (staged == lane on /, /identity.html, /agreement, /sw.js + all 1-6 assertions); probe-certfix5.py real Chromium renders 390x844 + 1440x900, rest + timed seal clips + typing + privacy + certified-layout simulation, checked by eye (screenshots in evidence/). check-design-laws.py 2 FAIL / 1 WARN — identical to the FIX4 base (pre-existing lines only). Zero new violations. Probe limits: Google Fonts + Supabase fail through the forwarder (ERR_CERT_AUTHORITY_INVALID), so Marcellus renders in fallback serif in the probe and certified/taken registry states are proven in bytes + DOM simulation only.\n\nBuilds: worker-consolidated.js 14,737,911 B, sha 3cc2cf31...; staged worker portal-frontpage-fix-20261125-r6-staging: / = 6284d8ba..., /identity.html = 9a8ad085..., /agreement = 1e154f5a.... Portal + agreement byte-identical to FIX3. Nothing live, nothing to Shawn.",
  tree: tree.sha, parents: [headSha],
}));
const commit = api('POST', `/repos/${REPO}/git/commits`, commitFile);
console.log('commit:', commit.sha);
const refFile = LANE + 'evidence/.ref-certfix4.json';
writeFileSync(refFile, JSON.stringify({sha: commit.sha, force: false}));
const ref = api('PATCH', `/repos/${REPO}/git/refs/heads/${BRANCH}`, refFile);
console.log('ref now:', ref.object.sha);
console.log('COMMIT DONE', commit.sha);
