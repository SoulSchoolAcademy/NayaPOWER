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
  'evidence/certfix4-verify-staged.txt',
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
if (!headSha.startsWith('c8099083'))
  throw new Error('R6 branch head moved since the round started: ' + headSha);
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
  message: "Certificate fix round CERT-FIX4 2026-11-29 (on R6, c8099083 — FIX3 base, staged only)\n\n1 — Body date/time GONE: #certLiveDate (weekday + date + 6 digit tiles), its CSS, paintLiveDate/DAY_COLORS/DIGIT_COLORS JS removed. 0 occurrences of certLiveDate/paintLiveDate/dtile/liveDay in staged bytes. No other date added. Chrome clock kept (does not overlap the name).\n\n2 — Heading WHITE + BIGGER: .cert-title Marcellus 25px #ffffff, layered, centred. Measured phone 352x68 cx 195, desk 636x34 cx 720.\n\n3 — Real spinning N: flat crystal jpeg (50KB base64) + seal-star gone; seal is the harvested family orb (data-orb=n, 12 children: checkered rim CCW 120s, marble CW 110s, twin-comet flow, glyph N), reusing the file's own embedded vault orb. Flow slowed 18s->60s and recolored white->royal purple #8e24aa (brief-directed deviation from the vault's white 18s flow — Shawn's newer word 2026-11-29; structure untouched, only colour + pace overridden); underglow purple. Seal --s mirror fixed mid-round: --s first lived inline and beat every media rule (phone orb 116px in a 72px seal); it now lives only in FIX4 CSS, mirroring every container step rule-for-rule (116 / 102 max-height 820 / 72 max-width 640 / 72 panels / 88 taken / 102 min-width 641 + max-height 900 / 64 panels max-width 640 / 56 panels max-height 800). Re-proved by render: phone rest 72/72, phone typing 64/64, desk rest 102/102, desk typing 72/72.\n\n4 — ONE input style: alias input, SMART LINK, SECURE SMART MAIL ID, ENTER — same column, same width (phone 352, desk 460), same 12px radius. ENTER is a family obsidian pill with a GREEN edge #07925f (measured rgb(7,146,95)), icon orb left, white ENTER. Per-line deep-colour accents kept (link blue, mail gold).\n\n5 — Bottom = just an I: the three bottom paragraphs removed (0 occurrences). 48px family orb + 44px pearl i button (#certInfoBtn, Marcellus italic i, white rim, black centre) at bottom centre. Tap opens the privacy text IN FRAME (fixed full-screen inside the page, 390x844 / 1440x900 measured) with the exact text — alias is Smart Link, Smart Mail, identity; private by default, shared only by consent; we don't sell data, don't read messages, don't listen to calls, don't keep data — and a centred family X close returning to the certificate. No 'we never share your name' anywhere.\n\n6 — Bottom family icon: the 48px family N orb on the same line as the I, centred, harmonious.\n\n7 — Name Shawn whole: typing Shawn shows the echo whole and centred (phone 352x52 cx 195; desk 920x64 cx 720), no overlap. 'already claimed' stays registry-driven from the Supabase lookup only — nothing faked; in the probe Supabase was unreachable through the forwarder (ERR_CERT_AUTHORITY_INVALID), so no status showed and taken/certified states are proven in bytes only.\n\n8 — No unasked changes: Portal, Walkthrough, Hub, frame, corner jewels, footer untouched. Portal + agreement byte-identical to FIX3 (portal 6284d8ba..., agreement 1e154f5a...); KV agreement key NOT re-PUT.\n\nJudgment call: regalia (Certificate Nº + Certified date, hidden until certified) kept — certificate standard, not the live body date box.\n\nProof: verify-certfix4.mjs 18/18 PASS on staged (staged == lane on /, /identity.html, /agreement, /sw.js + all 1-8 assertions); probe-certfix4.py real Chromium renders 390x844 + 1440x900, rest + typing + privacy open/close, checked by eye (screenshots in evidence/); check-design-laws.py 2 FAIL / 1 WARN — identical to the FIX3 base (pre-existing .naya-btn + .activate-btn.dim rgba lines; the .dim line is superseded in the cascade by the green FIX4 override, rendered border measured green). Zero new violations. Probe limits: Google Fonts + Supabase fail through the forwarder (ERR_CERT_AUTHORITY_INVALID), so the probe renders Marcellus in fallback serif and cannot render-prove certified/taken states; spin is proven structurally + by durations in bytes, stills cannot show it.\n\nBuilds: build-certfix4.mjs all asserts PASS (identity 357,972 B, sha d1671868...); worker-consolidated.js 14,362,659 B, sha 61dd392d...; staged worker portal-frontpage-fix-20261125-r6-staging: / = 6284d8ba..., /identity.html = d1671868..., /agreement = 1e154f5a.... Nothing live, nothing to Shawn. The one-hour max was already overrun when this session resumed (per the handoff) — stated plainly in the maker report.",
  tree: tree.sha, parents: [headSha],
}));
const commit = api('POST', `/repos/${REPO}/git/commits`, commitFile);
console.log('commit:', commit.sha);
const refFile = LANE + 'evidence/.ref-certfix4.json';
writeFileSync(refFile, JSON.stringify({sha: commit.sha, force: false}));
const ref = api('PATCH', `/repos/${REPO}/git/refs/heads/${BRANCH}`, refFile);
console.log('ref now:', ref.object.sha);
console.log('COMMIT DONE', commit.sha);
