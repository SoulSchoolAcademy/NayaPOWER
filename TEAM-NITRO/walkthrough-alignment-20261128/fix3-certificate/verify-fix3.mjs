// Verify FIX3 against the LIVE staged bytes (Node fetch — curl truncates
// the 14 MB portal in this seat). Checks: staged == lane on /, /identity.html,
// /sw.js, /agreement (unchanged KV); FIX3 markers present; fix2 defects kept.
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const sha = b => createHash('sha256').update(b).digest('hex');
const DIR = new URL('./', import.meta.url).pathname;
const BASE = 'https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev';
const assert = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) process.exitCode = 1; };
const get = async (path) => {
  const r = await fetch(BASE + path, {headers: {'user-agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}});
  if (!r.ok) throw new Error(`GET ${path} -> ${r.status}`);
  return Buffer.from(await r.arrayBuffer());
};
const portal = await get('/');
const identity = await get('/identity.html');
const sw = await get('/sw.js');
const agreement = await get('/agreement');
console.log('staged /', portal.length, 'B sha', sha(portal));
console.log('staged /identity.html', identity.length, 'B sha', sha(identity));
console.log('staged /sw.js', sw.length, 'B sha', sha(sw));
console.log('staged /agreement', agreement.length, 'B sha', sha(agreement));
assert('staged portal == lane portal-fix3.html (bytes + sha)', portal.equals(readFileSync(DIR + 'portal-fix3.html')));
assert('staged identity == lane identity-fix3.html (bytes + sha)', identity.equals(readFileSync(DIR + 'identity-fix3.html')));
assert('staged sw.js == lane sw-base.js (bytes + sha)', sw.equals(readFileSync(DIR + 'sw-base.js')));
assert('staged /agreement == fix2 agreement (unchanged KV)', agreement.length === 22941242 && sha(agreement) === '1e154f5a3a35c7070854fbac117a5cfd5031eb4b29b538d3346f1208788103e7');
const p = portal.toString('utf8');
const s = identity.toString('utf8');
const pc = (sub) => p.split(sub).length - 1;
const ic = (sub) => s.split(sub).length - 1;
assert('FIX3: staged identity has FIX3 CSS block', s.includes('FIX3 — Certificate overlap + foot fit'));
assert('FIX3: staged identity has fitCertEcho + call', s.includes('function fitCertEcho(el)') && s.includes('fitCertEcho(nameEl)'));
assert('FIX3: staged identity panels seal 72', s.includes('.cert-plaque:has(.cert-lines:not([hidden])) .cert-seal { width: 72px; height: 72px; }'));
assert('FIX3: staged identity taken foot rhythm (desktop)', s.includes(':has(.alias-status[data-state="taken"]) .cert-privacy { margin-top: 2px; line-height: 1.42; }'));
assert('FIX3: staged identity 600-700 grid fit', s.includes('@media (min-height: 600px) and (max-height: 700px)'));
assert('FIX3: staged portal "This is me" hide rule gone', pc("body.fp-returning #thisIsMeLine{display:none!important}") === 0);
assert('FIX3: staged portal keeps thisIsMe button', p.includes('id="thisIsMeLine"'));
assert('kept D1: staged portal staged Hub R23 + builder', p.includes('function fpStagedHubUrl(name, alias, cert)'));
assert('kept FAMILY: staged portal orb CSS + factory JS', p.includes('.orb .marble{') && p.includes('var GLYPHS = {'));
assert('kept FAMILY: staged identity ENTER enter-btn + orb', ic('class="activate-btn enter-btn"') === 1 && ic('data-orb="enter"') === 1);
assert('kept 7a: staged identity walkthroughEntryUrl passes &cert=', s.includes("if (cert) url += '&cert=' + encodeURIComponent(cert);"));
assert('kept: staged identity has no Jump back in / INSTALL APP', !s.includes('Jump back in') && !s.includes('INSTALL APP'));
