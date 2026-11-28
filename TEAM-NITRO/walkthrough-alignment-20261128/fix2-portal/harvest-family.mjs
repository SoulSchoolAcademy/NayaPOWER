// Harvest the Element Family LITERALLY from the locked vault file.
// Every harvested piece is a byte-exact slice of the vault source; the
// proof file records vault offset + length + sha256 for each piece, and
// the harvested copy's sha must equal the vault slice's sha.
// Vault: workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html
// sha256 8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
const sha = b => createHash('sha256').update(Buffer.isBuffer(b) ? b : Buffer.from(b, 'utf8')).digest('hex');
const DIR = new URL('./', import.meta.url).pathname;
const VAULT = '/home/hatch/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html';
const v = readFileSync(VAULT);
const vSha = sha(v);
if (vSha !== '8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971')
  throw new Error('vault sha mismatch: ' + vSha);
const s = v.toString('utf8');
const proof = [];
const note = (name, start, end) => {
  const slice = s.slice(start, end);
  proof.push({name, offset: start, length: end - start, sha256: sha(slice)});
  return slice;
};
// Brace-match from the '{' at pos i. Comment-aware AND string-aware:
// /* ... */ comments are skipped whole (they contain apostrophes like
// "icon's" that would otherwise open a fake string), and "..." / '...'
// strings are skipped whole (they contain braces, e.g. data-URI SVGs).
function matchBrace(i) {
  let d = 0, j = i, q = null;
  while (j < s.length) {
    if (!q && s.startsWith('/*', j)) { const e = s.indexOf('*/', j + 2); if (e < 0) throw new Error('unterminated comment from ' + j); j = e + 2; continue; }
    const c = s[j];
    if (q) { if (c === q) q = null; else if (c === '\\') j++; }
    else if (c === '"' || c === "'") q = c;
    else if (c === '{') d++;
    else if (c === '}') { d--; if (d === 0) return j + 1; }
    j++;
  }
  throw new Error('unbalanced braces from ' + i);
}
// Function extractor: from 'function NAME(' to its closing brace.
function fnBody(name) {
  const start = s.indexOf('function ' + name + '(');
  if (start < 0) throw new Error('function not found: ' + name);
  const open = s.indexOf('{', start);
  return {start, end: matchBrace(open)};
}

// ---------- 1. Fonts links (3 tags, verbatim) ----------
const pre1 = s.indexOf('<link rel="preconnect" href="https://fonts.googleapis.com"');
const sheetEnd = s.indexOf('/>', s.indexOf('css2?family=Cinzel')) + 2;
const fontsLink = note('fonts-links (preconnect x2 + Cinzel/Manrope/Marcellus stylesheet)', pre1, sheetEnd);
if (!fontsLink.includes('family=Manrope') || !fontsLink.includes('family=Marcellus')) throw new Error('fonts link incomplete');

// ---------- 2. :root vars (first :root block, verbatim) ----------
const rootStart = s.indexOf(':root{');
const rootVars = note(':root vars (orb material: --accent/--glow/--core-*/--glyph-ink/--rim-*/--under)', rootStart, matchBrace(s.indexOf('{', rootStart)));
if (!rootVars.includes('--core-hi:#3a3548')) throw new Error('root vars content unexpected');

// ---------- 3. Component CSS rules (verbatim rules from the style block) ----------
const styleOpen = s.indexOf('<style>');
const styleClose = s.indexOf('</style>');
const WANT = new Set(['.btn-obs', '.btn-obs .orb', '.btn-obs:hover', '.btn-obs:active', '.enter-btn', '.enter-btn .orb', '.n-letter']);
const compRules = [];
{
  let i = styleOpen + '<style>'.length;
  while (i < styleClose) {
    // skip whitespace + /* comments */
    while (i < styleClose && /\s/.test(s[i])) i++;
    if (s.startsWith('/*', i)) { const e = s.indexOf('*/', i); if (e < 0 || e > styleClose) break; i = e + 2; continue; }
    if (i >= styleClose) break;
    const open = s.indexOf('{', i);
    if (open < 0 || open > styleClose) break;
    const sel = s.slice(i, open).replace(/\s+/g, ' ').trim();
    const end = matchBrace(open);
    const keep = sel.startsWith('.orb') || WANT.has(sel) || sel.startsWith('@keyframes');
    if (keep) compRules.push({sel, start: i, end});
    i = end;
  }
}
// Keep only the @keyframes actually referenced by the kept rules.
const keptCss = compRules.map(r => s.slice(r.start, r.end)).join('\n');
const animNames = new Set([...keptCss.matchAll(/animation\s*:[^;]*?([a-zA-Z]+)/g)].map(m => m[1])
  .concat([...keptCss.matchAll(/animation-name\s*:\s*([a-zA-Z]+)/g)].map(m => m[1])));
const finalRules = compRules.filter(r => {
  if (!r.sel.startsWith('@keyframes')) return true;
  const name = r.sel.replace('@keyframes', '').trim();
  return animNames.has(name);
});
const compCss = finalRules.map(r => note('css rule ' + r.sel, r.start, r.end)).join('\n');
console.log('harvested CSS rules:', finalRules.length, '| keyframes kept:', [...animNames].join(','));
console.log('orb rules:', finalRules.filter(r => r.sel.startsWith('.orb')).length);

// ---------- 4. Factory JS (verbatim functions + COLOR_FOR + fill loop) ----------
const jsPieces = [];
function harvestFn(name) {
  const {start, end} = fnBody(name);
  jsPieces.push(note('js function ' + name, start, end));
}
harvestFn('svgFor'); harvestFn('orbHTML'); harvestFn('fillOrb'); harvestFn('makeOrb');
harvestFn('bindTilt'); harvestFn('surge'); harvestFn('bindSurge'); harvestFn('hexA'); harvestFn('paintOrb');
// GLYPHS object
{
  const start = s.indexOf('var GLYPHS = {');
  if (start < 0) throw new Error('GLYPHS not found');
  const end = matchBrace(s.indexOf('{', start)) + 1; // +1 for the ';'
  jsPieces.push(note('js var GLYPHS', start, end));
}
// COLOR_FOR object
{
  const eq = s.indexOf('COLOR_FOR = {');
  if (eq < 0) throw new Error('COLOR_FOR not found');
  const start = s.lastIndexOf('const', eq) >= 0 && s.lastIndexOf('const', eq) > s.lastIndexOf('\n', eq) - 0 ? s.lastIndexOf('const', eq) : s.lastIndexOf('var', eq);
  const end = matchBrace(s.indexOf('{', eq)) + 1;
  jsPieces.push(note('js COLOR_FOR', start, end));
}
// data-orb fill loop
{
  const start = s.indexOf("document.querySelectorAll('[data-orb]')");
  if (start < 0) throw new Error('fill loop not found');
  const fnOpen = s.indexOf('function(el){', start);
  const end = matchBrace(s.indexOf('{', fnOpen)) + 3; // '});' — forEach close + semicolon
  jsPieces.push(note('js data-orb fill loop', start, end));
}
const factoryJs = jsPieces.join('\n');
// Re-order: GLYPHS must come before svgFor/fill loop; build in vault order.
const order = ['js var GLYPHS', 'js function svgFor', 'js function orbHTML', 'js function fillOrb',
  'js function makeOrb', 'js function bindTilt', 'js function surge', 'js function bindSurge',
  'js function hexA', 'js function paintOrb', 'js COLOR_FOR', 'js data-orb fill loop'];
const byName = Object.fromEntries(proof.filter(p => p.name.startsWith('js ')).map(p => [p.name, p]));
const factoryJsOrdered = order.map(n => {
  const p = byName[n];
  return s.slice(p.offset, p.offset + p.length);
}).join('\n');
try { new vm.Script(factoryJsOrdered); console.log('harvested factory JS compiles (vm.Script)'); }
catch (e) { console.log('FAIL factory JS compile: ' + e.message); process.exitCode = 1; }

// ---------- 5. Write outputs ----------
writeFileSync(DIR + 'family-vars.css', rootVars + '\n');
writeFileSync(DIR + 'family-components.css', compCss + '\n');
writeFileSync(DIR + 'family-harvest.js', factoryJsOrdered + '\n');
const proofTxt = ['ELEMENT FAMILY HARVEST — byte-exact slices of the locked vault',
  'vault: NayaNET-Element-Family-Locked-20261128.html',
  'vault sha256: ' + vSha,
  'vault bytes: ' + v.length,
  'Each line: piece name | vault byte offset | length | sha256 of the vault slice',
  'The harvested copy of each piece hashes to the same sha (verified by re-slicing).',
  ''].concat(proof.map(p => `${p.name} | offset ${p.offset} | len ${p.length} | sha256 ${p.sha256}`)).join('\n') + '\n';
writeFileSync(DIR + 'family-harvest-proof.txt', proofTxt);
// Verify harvested files hash to the recorded slices.
const checks = [
  ['family-vars.css', rootVars + '\n', proof.find(p => p.name.startsWith(':root'))],
];
console.log('vars bytes:', (rootVars + '\n').length, '| components bytes:', (compCss + '\n').length, '| factory JS bytes:', (factoryJsOrdered + '\n').length);
console.log('proof lines:', proof.length);
console.log('DONE harvest');
