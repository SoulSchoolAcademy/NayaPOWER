// Apply the Element Family to phone-section3.html (FIX2 family update).
// Run: node apply-family-section.js   (from fix2-walkthrough/evidence/)
const fs = require('fs');
const P = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/phone-section3.html';
let s = fs.readFileSync(P, 'utf8');
function rep(name, from, to) {
  const n = s.split(from).length - 1;
  if (n !== 1) throw new Error('REPLACE ' + name + ': expected 1 occurrence, found ' + n);
  s = s.replace(from, to);
  console.log('replaced', name);
}

// Share button — the family plus orb.
rep('share-btn',
`<button class="fp-walk-share" id="fpWalkShare" type="button" aria-label="Share your link">+</button>`,
`<button class="fp-walk-share orb-btn" id="fpWalkShare" type="button" aria-label="Share your link"><span class="orb" data-orb="plus"></span></button>`);

// End-grid buttons — the family ONE BUTTON (.btn-obs) with a 32px N orb
// set into each. Labels, order and destinations unchanged.
const grid = [
  ['fpWalkWorld', 'fp-walk-enter fp-walk-endgrid-wide', 'See my world &rarr;'],
  ['fpWalkPricing', 'fp-walk-navbtn', 'Choose plan &rarr;'],
  ['fpWalkHub', 'fp-walk-enter', 'Smart hub &rarr;'],
  ['fpWalkRetry', 'fp-walk-enter', 'Try again &rarr;', ' hidden'],
  ['fpWalkDash', 'fp-walk-navbtn', 'Dashboard &rarr;'],
  ['fpWalkInfoBtn', 'fp-walk-navbtn', 'Info'],
];
for (const [id, cls, label, extra] of grid) {
  rep('grid-' + id,
    `<button class="${cls}" id="${id}" type="button"${extra || ''}>${label}</button>`,
    `<button class="${cls} btn-obs" id="${id}" type="button"${extra || ''}><span class="orb" data-orb="n"></span>${label}</button>`);
}

// End ball — the family N orb, nothing else.
{
  const re = /<button class="fp-walk-enter bd-ball" id="fpWalkEnter" type="button" aria-label="Enter">[\s\S]*?<\/button>/;
  const m = s.match(re);
  if (!m) throw new Error('end ball block not found');
  s = s.replace(re, `<button class="fp-walk-enter bd-ball orb-btn" id="fpWalkEnter" type="button" aria-label="Enter"><span class="orb" data-orb="n"></span></button>`);
  console.log('replaced end-ball');
}

fs.writeFileSync(P, s);
console.log('phone-section3.html written,', s.length, 'chars');
for (const bad of ['bd-ball-jewel', 'bd-ball-spin', 'bd-ball-n', 'bd-orbit', '"+"', '>+</button>']) {
  if (s.includes(bad)) throw new Error('RESIDUAL after edit: ' + bad);
}
console.log('residual check: old ball construction fully gone from section');
