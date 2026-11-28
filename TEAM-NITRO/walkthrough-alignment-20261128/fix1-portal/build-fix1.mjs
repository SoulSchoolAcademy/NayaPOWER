// Walkthrough-alignment FIX1 (Portal + Certificate lane) — maker build.
// Base: the CURRENT staged portal bytes (curl-fetched 2026-11-28,
// sha 4249c7d5...), NOT the R6f lane file. The staged worker has moved on
// since R6f: it carries CERT-FIX1 (D3 digit tiles, D5d) + WALKTHROUGH
// ALIGNMENT 2026-11-28 (ALIGN1: staged cert links, official-walkthrough
// redirect). Rebuilding from the R6f lane would REGRESS those passed
// fixes, so the base is the staged bytes themselves, edited in place.
//
// D1. Portal leak to live: all 5 agreement navigations + 1 comment that
//     point at https://nayanet.app/agreement become relative '/agreement'
//     — the staged agreement on the SAME host (worker /agreement route,
//     KV agreement-v25-r6f.html, untouched). Relative is right in both
//     environments: on staging it stays on staging; on live it is the
//     live agreement. This reverses R6f D1 (which repointed the 4 relative
//     navigations TO the absolute live URL).
//
// D5. Agreement entry deterministic on every fresh-user load.
//     Root causes, all proven in the base bytes:
//     (a) RETURNING BRANCH hides the entry: when localStorage holds
//         nayanet_smart_alias, the returning script sets
//         _deed.hidden=true on #fpDeedSentence — the red-N ball, the
//         portal's ONLY agreement entry (R6e ONE ENTRY). That alias is
//         written by walking the very chain under test (?walk=1&alias=
//         handoff, certificate claim), so the first loads show the entry
//         and later loads in the same profile don't — intermittent
//         across the eye's session, deterministic given the stored
//         alias. Fix: the deed sentence is NEVER hidden. The returning
//         view is otherwise untouched (form hidden, returning view
//         shown, Jump back in, new-account line all as settled) — the
//         ball simply stays as the agreement entry for returning
//         citizens too, so the agreement stays reachable.
//     (b) PHONE MOVE SCRIPT is dead: it guards on #fpDeedReader, but no
//         element with that id exists in the markup (0 elements), so
//         place() never runs and at <=480px the sentence never moves
//         under the portal as designed — it stays inside the clipped
//         circle. Fix: the guard no longer requires the reader; the
//         reader inserts are null-guarded.
//     (c) NO VISIBLE LABEL exists: "The Collective Agreement — the red
//         N" lives only as the button's aria-label (invisible). Fix: a
//         visible caption span under the ball with that exact text,
//         white 17px (laws §2.3), stacked under the button (flex-column
//         at <=480px so it does not sit beside the ball).
//     The stage-intro entry (#fpNextBtn2 "The agreement ◆") needs no
//     change: updateChrome() shows it on every intro view, and
//     enterStage() always lands on intro — verified in code. Its
//     unreachability was (a): the red N is the only front-page path
//     into the agreement, and (a) hid it.
//
// Identity: NO change needed — 0 live-agreement URLs in the staged
// certificate (verified). It is re-embedded byte-identical so the
// worker rebuild cannot regress it. Node only (python writes EPERM).
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
const sha = b => createHash('sha256').update(b).digest('hex');
const DIR = new URL('./', import.meta.url).pathname;

const base = readFileSync(DIR + 'portal-base.html');
const baseSha = sha(base);
if (baseSha !== '4249c7d5ae7053cbfb46700e3469bedc9115924141c0fa580341c8507397a417')
  throw new Error('portal-base sha mismatch (staged bytes moved?): ' + baseSha);
let html = base.toString('utf8');
const count = (sub) => html.split(sub).length - 1;
const rep = (oldS, newS, n, label) => {
  const c = html.split(oldS).length - 1;
  if (c !== n) throw new Error(label + ': expected ' + n + ' occurrence(s), found ' + c + ' :: ' + oldS.slice(0, 90));
  html = html.split(oldS).join(newS);
};

// --- D1. Agreement navigations -> relative '/agreement' (same host). ---
rep("window.location.href='https://nayanet.app/agreement'", "window.location.href='/agreement'", 4, 'D1-nav');
rep("window.location.href = 'https://nayanet.app/agreement'", "window.location.href = '/agreement'", 1, 'D1-orb');
rep('go STRAIGHT to https://nayanet.app/agreement', 'go STRAIGHT to /agreement', 1, 'D1-comment');

// --- D5a. Never hide the deed sentence (red-N agreement entry). ---
rep("  var _deed=document.getElementById('fpDeedSentence'); if(_deed) _deed.hidden=true;",
  "  /* FIX1 (D5a) — the red-N agreement entry is NEVER hidden: hiding it\n      here (returning branch) removed the portal's only agreement entry\n      for every citizen with a stored alias — i.e. everyone who has\n      walked the chain once — so later loads showed no entry. The\n      returning view is otherwise untouched. */",
  1, 'D5a-deed');

// --- D5b. Phone move script: do not gate on the nonexistent reader. ---
rep('if (!stage || !portal || !content || !sentence || !reader) return;',
  '/* FIX1 (D5b) — #fpDeedReader does not exist in the markup (0 elements),\n     so gating on it killed place() and the sentence never moved under\n     the portal at phone width. The reader inserts below are null-guarded. */\n  if (!stage || !portal || !content || !sentence) return;',
  1, 'D5b-guard');
rep('        stage.insertBefore(reader, sentence.nextSibling);',
  '        if (reader) stage.insertBefore(reader, sentence.nextSibling);',
  1, 'D5b-insert-narrow');
rep('        content.insertBefore(reader, returning);',
  '        if (reader) content.insertBefore(reader, returning);',
  1, 'D5b-insert-wide');

// --- D5c. Visible label under the ball (exact aria-label text). ---
rep('</span></button></p>',
  '</span></button><span class="fp-circle-n-label">The Collective Agreement — the red N</span></p>',
  1, 'D5c-label-html');
rep('.fp-deed-info{display:inline-grid;place-items:center;width:26px;height:26px;border-radius:50%;border:1.5px solid #fff;background:#050507;color:#fff;font-size:17px;line-height:1;cursor:pointer;vertical-align:-5px}',
  '.fp-deed-info{display:inline-grid;place-items:center;width:26px;height:26px;border-radius:50%;border:1.5px solid #fff;background:#050507;color:#fff;font-size:17px;line-height:1;cursor:pointer;vertical-align:-5px}\n.fp-circle-n-label{display:block;margin-top:6px;color:#fff;font-size:17px;line-height:1.4;text-align:center}',
  1, 'D5c-label-css');
rep("body:not(.fp-returning) #fpDeedSentence{margin-top:2px;display:flex;justify-content:center}",
  "body:not(.fp-returning) #fpDeedSentence{margin-top:2px;display:flex;flex-direction:column;align-items:center;justify-content:center}",
  1, 'D5c-label-flex');

// --- Assertions. ---
const assert = (name, ok) => { console.log((ok ? 'PASS ' : 'FAIL ') + name); if (!ok) process.exitCode = 1; };
assert('base is the current staged portal (4249c7d5...)', baseSha.startsWith('4249c7d5'));
assert('D1: zero live-agreement URLs left in the portal', count('https://nayanet.app/agreement') === 0);
assert('D1: 4 relative navigations + orb on /agreement', count("window.location.href='/agreement'") === 4 && count("window.location.href = '/agreement'") === 1);
assert('D1: staged-agreement comment repointed', html.includes('go STRAIGHT to /agreement'));
assert('D5a: deed sentence never hidden (no _deed.hidden=true)', count('_deed.hidden=true') === 0);
assert('D5a: returning view otherwise intact (form/view/jump/fresh)', html.includes("form.hidden=true; view.hidden=false;") && html.includes("document.body.classList.add('fp-returning');"));
assert('D5a: new-account restore still present', count('_deed2.hidden=false') === 1);
assert('D5b: phone move guard no longer requires the reader', !html.includes("!sentence || !reader") && html.includes('if (!stage || !portal || !content || !sentence) return;'));
assert('D5b: reader inserts null-guarded (2)', count('if (reader) stage.insertBefore(reader') === 1 && count('if (reader) content.insertBefore(reader') === 1);
assert('D5c: visible label present once + aria-label kept', count('class="fp-circle-n-label"') === 1 && count('The Collective Agreement — the red N') === 2);
assert('D5c: label CSS white 17px + column flex at phone', html.includes('.fp-circle-n-label{display:block;margin-top:6px;color:#fff;font-size:17px') && html.includes('#fpDeedSentence{margin-top:2px;display:flex;flex-direction:column;align-items:center;justify-content:center}'));
assert('D5: stage intro still shows The agreement (updateChrome intro)', html.includes("else if(S.view==='intro'){setNext('Begin the visual story"));
assert('D5: nextBtn2 intro text still The agreement', html.includes("nextBtn2.textContent='The agreement"));
assert('kept: CERT-FIX1 D5d widening + scrollTop 0', html.includes('#fpStory.fp-last .fp-story-art{flex:0.7 1 0}') && html.includes('if (board) board.scrollTop = 0;'));
assert('kept: ALIGN1 official-walkthrough redirect', html.includes('https://official-walkthrough-staging.nayapower.workers.dev/?walk=1'));
assert('kept: ALIGN1 staged cert links (relative /identity.html x2)', count("window.location.href='/identity.html'") === 2);
assert('kept: orb is the only agreement entry (no bottom button)', !html.includes('id="fpEnterDeal"'));
assert('kept: completion flag on BOTH Agree paths', (html.match(/localStorage\.setItem\('nayanet_agreement_done'/g) || []).length === 2);
assert('kept: 27-slide story + FP_SLIDES', html.includes('FP_SLIDES'));
assert('kept: structure 7 style / 10 scripts', (html.match(/<style>/g) || []).length === 7 && (html.match(/<script>/g) || []).length === 10);
{
  const blocks = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  let bad = [];
  blocks.forEach((code, i) => { try { new vm.Script(code); } catch (e) { bad.push(i + ': ' + e.message); } });
  assert('all ' + blocks.length + ' inline scripts compile (vm.Script)', bad.length === 0);
  if (bad.length) console.log('  COMPILE FAILURES: ' + bad.join(' | '));
}

const out = Buffer.from(html, 'utf8');
writeFileSync(DIR + 'portal-fix1.html', out);
console.log('portal-fix1.html', out.length, 'B sha256', sha(out));
console.log('portal-base was', base.length, 'B; delta', out.length - base.length, 'B');
