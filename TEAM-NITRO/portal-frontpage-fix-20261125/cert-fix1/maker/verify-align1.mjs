// WALKTHROUGH ALIGNMENT verifier: re-fetch the STAGED worker routes and
// re-check them against the lane files + the ALIGN1 assertions. Nothing on trust.
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const sha = b => createHash('sha256').update(b).digest('hex');
const LANE = new URL('./', import.meta.url).pathname;
const BASE = 'https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev';
const WALK_HOST = 'https://official-walkthrough-staging.nayapower.workers.dev';
const get = async (p) => {
  const r = await fetch(BASE + p, {headers: {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}});
  if (!r.ok) throw new Error(p + ' HTTP ' + r.status);
  return Buffer.from(await r.arrayBuffer());
};
const assert = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) process.exitCode = 1; };
const stagedIdent = await get('/identity.html');
const laneIdent = readFileSync(LANE + 'identity.html');
assert('staged identity == lane identity.html (bytes + sha)', stagedIdent.equals(laneIdent));
console.log('identity', stagedIdent.length, 'B sha256', sha(stagedIdent));
const stagedPortal = await get('/');
const lanePortal = readFileSync(LANE + 'portal.html');
assert('staged portal == lane portal.html (bytes + sha)', stagedPortal.equals(lanePortal));
console.log('portal', stagedPortal.length, 'B sha256', sha(stagedPortal));
const stagedAgr = await get('/agreement');
const laneAgr = readFileSync(LANE + 'agreement-certfix1.html');
assert('staged /agreement == lane agreement-certfix1.html (bytes + sha)', stagedAgr.equals(laneAgr));
console.log('/agreement', stagedAgr.length, 'B sha256', sha(stagedAgr));
const stagedSw = await get('/sw.js');
assert('staged sw.js == lane sw.js', stagedSw.equals(readFileSync(LANE + 'sw.js')));
const i = stagedIdent.toString('utf8');
const p = stagedPortal.toString('utf8');
const a = stagedAgr.toString('utf8');
// ALIGN1 assertions on the STAGED bytes.
assert('P1: zero live identity URLs in staged portal', !p.includes('https://nayanet.app/identity.html'));
assert('P1: relative /identity.html in both staged handlers', p.includes("window.location.href='/identity.html'+(v?'?name='+encodeURIComponent(v):'');") && p.includes("window.location.href='/identity.html';"));
assert('P2: staged portal ?walk=1 redirects to the official walkthrough host', p.includes(WALK_HOST + '/?walk=1') && p.includes('window.location.replace(u)'));
assert('P2: staged cert WALKTHROUGH_URL is the official walkthrough host', i.includes(`var WALKTHROUGH_URL = '${WALK_HOST}/?walk=1';`));
assert('P2: no same-host /?walk=1 handoff left in staged cert', !i.includes("'/?walk=1") && !i.includes("href = '/?walk=1"));
assert('4a: sticky end-slide nav in staged agreement', a.includes('#screen-slide.is-end .floatnav{position:sticky;bottom:0;'));
assert('4c: show() scrolls window to top in staged agreement', a.includes('try { window.scrollTo(0, 0); } catch (e) {}'));
assert('4b: goToPortal goes same-host in staged agreement', a.includes("window.location.href = '/?from=agreement#userName';") && !a.includes('https://nayanet.app/?from=agreement'));
assert('4b: hold tappable + 5s safety in staged agreement', a.includes("hold.addEventListener('click', goHome);") && a.includes('setTimeout(goHome, 5000);'));
assert('4d: "Read the full agreement" 0 times in staged agreement', !a.includes('Read the full agreement'));
assert('4d: "Read the full agreement" 0 times in staged portal', !p.includes('Read the full agreement'));
assert('4d: "Read the full agreement" 0 times in staged cert', !i.includes('Read the full agreement'));
// Keepers from CERT-FIX1, re-proved on the new staged bytes.
assert('KEEP D1: Jump back in gone from staged cert', !i.includes('Jump back in') && !i.includes('returnJump'));
assert('KEEP D2: Install App gone from staged cert', !i.includes('Install App') && !i.includes('installCornerBtn') && !i.includes('installVeil'));
assert('KEEP D3: live-date block in staged cert', i.includes('id="certLiveDate"') && i.includes('paintLiveDate()') && i.includes("'#3f51b5'"));
assert('KEEP D3: name font untouched', i.includes("--serif: 'Newsreader'"));
assert('KEEP: certificate standard in staged cert', i.includes('Certificate of the Collective Agreement') && i.includes('Secure Smart Mail ID') && i.includes('>ENTER<') && i.includes('NayaNET Private Network'));
assert('KEEP D5d: R6f deed-scroll gone from staged portal', !p.includes('deed.getBoundingClientRect().bottom - board.getBoundingClientRect().bottom + 16'));
assert('KEEP D5d: fp-last art widening in staged portal', p.includes('#fpStory.fp-last .fp-story-art{flex:0.7 1 0}'));
assert('KEEP D5c: is-end toggle in staged agreement', a.includes("sec.classList.toggle('is-end', last)"));
assert('KEEP D5c: slide-end stage rule in staged agreement', a.includes('.stage.slide-end{height:auto}'));
assert('KEEP D5c: panel ::before hidden on the last slide', a.includes('#screen-slide.is-end .panel-body::before{display:none}'));
assert('KEEP D6: agreement present on the same host root', stagedAgr.length > 20000000 && a.includes('By entering your name, you make it official'));
assert('KEEP D6: portal agreement entries on the exact URL (4 of 4)', (p.split("window.location.href='https://nayanet.app/agreement'").length - 1) === 4 && !p.includes("window.location.href='/agreement'"));
assert('KEEP: old 15-question walk code preserved in staged portal', p.includes('What is your motto?'));
console.log('VERIFY DONE');
