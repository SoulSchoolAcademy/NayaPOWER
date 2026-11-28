// FIX2 independent execution harness — runs the REAL nayaGoHub(),
// window.nayaHubFallback() and the finish() cert-line block extracted
// from the FIX2 built portal.html (never a copy), with the eye test
// identity fed via URL + localStorage exactly as the real chain feeds
// it (eyewalk1129 / cert 000932). Nothing is hardcoded in the page.
const fs = require('fs');
const html = fs.readFileSync('/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/portal.html', 'utf8');

function makeEnv(search, store) {
  global.window = { location: { href: '', search: search } };
  global.localStorage = {
    getItem: k => (k in store ? store[k] : null),
    setItem: (k, v) => { store[k] = v; },
    removeItem: k => { delete store[k]; }
  };
  global.document = { getElementById: id => (id === 'fpWalkCertLine' ? certEl : null) };
  return store;
}
const answers = { country: 'Canada', age: '25–34', gender: 'Male', faith: 'Christian', ethnicity: 'European', language: 'English', brand: 'Nike', music: ['Rock', 'Jazz'], artists: 'Queen', hobby: 'Gardening', loveelse: 'sunsets and good books', industry: 'Technology', skills: 'AI', skillselse: 'video editing', goal: 'Build the new internet' };
function baseStore() {
  return {
    'nayanet_smart_name': 'Captain Eye Test',
    'nayanet_smart_alias': 'eyewalk1129',
    'naya_welcome_right_v1': JSON.stringify({ alias: 'eyewalk1129', answers: answers })
  };
}

// ---- 1. nayaGoHub ----
const gStart = html.indexOf("var HUB_R23_URL = 'https://naya-proof-host");
const gEnd = html.indexOf("window.location.href = url;\n  };", gStart);
if (gStart < 0 || gEnd < 0) { console.log('GOHUB SNIPPET NOT FOUND'); process.exit(1); }
const gohubCode = html.slice(gStart, gEnd + "window.location.href = url;\n  };".length);
console.log('gohub snippet bytes:', gohubCode.length);

let store = makeEnv('?walk=1&name=Captain%20Eye%20Test&alias=eyewalk1129', baseStore());
eval(gohubCode);
window.nayaGoHub();
console.log('GOHUB NOCERT URL:', window.location.href);
console.log('GOHUB NOCERT STORED:', store['naya_walkthrough_identity']);

store = makeEnv('?walk=1&name=Captain%20Eye%20Test&alias=eyewalk1129&cert=000932', baseStore());
eval(gohubCode);
window.nayaGoHub();
console.log('GOHUB CERT URL:', window.location.href);
console.log('GOHUB CERT STORED:', store['naya_walkthrough_identity']);

// ---- 2. nayaHubFallback (nayaGoHub unavailable, as in the eye's run) ----
const fStart = html.indexOf('window.nayaHubFallback = function(){');
const fEnd = html.indexOf('window.location.href = url;\n  };', fStart);
if (fStart < 0 || fEnd < 0) { console.log('FALLBACK SNIPPET NOT FOUND'); process.exit(1); }
const fbCode = html.slice(fStart, fEnd + 'window.location.href = url;\n  };'.length);
console.log('fallback snippet bytes:', fbCode.length);

store = makeEnv('?walk=1&name=Captain%20Eye%20Test&alias=eyewalk1129&cert=000932', baseStore());
eval(fbCode);
console.log('nayaGoHub defined?', typeof window.nayaGoHub);
window.nayaHubFallback();
console.log('FALLBACK CERT URL:', window.location.href);

store = makeEnv('?walk=1&name=Captain%20Eye%20Test&alias=eyewalk1129', baseStore());
eval(fbCode);
window.nayaHubFallback();
console.log('FALLBACK NOCERT URL:', window.location.href);

// ---- 3. finish() cert line ----
const cStart = html.indexOf("var certLine = document.getElementById('fpWalkCertLine');");
const cEnd = html.indexOf('certLine.hidden = true; } }', cStart);
if (cStart < 0 || cEnd < 0) { console.log('CERTLINE SNIPPET NOT FOUND'); process.exit(1); }
const certCode = html.slice(cStart, cEnd + 'certLine.hidden = true; } }'.length);
console.log('certline snippet bytes:', certCode.length);
let certEl;
function runCert(search, S) {
  certEl = { textContent: '', hidden: true };
  global.window = { location: { href: '', search: search } };
  global.localStorage = { getItem: k => null, setItem: () => {} };
  global.document = { getElementById: id => (id === 'fpWalkCertLine' ? certEl : null) };
  global.S = S;
  eval(certCode);
  console.log('CERTLINE search=' + JSON.stringify(search) + ' S=' + JSON.stringify(S) + ' => text=' + JSON.stringify(certEl.textContent) + ' hidden=' + certEl.hidden);
}
runCert('?walk=1&name=Captain%20Eye%20Test&alias=eyewalk1129&cert=000932', { alias: 'eyewalk1129' });
runCert('?walk=1&name=Captain%20Eye%20Test&alias=eyewalk1129', { alias: 'eyewalk1129' });
runCert('?walk=1&name=Captain%20Eye%20Test&alias=eyewalk1129', { alias: 'eyewalk1129', reveal: { cert_no: '000932' } });
