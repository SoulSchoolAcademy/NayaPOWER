const fs = require('fs');
const html = fs.readFileSync('/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/portal.html','utf8');
const start = html.indexOf("var HUB_R23_URL = 'https://naya-proof-host");
const end = html.indexOf("window.location.href = url;\n  };", start);
if (start < 0 || end < 0) { console.log('GOHUB SNIPPET NOT FOUND'); process.exit(1); }
const code = html.slice(start, end + "window.location.href = url;\n  };".length);
console.log('snippet bytes:', code.length);
// stubs
const store = {
  'nayanet_smart_name': 'Captain Eye Test',
  'nayanet_smart_alias': 'eyewalk1128',
  'naya_welcome_right_v1': JSON.stringify({alias:'eyewalk1128', answers:{country:'Canada', age:'25–34', gender:'Male', faith:'Christian', ethnicity:'European', language:'English', brand:'Nike', music:['Rock','Jazz'], artists:'Queen', hobby:'Gardening', loveelse:'sunsets and good books', industry:'Technology', skills:'AI', skillselse:'video editing', goal:'Build the new internet'}})
};
global.window = { location: { href:'', search:'?walk=1&name=Captain%20Eye%20Test&alias=eyewalk1128&cert=000930' } };
global.localStorage = { getItem: k => (k in store ? store[k] : null), setItem: (k,v) => { store[k]=v; }, removeItem: k => { delete store[k]; } };
eval(code);
window.nayaGoHub();
console.log('NAV URL:', window.location.href);
console.log('STORED:', store['naya_walkthrough_identity']);
