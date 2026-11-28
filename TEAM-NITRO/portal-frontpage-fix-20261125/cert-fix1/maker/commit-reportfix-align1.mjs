// Follow-up: file the corrected Commit section of MAKER-REPORT-ALIGN1.md
// (the first commit filed the report while its own sha was still a TODO).
// Same git-data path as commit-align1.mjs; parent = bfc20a9e (ALIGN1 head).
import {readFileSync, writeFileSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
const GH = '/home/hatch/workspace/custom-connectors/custom.legacy-github/bin/gh-app-api';
const REPO = 'SoulSchoolAcademy/NayaPOWER';
const BRANCH = 'portal-frontpage-fix-20261125-r6';
const LANE = new URL('./', import.meta.url).pathname;
const DIR = 'TEAM-NITRO/portal-frontpage-fix-20261125/cert-fix1/maker/';
const api = (method, path, bodyFile) => {
  const args = [method, path];
  if (bodyFile) args.push('@' + bodyFile);
  return JSON.parse(execFileSync(GH, args, {encoding: 'utf8', maxBuffer: 64 * 1024 * 1024}));
};
const headRef = api('GET', `/repos/${REPO}/git/ref/heads/${BRANCH}`);
const headSha = headRef.object.sha;
console.log('head:', headSha);
if (!headSha.startsWith('bfc20a9e')) throw new Error('head moved: ' + headSha);
const headCommit = api('GET', `/repos/${REPO}/git/commits/${headSha}`);
const buf = readFileSync(LANE + 'MAKER-REPORT-ALIGN1.md');
const bodyFile = LANE + 'evidence/.blob-reportfix.json';
writeFileSync(bodyFile, JSON.stringify({content: buf.toString('base64'), encoding: 'base64'}));
const blob = api('POST', `/repos/${REPO}/git/blobs`, bodyFile);
console.log('blob MAKER-REPORT-ALIGN1.md', buf.length, 'B ->', blob.sha);
const treeFile = LANE + 'evidence/.tree-reportfix.json';
writeFileSync(treeFile, JSON.stringify({base_tree: headCommit.tree.sha, tree: [{path: DIR + 'MAKER-REPORT-ALIGN1.md', mode: '100644', type: 'blob', sha: blob.sha}, {path: DIR + 'commit-reportfix-align1.mjs', mode: '100644', type: 'blob', sha: (await (async () => { const b2 = readFileSync(LANE + 'commit-reportfix-align1.mjs'); const bf2 = LANE + 'evidence/.blob-reportfix2.json'; writeFileSync(bf2, JSON.stringify({content: b2.toString('base64'), encoding: 'base64'})); return api('POST', `/repos/${REPO}/git/blobs`, bf2); })()).sha}]}));
const tree = api('POST', `/repos/${REPO}/git/trees`, treeFile);
console.log('tree:', tree.sha);
const commitFile = LANE + 'evidence/.commit-reportfix.json';
writeFileSync(commitFile, JSON.stringify({message: "ALIGN1 report: record the real commit sha (bfc20a9e) in the Commit section — the first filing carried a TODO placeholder for its own sha.", tree: tree.sha, parents: [headSha]}));
const commit = api('POST', `/repos/${REPO}/git/commits`, commitFile);
console.log('commit:', commit.sha);
const refFile = LANE + 'evidence/.ref-reportfix.json';
writeFileSync(refFile, JSON.stringify({sha: commit.sha, force: false}));
const ref = api('PATCH', `/repos/${REPO}/git/refs/heads/${BRANCH}`, refFile);
console.log('ref now:', ref.object.sha);
console.log('COMMIT DONE', commit.sha);
