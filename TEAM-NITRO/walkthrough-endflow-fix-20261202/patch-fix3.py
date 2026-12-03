#!/usr/bin/env python3
"""Team 3 FIX3 patches — exact-string replacements, count-asserted.
Surfaces patched (the ones the citizen actually reaches):
  portal.html (the walk itself) — door repoint, reveal-close, face img,
    skills Enter-chip, cascade delegation for city.
  hub-r82-fix3.html (staged copy of the reached Hub r82) — About intake +
    fields, duplicate heading, Skills/Settings room repoints.
  readers/skills-fix29.html — end chain to Settings fix23, end-label/dots
    clearance, chevron tofu seam.
  readers/about-fix33.html — end chain to Skills fix29.
  settings/settings-fix23.html — copy of fix22 (FX22 read-back), no change
    except the fix3 marker comment is NOT added (bytes stay the proven seam;
    the file is staged under the fix3 name only).
"""
import hashlib, shutil, sys

D = "/home/hatch/workspace/team-nitro/walkthrough-endflow-fix-20261202/"
HUB_SRC = "/home/hatch/workspace/team-nitro/RETIRED-HUBS-20261202/hub-r82/hub-r82.html"
PF = "https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fwalkthrough-endflow-fix-20261202%2F"
HUB3_URL = PF + "hub-r82-fix3.html&ref=walkthrough-endflow-fix-20261202&cb=team3fix3"
SKILLS29_URL = PF + "skills-fix29.html&ref=walkthrough-endflow-fix-20261202&cb=team3fix3"
SETTINGS23_URL = PF + "settings-fix23.html&ref=walkthrough-endflow-fix-20261202&cb=team3fix3"

def patch(path, pairs, encoding="utf-8"):
    t = open(path, encoding=encoding, errors="strict").read()
    for old, new, want in pairs:
        n = t.count(old)
        assert n == want, f"{path}: count {n} != {want} for: {old[:90]!r}"
        t = t.replace(old, new)
    open(path, "w", encoding=encoding).write(t)
    b = open(path, "rb").read()
    print(f"patched {path}: {len(b)} B sha256 {hashlib.sha256(b).hexdigest()}")
    return t

# ---------- copies ----------
shutil.copyfile(D + "readers/about-fix32.html", D + "readers/about-fix33.html")
shutil.copyfile(D + "readers/skills-fix28.html", D + "readers/skills-fix29.html")
shutil.copyfile(D + "settings/settings-fix22.html", D + "settings/settings-fix23.html")
shutil.copyfile(HUB_SRC, D + "hub-r82-fix3.html")
print("copies made")

# ---------- PORTAL ----------
portal = D + "portal.html"
old_hub = "https://naya-proof-host.nayapower.workers.dev/?file=team-nitro%2Fhub-alignment-20261128%2Fr82%2Fhub-r82.html&ref=hub-alignment-r82&cb=ee42eb06a9bf21e21de99f34f61f1c7075101e3e"
if "hub-r82-fix3" in open(portal, encoding="utf-8", errors="ignore").read():
    print("portal already patched — skipping (idempotent rerun)")
    _portal_pairs = []
else:
    _portal_pairs = None
if _portal_pairs is None:
  patch(portal, [
    # P1 door repoint (definition + fallback share the same URL string)
    (old_hub, HUB3_URL, 3),
    # P2 reveal X: closing the example enters the input phase (question visible)
    ("""    var revX = d.querySelector('.bd-reveal-x');
    if (revX) revX.addEventListener('click', function(){
      d.classList.remove('bd-revealed');
    });""",
     """    var revX = d.querySelector('.bd-reveal-x');
    if (revX) revX.addEventListener('click', function(){
      d.classList.remove('bd-revealed');
      /* TEAM3 FIX3 (2026-12-03) — closing the example must show the question:
         the checker proved boards sat on the picture alone (no question, no
         hint) until the ball was tapped. Closing now enters the input phase,
         exactly what the ball tap did (same classes, same entered-at stamp). */
      if (d.classList.contains('bd-phase-pic')) {
        d.classList.remove('bd-phase-pic');
        d.classList.add('bd-phase-input');
        d.__bdEnteredAt = Date.now();
      }
    });""", 1),
    # P3 face img: never render an empty-src img (broken avatar on pic boards)
    ("""'<div class="bd-stage"><img class="bd-stage-face" src="' + faceSrc + '" alt="Naya">'""",
     """'<div class="bd-stage">' + (faceSrc ? '<img class="bd-stage-face" src="' + faceSrc + '" alt="Naya">' : '')""", 1),
    # P4 skills Enter-chip: wire in buildFields, right before the field is appended
    ("""        _mic.addEventListener('click', function(ev){ ev.stopPropagation(); startDictation(phone, step, f, _mic); });
      }
      fieldsEl.appendChild(d);""",
     """        _mic.addEventListener('click', function(ev){ ev.stopPropagation(); startDictation(phone, step, f, _mic); });
      }
      /* TEAM3 FIX3 (2026-12-03) — Enter in the skill box chips the skill.
         The checker pressed Enter twice and no chip appeared: nothing in the
         walk listened for Enter on the skillselse free-text box. Now Enter
         (a) stops the keypress from doing anything else, (b) renders the
         typed skill as a chip in the family's check-chip shape under the
         box, and (c) keeps the box's value as the comma string, which the
         save already splits into skill1..N (fix2). Comma entry still works:
         chipping splits on commas too. */
      if (f.id === 'skillselse') {
        var _skInp = d.querySelector('input[data-fid="skillselse"]');
        if (_skInp) {
          var _skChips = document.createElement('div');
          _skChips.className = 'bd-checks bd-skill-chips';
          _skChips.setAttribute('data-skill-chips', '1');
          _skChips.style.display = 'none';
          d.appendChild(_skChips);
          var _skRender = function(){
            var vals = String(_skInp.value || '').split(/[,\\n]+/).map(function(s){ return s.trim(); }).filter(Boolean);
            _skChips.innerHTML = vals.map(function(v){ return '<span class="bd-check"><span>' + esc(v) + '</span></span>'; }).join('');
            _skChips.style.display = vals.length ? '' : 'none';
          };
          _skInp.addEventListener('keydown', function(ev){
            if (ev.key === 'Enter') { ev.preventDefault(); ev.stopPropagation(); _skRender(); collectPhone(phone, step); }
          });
          _skInp.addEventListener('blur', _skRender);
          if (_skInp.value) _skRender();
        }
      }
      fieldsEl.appendChild(d);""", 1),
    # P5 city cascade: delegated change/input refresh + collect-time refresh
    ("""    function cascadeChildren(fid){
      step.fields.forEach(function(g){ if (g.cascadeFrom === fid) refreshChild(g.id); });
    }""",
     """    function cascadeChildren(fid){
      step.fields.forEach(function(g){ if (g.cascadeFrom === fid) refreshChild(g.id); });
    }
    /* TEAM3 FIX3 (2026-12-03) — the city field must actually appear. The
       per-element change wiring depends on listeners surviving rebuilds;
       this delegation on the fields container (one listener, survives
       option rebuilds) refreshes every cascade child whenever any field
       changes, so picking a province always unhides and fills the city
       select on the same board. */
    if (!fieldsEl._bdCascadeDelegated) {
      fieldsEl._bdCascadeDelegated = true;
      var _bdCascadeAll = function(){
        step.fields.forEach(function(g){ if (g.cascadeFrom) refreshChild(g.id); });
      };
      fieldsEl.addEventListener('change', _bdCascadeAll);
      fieldsEl.addEventListener('input', _bdCascadeAll);
    }""", 1),
])

# ---------- HUB COPY ----------
hub = D + "hub-r82-fix3.html"
patch(hub, [
    # H1 intake: store the full answer set the door emits
    ("var KEYS=['country','age','gender','faith','ethnicity','language','loves','skills','goal','province','city','motto','vision','mission','gift','work','values','cert'];",
     "var KEYS=['country','age','gender','faith','ethnicity','language','loves','skills','goal','province','city','motto','vision','mission','gift','work','values','cert','love','dontlove','thing','promise','benefit','unique','education','experience','achievements','stand','usefor','sport','team','connect'];", 1),
    # H2 About fields: benefit, my skills, country, team + stored-key aliases
    ("['city','City'],['province','Province']\n];",
     "['city','City'],['province','Province'],['country','Country'],['team','Team'],['benefit','Benefit'],['skills','My skills'],['usefor','Use for'],['connect','Connect with']\n];", 1),
    # H3 duplicate heading: room bar carries plain 'About'; body keeps 'About — name'
    ("r39OpenRoom('About \\u2014 '+name, h);",
     "r39OpenRoom('About', h);", 1),
    # H4 Skills room -> Team 3 staged Skills fix29 (was fix26, a different build)
    ("https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fabout-skills-official-fix26-20261202%2Fskills-fix26.html&ref=about-skills-official-fix26-20261202&cb=a55d89e22e273de0243c71292b2a38effc088223",
     SKILLS29_URL, 1),
    # H5 Settings room -> Team 3 staged Settings fix23 (FX22 read-back), alias rides
    ("https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fofficial-template-20261123%2Fbusiness-finish-20261123%2Fsettings-2%2Fbusiness-settings2.html&ref=settings-fix21-20261202&cb=a6bdcb7a6a3ef96d45da5c3963b0ac3905515090#/hub/settings",
     SETTINGS23_URL, 1),
    ("if(frame){ frame.style.display=''; frame.src=V9; }",
     "if(frame){ frame.style.display=''; var _al=''; try{ _al=(localStorage.getItem('nayanet_smart_alias')||'').trim(); }catch(e){} frame.src=V9+(_al?('&alias='+encodeURIComponent(_al)):''); }", 1),
])

# ---------- SKILLS FIX29 ----------
patch(D + "readers/skills-fix29.html", [
    ("https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fofficial-template-20261123%2Fbusiness-finish-20261123%2Fsettings-2%2Fbusiness-settings2.html&ref=settings-fix20-20261201",
     SETTINGS23_URL, 1),
    ("</body>",
     """<style id="team3-fix3-skills">
/* TEAM3 FIX3 (2026-12-03) — (a) the end screen's "The End — on to Settings"
   label was cut/overlapped by the station dots (.sb-dots, absolute,
   bottom:76px): the end foot now carries clear space above the dots row.
   (b) Tofu: the station rows' chevron was the text glyph U+25BE in a mono
   font — a hollow rectangle where that font lacks it. The chevron is now a
   drawn triangle (borders), no glyph, so nothing can tofu. Rotation on the
   closed state is the head's existing transform on the same element. */
#screen-end .bd-foot{margin-bottom:96px}
#screen-end .board{padding-bottom:48px}
.btnset .chev{font-size:0!important;line-height:0!important;width:0!important;height:0!important;border-left:7px solid transparent;border-right:7px solid transparent;border-top:9px solid #fff;display:inline-block;flex:0 0 auto}
</style>
</body>""", 1),
])

# ---------- ABOUT FIX33 ----------
patch(D + "readers/about-fix33.html", [
    ("https://naya-proof-host.nayapower.workers.dev/?file=TEAM-NITRO%2Fabout-skills-official-fix27-20261202%2Fskills-fix27.html&ref=about-skills-official-fix27-20261202&cb=f0dc9de64de16e8ca765faa60ed352aebc3185c1",
     SKILLS29_URL, 1),
])
print("ALL PATCHES OK")
