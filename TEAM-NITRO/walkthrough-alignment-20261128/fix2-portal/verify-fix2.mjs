// Verify FIX2 against the LIVE staged bytes (curl, size + sha256).
// Checks: staged == lane on /, /identity.html, /sw.js; /agreement
// unchanged; all six defects present in the staged bytes; FIX1 kept
// fixes still present; no live-hub navigation left.
import {execFileSync} from 'node:child_process';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const sha = b => createHash('sha256').update(b).digest('hex');
const DIR = new URL('./', import.meta.url).pathname;
const BASE = 'https://portal-frontpage-fix-20261125-r6-staging.nayapower.workers.dev';
const HUB_R23 = 'https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fhub-unified-20261124%2Fr23%2Fhub-unified-R23-CANDIDATE.html&ref=hub-unified-20261124-r23&cb=5a1dfdec45ec66a704fe324b7d8a1ba8986304cd';
const get = (path) => execFileSync('curl', ['-s', BASE + path], {maxBuffer: 64 * 1024 * 1024});
const assert = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) process.exitCode = 1; };
const portal = get('/');
const identity = get('/identity.html');
const sw = get('/sw.js');
const agreement = get('/agreement');
console.log('staged /', portal.length, 'B sha', sha(portal));
console.log('staged /identity.html', identity.length, 'B sha', sha(identity));
console.log('staged /sw.js', sw.length, 'B sha', sha(sw));
console.log('staged /agreement', agreement.length, 'B sha', sha(agreement));
assert('staged portal == lane portal-fix2.html (bytes + sha)', portal.equals(readFileSync(DIR + 'portal-fix2.html')));
assert('staged identity == lane identity-fix2.html (bytes + sha)', identity.equals(readFileSync(DIR + 'identity-fix2.html')));
assert('staged sw.js == lane sw-base.js (bytes + sha)', sw.equals(readFileSync(DIR + 'sw-base.js')));
assert('staged /agreement UNCHANGED (48420f96...)', sha(agreement).startsWith('48420f96') && agreement.length === 22939256);
const p = portal.toString('utf8');
const s = identity.toString('utf8');
const pc = (sub) => p.split(sub).length - 1;
const ic = (sub) => s.split(sub).length - 1;
assert('D1: staged portal has zero live-hub navigations', pc("window.location.href = 'https://nayanet.app/hub'") === 0);
assert('D1: staged portal carries staged Hub R23 URL + builder', pc(HUB_R23) === 1 && p.includes('function fpStagedHubUrl(name, alias, cert)'));
assert('D1: staged portal Jump writes naya_walkthrough_identity', p.includes("localStorage.setItem('naya_walkthrough_identity'"));
assert('CAPTION: staged portal has no visible caption span', pc('class="fp-circle-n-label"') === 0);
assert('CAPTION: staged portal keeps red N + aria-label only', pc('The Collective Agreement — the red N') === 1 && p.includes('id="fpCircleN"'));
assert('D8: staged portal greeting falls back to alias', p.includes('var _who=name||alias;'));
assert('CORNERS: staged portal corners bottom-anchored', p.includes('bottom:8px;'));
assert('7a: staged identity walkthroughEntryUrl passes &cert=', s.includes("if (cert) url += '&cert=' + encodeURIComponent(cert);"));
assert('7a: staged identity stores nayanet_smart_cert', s.includes("localStorage.setItem('nayanet_smart_cert', s);"));
assert('7a: staged identity has no hardcoded This-is-me walkthrough URL', ic("?walk=1&name=' + encodeURIComponent(_nm)") === 0);
assert('kept: staged portal relative /agreement (FIX1 D1)', pc("window.location.href='/agreement'") === 4);
assert('kept: staged portal deed never hidden (FIX1 D5a)', pc('_deed.hidden=true') === 0);
assert('kept: staged identity live date/time digit tiles (CERT-FIX1 D3)', s.includes('cert-live-date'));
assert('kept: staged identity has no Jump back in / INSTALL APP', !s.includes('Jump back in') && !s.includes('INSTALL APP'));
