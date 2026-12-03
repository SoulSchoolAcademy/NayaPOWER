/* TEAM3 FIX3 harness — runs the ACTUAL patched Hub intake seam from
   hub-r82-fix3.html, then the ACTUAL ABOUT_FIELDS loop logic from the same
   file, chained: door URL params -> stored answers -> About lines.
   Plus static seam assertions on portal.html / skills-fix29 / chain URLs. */
const fs = require('fs');
const vm = require('vm');
const D = '/home/hatch/workspace/team-nitro/walkthrough-endflow-fix-20261202/';
let pass = 0, fail = 0;
function ok(name, cond, extra) { if (cond) { pass++; console.log('PASS ', name, extra || ''); } else { fail++; console.log('FAIL ', name, extra || ''); } }

const hub = fs.readFileSync(D + 'hub-r82-fix3.html', 'utf8');
const portal = fs.readFileSync(D + 'portal.html', 'utf8');
const skills = fs.readFileSync(D + 'readers/skills-fix29.html', 'utf8');
const about = fs.readFileSync(D + 'readers/about-fix33.html', 'utf8');

/* --- 1. Hub intake seam (extracted verbatim) --- */
const iStart = hub.indexOf("var q=new URLSearchParams(location.search);");
const iEnd = hub.indexOf("})();", iStart);
const intakeSrc = hub.slice(hub.lastIndexOf('(function(){try{', iStart), iEnd + 5);
const store = {};
const params = new URLSearchParams('name=Endflow+Check+Three&alias=endflowchkfix3&country=Canada&province=Ontario&city=Toronto&sport=Soccer&team=Toronto+FC&benefit=FIX3-BENEFIT&skills=FIX3-Skill-One%2C+FIX3-Skill-Two&motto=FIX3-MOTTO&vision=FIX3-VISION&gift=FIX3-GIFT&usefor=FIX3-USEFOR&connect=FIX3-CONNECT&gender=Female&age=25-34&ethnicity=FIX3-ETH');
const ctx = { URLSearchParams, location: { search: '?' + params.toString() },
  localStorage: { setItem(k, v) { store[k] = v; }, getItem(k) { return store[k] || null; } }, console };
vm.createContext(ctx);
vm.runInContext(intakeSrc, ctx);
const saved = JSON.parse(store['naya.walk.answers'] || '{"answers":{}}').answers;
for (const k of ['benefit', 'sport', 'team', 'country', 'province', 'city', 'usefor', 'connect', 'skills', 'gender', 'ethnicity', 'motto'])
  ok('intake stores ' + k, !!saved[k], JSON.stringify(saved[k] || ''));

/* --- 2. About field loop (ABOUT_FIELDS extracted verbatim) --- */
const fStart = hub.indexOf('var ABOUT_FIELDS=[');
const fEnd = hub.indexOf('];', fStart);
const ABOUT_FIELDS = vm.runInContext('(' + hub.slice(fStart + 'var '.length, fEnd + 1) + ')', vm.createContext({}));
const seenF = {}; const lines = [];
ABOUT_FIELDS.forEach(function (f) {
  if (seenF[f[0]] || saved[f[0]] == null || saved[f[0]] === '') return; seenF[f[0]] = 1;
  lines.push(f[1] + ': ' + saved[f[0]]);
});
const joined = lines.join('\n');
for (const want of ['Benefit: FIX3-BENEFIT', 'My skills: FIX3-Skill-One, FIX3-Skill-Two', 'Country: Canada', 'Sport / team: Soccer', 'Team: Toronto FC', 'Province: Ontario', 'City: Toronto', 'Use for: FIX3-USEFOR', 'Connect with: FIX3-CONNECT', 'Gift: FIX3-GIFT'])
  ok('About line ' + want.split(':')[0], joined.includes(want));

/* --- 3. Hub room repoints + heading --- */
ok('Hub Skills room -> skills-fix29', hub.includes('skills-fix29.html&ref=walkthrough-endflow-fix-20261202'));
ok('Hub Settings room -> settings-fix23', hub.includes('settings-fix23.html&ref=walkthrough-endflow-fix-20261202'));
ok('Hub Settings frame appends alias', hub.includes("('&alias='+encodeURIComponent(_al))"));
ok('About room title plain (no duplicate)', hub.includes("r39OpenRoom('About', h);") && hub.includes('<h3 style="margin:0">About'));
ok('old fix26 skills URL gone from Hub copy', !hub.includes('skills-fix26.html'));
ok('old fix21 settings URL gone from Hub copy', !hub.includes('settings-fix21-20261202'));

/* --- 4. Portal seams --- */
ok('walk door -> hub-r82-fix3 (all doors)', (portal.split('hub-r82-fix3.html').length - 1) >= 3);
ok('reveal X enters input phase', portal.includes("d.classList.add('bd-phase-input');\n        d.__bdEnteredAt = Date.now();"));
ok('face img conditional (no empty src)', portal.includes("(faceSrc ? '<img class=\"bd-stage-face\""));
ok('skills Enter chips wired', portal.includes("data-skill-chips") && portal.includes("if (ev.key === 'Enter') { ev.preventDefault(); ev.stopPropagation(); _skRender(); collectPhone(phone, step); }"));
ok('cascade delegation wired', portal.includes('_bdCascadeDelegated') && portal.includes("fieldsEl.addEventListener('change', _bdCascadeAll);"));
ok('city field still in live question (cascade select, Toronto in map)', portal.includes('"id":"city","t":"select"') && portal.includes('["toronto","Toronto"]'));
ok('share orb has visible label', portal.includes('>Share your link</span></button>'));

/* --- 5. Chain URLs --- */
ok('About end -> skills-fix29', about.includes('skills-fix29.html&ref=walkthrough-endflow-fix-20261202'));
ok('Skills end -> settings-fix23', skills.includes('settings-fix23.html&ref=walkthrough-endflow-fix-20261202'));
ok('Skills end-label clearance seam present', skills.includes('#screen-end .bd-foot{margin-bottom:96px}'));
ok('Skills chevron drawn (no glyph)', skills.includes('.btnset .chev{font-size:0!important'));

console.log(`\nFIX3 HARNESS: ${pass}/${pass + fail} PASS`);
process.exit(fail ? 1 : 0);
