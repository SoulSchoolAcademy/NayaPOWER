#!/usr/bin/env python3
"""fix13f — captain's eye-walk defects (2026-11-29), walkthrough lane only.
Exactly-once anchored replacements; every replacement asserts count == 1.
Files touched (lane inputs only; portal-v1.html NEVER edited directly):
  engine.js, steps.js, phone-script3.html (direct edits),
  build-official.mjs (new once() patches + asserts for the v1 base).

Fixes:
  f1  Silent skip: early walk-start script (parse-time, after the entry
      form) shows "Starting your walk..." and disables Enter until the
      walk presents; returning-view guard keeps Jump back in hidden
      under ?walk=1. 30s fallback re-enables Enter with a plain note.
  f2  Final tap: advance() shows the end phone at once with a finishing
      line (mirrors the proven FIX4-RESUME pattern); complete() still
      runs and finish() fills/corrects the lines.
  f3  Double-tap guard: a ball tap <700ms after the input card appears
      is an echo, not an advance-without-an-answer; ignored.
  f4  Hub door carries the FULL name + every answer (stored identity
      AND URL params); fallback + jump last-resort likewise.
  f5  Portrait at first paint: preload the first three faces.
  f6  Typo: usefor example drops the redundant "For example: ".
Hub-side rendering of the new params, the Hub About avatar overlap,
"Welcome back,Walker" / "IO-star" (not found in walkthrough bytes)
and the identity ~750px overlap are Hub/identity follow-ups, recorded
in the maker report — the probe measures what this lane owns.
"""
import sys

LANE = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/'

def patch(path, old, new, name):
    t = open(path, encoding='utf-8', errors='ignore').read()
    n = t.count(old)
    assert n == 1, '%s: anchor count %d (expected 1) in %s' % (name, n, path)
    open(path, 'w', encoding='utf-8').write(t.replace(old, new, 1))
    print('patched %s: %s' % (path.split('/')[-1], name))

# ---------------------------------------------------------------- engine.js
E = LANE + 'engine.js'
patch(E,
"""function advance(){
    var step = QUESTIONS[idx];
    collectPhone(currentPhone(), step);
    if (idx < QUESTIONS.length - 1) { idx++; render(true); return; }
    complete();
  }""",
"""function advance(){
    var step = QUESTIONS[idx];
    collectPhone(currentPhone(), step);
    if (idx < QUESTIONS.length - 1) { idx++; render(true); return; }
    /* FIX13f — the final tap must VISIBLY advance on the first tap: complete() takes up to 10s (POST + verifyWorld race), and until it resolves the citizen stares at the same screen. Show the end phone at once with a finishing line; finish() fills the link/cert lines and corrects the state if the world no longer verifies. (Mirrors the proven FIX4-RESUME pattern: show the end phone, verify in the background.) */
    try {
      var __end = document.getElementById('fpWalkEnd'); if (__end) __end.hidden = false;
      var __r = document.getElementById('fpWalkReadyLine'); if (__r) { __r.textContent = 'Finishing your world — saving your answers…'; __r.hidden = false; }
      var __f = document.getElementById('fpWalkFailLine'); if (__f) __f.hidden = true;
      if (window.bdPhone) window.bdPhone.showEnd();
    } catch(e){}
    complete();
  }""",
'f2-final-tap-visible-advance')

patch(E,
"""function enterInput(phone){
    if (!phone) return;
    phone.classList.remove('bd-revealed');""",
"""function enterInput(phone){
    if (!phone) return;
    phone.__bdEnteredAt = Date.now();
    phone.classList.remove('bd-revealed');""",
'f3-enterInput-stamp')

patch(E,
"""window.bdPhone.onBall = function(phone, step, n){
    if (step.video) return;""",
"""window.bdPhone.onBall = function(phone, step, n){
    if (step.video) return;
    /* FIX13f — a ball tap landing <700ms after the input card appears is a double-tap echo, not a deliberate advance without an answer; ignore it so no question is ever skipped by a double tap. */
    if (phone.classList.contains('bd-phase-input') && phone.__bdEnteredAt && (Date.now() - phone.__bdEnteredAt) < 700) { return; }""",
'f3-double-tap-guard')

# ----------------------------------------------------------------- steps.js
S = LANE + 'steps.js'
patch(S,
'"def":"For example: to build my world, share my work, and meet people who love what I love."',
'"def":"To build my world, share my work, and meet people who love what I love."',
'f6-usefor-no-redundant-for-example')

# ------------------------------------------------------- phone-script3.html
P = LANE + 'phone-script3.html'
patch(P,
"      name: firstName,",
"      name: fullName,",
'f4-hub-full-name')

patch(P,
"""        loves: list(a.brand, a.music, a.artists, a.hobby, a.loveelse),
        skills: list(a.industry, a.skills, a.skillselse),
        goal: str(a.goal)
      }""",
"""        loves: list(a.brand, a.music, a.artists, a.hobby, a.loveelse),
        skills: list(a.industry, a.skills, a.skillselse),
        goal: str(a.goal),
        motto: str(a.motto),
        vision: str(a.vision),
        mission: str(a.mission),
        love: str(a.love),
        dontlove: str(a.dontlove),
        thing: str(a.thing),
        promise: str(a.promise),
        gift: str(a.gift),
        benefit: str(a.benefit),
        unique: str(a.unique),
        work: str(a.work),
        education: str(a.education),
        experience: str(a.experience),
        achievements: str(a.achievements),
        values: str(a.values),
        stand: str(a.stand),
        usefor: str(a.usefor),
        province: str(a.province),
        city: str(a.city),
        sport: str(a.sport),
        team: str(a.team),
        connect: list(a.connect, a.connectown, a.cats)
      }""",
'f4-hub-stored-identity-full-answers')

patch(P,
"    var url = HUB_R23_URL + '&name=' + encodeURIComponent(firstName) + '&alias=' + encodeURIComponent(alias);",
"    var url = HUB_R23_URL + '&name=' + encodeURIComponent(fullName) + '&alias=' + encodeURIComponent(alias);",
'f4-hub-url-full-name')

patch(P,
"""    if (str(a.goal)) url += '&goal=' + encodeURIComponent(str(a.goal));
    window.location.href = url;""",
"""    /* FIX13f — the full answer set rides in the URL too (Hub lane: the Hub reader must read these params the same way it reads &goal=). */
    if (str(a.goal)) url += '&goal=' + encodeURIComponent(str(a.goal));
    if (str(a.province)) url += '&province=' + encodeURIComponent(str(a.province));
    if (str(a.city)) url += '&city=' + encodeURIComponent(str(a.city));
    if (str(a.motto)) url += '&motto=' + encodeURIComponent(str(a.motto));
    if (str(a.vision)) url += '&vision=' + encodeURIComponent(str(a.vision));
    if (str(a.mission)) url += '&mission=' + encodeURIComponent(str(a.mission));
    if (str(a.love)) url += '&love=' + encodeURIComponent(str(a.love));
    if (str(a.dontlove)) url += '&dontlove=' + encodeURIComponent(str(a.dontlove));
    if (str(a.thing)) url += '&thing=' + encodeURIComponent(str(a.thing));
    if (str(a.promise)) url += '&promise=' + encodeURIComponent(str(a.promise));
    if (str(a.gift)) url += '&gift=' + encodeURIComponent(str(a.gift));
    if (str(a.benefit)) url += '&benefit=' + encodeURIComponent(str(a.benefit));
    if (str(a.unique)) url += '&unique=' + encodeURIComponent(str(a.unique));
    if (str(a.work)) url += '&work=' + encodeURIComponent(str(a.work));
    if (str(a.education)) url += '&education=' + encodeURIComponent(str(a.education));
    if (str(a.experience)) url += '&experience=' + encodeURIComponent(str(a.experience));
    if (str(a.achievements)) url += '&achievements=' + encodeURIComponent(str(a.achievements));
    if (str(a.values)) url += '&values=' + encodeURIComponent(str(a.values));
    if (str(a.stand)) url += '&stand=' + encodeURIComponent(str(a.stand));
    if (str(a.usefor)) url += '&usefor=' + encodeURIComponent(str(a.usefor));
    if (str(a.sport)) url += '&sport=' + encodeURIComponent(str(a.sport));
    if (str(a.team)) url += '&team=' + encodeURIComponent(str(a.team));
    var _connect = list(a.connect, a.connectown, a.cats);
    if (_connect.length) url += '&connect=' + encodeURIComponent(_connect.join(', '));
    window.location.href = url;""",
'f4-hub-url-full-answers')

# --------------------------------------------------------- build-official.mjs
B = LANE + 'build-official.mjs'
ONCE = r'''// FIX13f — eye-walk defects (2026-11-29): silent skip, final tap, full answers.
once('fix13f-early-walk-start', `})();\n</script>\n<div class="returning" id="returningView" hidden>`, `})();\n</script>\n<script>\n/* FIX13f — WALK STARTS, NO SILENT SKIP: runs at parse time, right after the entry form, long before the 33 MB walk script parses. When ?walk=1 the citizen came to do the walk: show "Starting your walk…" and disable Enter until the walk presents, so the obvious tap in the ~10s window cannot silently skip all 26 questions to identity or Hub. The returning view is kept hidden under walk=1 by fix13f-returning-guard. After 30s, if the walk still has not presented, Enter returns with a plain note — the page stays usable if the walk script ever fails. */\n(function(){\n  try {\n    var _p = new URLSearchParams(window.location.search);\n    if (_p.get('walk') !== '1') return;\n    var _ent = document.querySelector('#entryForm .enter');\n    var _form = document.getElementById('entryForm');\n    if (_ent) _ent.disabled = true;\n    var _note = document.createElement('div');\n    _note.id = 'fpWalkStarting';\n    _note.textContent = 'Starting your walk…';\n    _note.setAttribute('style', 'color:#ffffff;font-size:18px;margin-top:10px;text-align:center;');\n    if (_form && _form.parentNode) _form.parentNode.insertBefore(_note, _form.nextSibling);\n    var _tries = 0;\n    var _iv = setInterval(function(){\n      _tries++;\n      try {\n        var _walk = document.getElementById('fpWalk');\n        if (_walk && !_walk.hidden) { clearInterval(_iv); if (_note && _note.parentNode) _note.parentNode.removeChild(_note); if (_ent) _ent.disabled = false; return; }\n      } catch(e){}\n      if (_tries > 150) { clearInterval(_iv); if (_ent) _ent.disabled = false; if (_note) _note.textContent = 'The walk is taking a while — tap Enter to continue.'; }\n    }, 200);\n  } catch(e){}\n})();\n</script>\n<div class="returning" id="returningView" hidden>`);
once('fix13f-returning-guard', `  if(!form||!view||!jump||!fresh){return;}\n  form.hidden=true; view.hidden=false;`, `  if(!form||!view||!jump||!fresh){return;}\n  if (new URLSearchParams(window.location.search).get('walk') === '1') { /* FIX13f — walk entry: the returning view is the silent-skip path (Jump back in leaves the walk undone). While ?walk=1 the walk starts instead; the view stays hidden and the form stays as it is, Enter disabled until the walk presents (fix13f-early-walk-start). */ view.hidden = true; } else { form.hidden=true; view.hidden=false; }`);
once('fix13f-portrait-preload', `</head>`, `<!-- FIX13f — portrait at first paint: preload the first three faces (steps 1-3) so the portrait is there when the question paints, not 5s later. -->\n<link rel="preload" as="image" href="/nayapic-naya-narzan.webp">\n<link rel="preload" as="image" href="/nayapic-naya-power.jpg">\n<link rel="preload" as="image" href="/nayapic-naya-profile-2.jpg">\n</head>`);
once('fix13f-fallback-fullname', `cb=5a1dfdec45ec66a704fe324b7d8a1ba8986304cd' + '&name=' + encodeURIComponent(firstName)`, `cb=5a1dfdec45ec66a704fe324b7d8a1ba8986304cd' + '&name=' + encodeURIComponent(fullName)`);
once('fix13f-fallback-answers', `    if (str(a.goal)) url += '&goal=' + encodeURIComponent(str(a.goal));\n    window.location.href = url;`, `    if (str(a.goal)) url += '&goal=' + encodeURIComponent(str(a.goal));\n    if (str(a.province)) url += '&province=' + encodeURIComponent(str(a.province));\n    if (str(a.city)) url += '&city=' + encodeURIComponent(str(a.city));\n    if (str(a.motto)) url += '&motto=' + encodeURIComponent(str(a.motto));\n    if (str(a.vision)) url += '&vision=' + encodeURIComponent(str(a.vision));\n    if (str(a.mission)) url += '&mission=' + encodeURIComponent(str(a.mission));\n    if (str(a.love)) url += '&love=' + encodeURIComponent(str(a.love));\n    if (str(a.dontlove)) url += '&dontlove=' + encodeURIComponent(str(a.dontlove));\n    if (str(a.thing)) url += '&thing=' + encodeURIComponent(str(a.thing));\n    if (str(a.promise)) url += '&promise=' + encodeURIComponent(str(a.promise));\n    if (str(a.gift)) url += '&gift=' + encodeURIComponent(str(a.gift));\n    if (str(a.benefit)) url += '&benefit=' + encodeURIComponent(str(a.benefit));\n    if (str(a.unique)) url += '&unique=' + encodeURIComponent(str(a.unique));\n    if (str(a.work)) url += '&work=' + encodeURIComponent(str(a.work));\n    if (str(a.education)) url += '&education=' + encodeURIComponent(str(a.education));\n    if (str(a.experience)) url += '&experience=' + encodeURIComponent(str(a.experience));\n    if (str(a.achievements)) url += '&achievements=' + encodeURIComponent(str(a.achievements));\n    if (str(a.values)) url += '&values=' + encodeURIComponent(str(a.values));\n    if (str(a.stand)) url += '&stand=' + encodeURIComponent(str(a.stand));\n    if (str(a.usefor)) url += '&usefor=' + encodeURIComponent(str(a.usefor));\n    if (str(a.sport)) url += '&sport=' + encodeURIComponent(str(a.sport));\n    if (str(a.team)) url += '&team=' + encodeURIComponent(str(a.team));\n    var _connect = list(a.connect, a.connectown, a.cats);\n    if (_connect.length) url += '&connect=' + encodeURIComponent(_connect.join(', '));\n    window.location.href = url;`);
once('fix13f-jump-last-resort-fullname', `encodeURIComponent((_n.split(/\\s+/)[0] || ''))`, `encodeURIComponent(_n)`);
'''
patch(B,
"assert('FIX11 D19 no unescaped fx10 retry handler anywhere'",
ONCE + "assert('FIX11 D19 no unescaped fx10 retry handler anywhere'",
'build-once-calls')

ASSERTS = r'''assert('FIX13f no silent skip: early walk-start script disables Enter + shows starting note under walk=1', s.includes('fpWalkStarting') && s.includes('Starting your walk') && s.includes("get('walk') !== '1'") && s.includes('_tries > 150'));
assert('FIX13f returning view stays hidden under walk=1', s.includes('view.hidden = true; } else { form.hidden=true; view.hidden=false; }'));
assert('FIX13f portrait preload: first three faces preloaded', s.includes('rel="preload" as="image" href="/nayapic-naya-narzan.webp"') && s.includes('href="/nayapic-naya-profile-2.jpg"'));
assert('FIX13f final tap shows the end phone at once with a finishing line', s.includes('Finishing your world') && s.includes('__end.hidden = false'));
assert('FIX13f double-tap guard: input-phase taps <700ms after the card appears are ignored', s.includes('__bdEnteredAt') && s.includes('< 700'));
assert('FIX13f usefor example has no redundant For example', s.includes('"def":"To build my world, share my work, and meet people who love what I love."') && !s.includes('"def":"For example: to build my world'));
assert('FIX13f Hub door carries the full name + every answer', s.includes('name: fullName,') && s.includes("url += '&motto='") && s.includes("url += '&unique='") && s.includes("url += '&province='") && s.includes("url += '&connect='"));
'''
patch(B,
"""assert('FIX13d ring more black: rim dark facet is the vault --rim-lo #17141f', s.includes('#eef0f3 0deg 5deg, #17141f 5deg 10deg'));""",
"""assert('FIX13d ring more black: rim dark facet is the vault --rim-lo #17141f', s.includes('#eef0f3 0deg 5deg, #17141f 5deg 10deg'));
""" + ASSERTS,
'build-asserts')

print('fix13f patch complete')
