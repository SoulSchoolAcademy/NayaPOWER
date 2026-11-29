#!/usr/bin/env python3
"""FIX12 patch — applies all fix12 edits to the lane build inputs in place.
Every edit is exactly-once or the script throws and writes NOTHING
(all anchors are verified before any write). Pattern: patch-fix11.py.

Defects (checker GOES BACK 7.0/10 on FIX11):
- D12/D13 STILL FAIL: vision/goal/Q26 example text cut mid-line at first
  paint in the INPUT card (.bd-card: question + .bd-info-text + textarea);
  tails reachable only by scrolling (scrollH 587 > clientH 384). The
  reveal card has the same content pressure. Fix = room back, no new text
  sizes: example text 19px -> 17px (the law's small-text size, already the
  size of the same text in .bd-reveal-ex); on long-example pic steps the
  stage face hides once you are IN to enter (it already showed, big, in
  the pic phase); textarea floor 110 -> 72; stage bottom band 56 -> 48 on
  those steps; card padding 18 -> 14 on those steps; reveal card fills its
  overlay (flex, max-height none) and the overlay reaches up over the
  walkhead/status bar while open (stage overflow visible while revealed).
- D17 STILL FAIL: at 751x445 both end buttons sit below the fold and the
  page does not scroll. Root cause: the portal adds `fp-locked` to <html>
  unconditionally, and `html.fp-locked, html.fp-locked body { height:100%;
  overflow:hidden }` — the page can NEVER scroll. Under max-height:520px
  the lock is lifted (height auto, overflow-y auto) so the page scrolls
  to the buttons.
- N2 (new): "Enter NayaNET" button overlaps the .core ring by 40px, text
  half-cut. Root cause: the deed sentence was DESIGNED to move out of the
  248px circle at phone width (v2 fix 1), but the move script's guard
  `if (!stage || !portal || !content || !sentence || !reader) return;`
  ALWAYS bails — #fpDeedReader does not exist in the document. Fix the
  guard (reader optional, looked up lazily) AND grow the phone portal
  248 -> 288px so the remaining stack (main N 140 + presence + input +
  Enter ~= 276px) fits the circle.
- N3 (new): end-screen trailing affiliate line sliced by the foot board.
  Shrink end chrome ~36px (end face 120 -> 108, margins, ready
  line-height 1.4 -> 1.32, title margin) so both lines fit the stage.
- N4: entrance-name restore flaky (_sv3 poll expires after 8s). Early
  delegated save + restore (new <script> right after the entry form,
  parses long before the 33 MB walk script) that polls until the live
  node carries the saved name (90s cap, clears on success, never
  re-restores after the user types); _sv3 backup extended 20 -> 225
  tries with the same typed-guard + clear-on-success.
- N5: reloading a completed walk must show the hired screen — NO code
  change in this patch until the probe reproduces it (S.reveal branch
  exists in the engine); probe first, patch only on evidence.
- W17 mojibake: no 'â' byte in any lane input (steps.js/engine.js/
  phone-script3.html/portal-v1.html all clean) — nothing to fix here;
  re-check on staged bytes.
- D14: no code change (match text already built from answers) — prove
  in the probe.
"""
import sys

MAKER = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/'
ROUND = '/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix12-walkthrough/'

edits = []  # (path, old, new, label)

def edit(path, old, new, label):
    edits.append((path, old, new, label))

STYLE = MAKER + 'phone-style3.html'
ENGINE = MAKER + 'engine.js'
PORTAL = MAKER + 'portal-v1.html'
BUILD = MAKER + 'build-official.mjs'

# ---- D12/D13: example text 19 -> 17 (law small-text size; same text is
# already 17px in .bd-reveal-ex) ----
edit(STYLE,
     ".bd-info-text{font-family:Marcellus,Georgia,serif;font-size:19px;line-height:1.6;color:#fff;margin:12px 0;text-align:center}",
     ".bd-info-text{font-family:Marcellus,Georgia,serif;font-size:17px;line-height:1.6;color:#fff;margin:12px 0;text-align:center}",
     'd12-info-text-17px')

# ---- D12/D13: textarea floor 110 -> 72 (still ~2 lines + placeholder) ----
edit(STYLE,
     ".bd-card .fp-walk-answer{flex:1;min-height:110px;",
     ".bd-card .fp-walk-answer{flex:1;min-height:72px;",
     'd12-textarea-floor-72')

# ---- D12/D13: room-back layout for long-example steps (face hides once
# in to enter; stage band 56 -> 48; card padding 18 -> 14; info margins) ----
edit(STYLE,
     ".bd-match-connect{margin-top:14px;width:100%}",
     ".bd-match-connect{margin-top:14px;width:100%}\n"
     "/* FIX12 D12/D13 — the example must be VISIBLE WHOLE at first paint, no scrolling: on long-example steps the stage face hides once you are IN to enter (it already showed, big, in the pic phase — D1/D2 intact there), the stage bottom band drops 56 -> 48 (the I button needs 46), the card padding drops 18 -> 14, the mic row tightens. No text size is invented: the example text is 17px, the law's small-text size, same as .bd-reveal-ex. */\n"
     ".bd-phone.bd-long-ex.bd-phase-input .bd-stage-face{display:none}\n"
     ".bd-phone.bd-long-ex.bd-phase-input .bd-stage{padding-bottom:48px}\n"
     ".bd-phone.bd-long-ex.bd-phase-input .bd-card,.bd-phone.bd-long-info.bd-phase-input .bd-card{padding:14px 16px}\n"
     ".bd-phone.bd-long-ex.bd-phase-input .bd-microw,.bd-phone.bd-long-info.bd-phase-input .bd-microw{margin-top:4px}\n"
     ".bd-phone.bd-long-ex.bd-phase-input .bd-info-text,.bd-phone.bd-long-info.bd-phase-input .bd-info-text{margin:8px 0}",
     'd12-room-back-layout')

# ---- D12/D13: reveal card fills its overlay; overlay reaches up over the
# walkhead/status bar while open (stage overflow visible while revealed) ----
edit(STYLE,
     ".bd-reveal{position:absolute;inset:0;z-index:9;display:none;flex-direction:column;justify-content:flex-end;padding:12px 16px 20px; /* FIX11 D13 — clearance under the reveal card. */pointer-events:none;overflow-y:auto}",
     ".bd-reveal{position:absolute;inset:0;z-index:9;display:none;flex-direction:column;justify-content:flex-end;padding:8px 12px 8px; /* FIX12 D12/D13 — tighter overlay padding buys room for the whole example. */pointer-events:none;overflow-y:auto}",
     'd12-reveal-padding')
edit(STYLE,
     ".bd-phone.bd-revealed .bd-reveal{display:flex}",
     ".bd-phone.bd-revealed .bd-reveal{display:flex}\n"
     "/* FIX12 D12/D13 — while the example is open the overlay reaches up over the walkhead + status bar (the ball/foot stay visible below, so Enter stays tappable) and the card fills the overlay instead of capping at 82%. */\n"
     ".bd-phone.bd-revealed .bd-stage{overflow:visible}\n"
     ".bd-phone.bd-revealed .bd-reveal{top:-84px}",
     'd12-reveal-reaches-up')
edit(STYLE,
     ".bd-reveal-card{position:relative;pointer-events:auto;max-height:82%;overflow-y:auto;",
     ".bd-reveal-card{position:relative;pointer-events:auto;max-height:none;flex:1 1 auto;min-height:0;overflow-y:auto; /* FIX12 D12/D13 — the card fills the overlay (was 82% cap) so the whole example fits at first paint. */",
     'd12-reveal-card-fills')

# ---- N3: end-screen chrome shrink ~36px so the trailing affiliate line
# fits whole in the stage (face stays BIG, 108px, dead centre) ----
edit(STYLE,
     ".bd-end-face{display:block;width:120px;height:120px;margin:8px auto 10px;",
     ".bd-end-face{display:block;width:108px;height:108px;margin:6px auto 6px; /* FIX12 N3 — 120 -> 108 buys 16px so the trailing line fits whole. */",
     'n3-end-face-108')
edit(STYLE,
     ".bd-endphone .fp-walk-endline{line-height:1.4;margin-bottom:2px}",
     ".bd-endphone .fp-walk-endline{line-height:1.32;margin-bottom:2px} /* FIX12 N3 — 1.4 -> 1.32 buys ~10px across the ready line. */",
     'n3-ready-lineheight')
edit(STYLE,
     ".bd-endphone .fp-walk-endtitle{margin:0 0 6px}",
     ".bd-endphone .fp-walk-endtitle{margin:0 0 4px} /* FIX12 N3 */",
     'n3-end-title-margin')

# ---- D17: lift the fp-locked no-scroll lock under short viewports ----
edit(STYLE,
     "  #fpWalkEnd{flex:0 0 auto}\n}",
     "  #fpWalkEnd{flex:0 0 auto}\n"
     "  /* FIX12 D17 — the portal adds `fp-locked` to <html> unconditionally, and `html.fp-locked, html.fp-locked body { height:100%; overflow:hidden }` means the page can NEVER scroll, so at 751x445 the end buttons below the fold are unreachable. Under short viewports the lock is lifted so the page scrolls to the buttons. */\n"
     "  html.fp-locked,html.fp-locked body{height:auto;overflow-y:auto}\n"
     "  #fpWalk{overflow:visible}\n}",
     'd17-lift-fp-locked')

# ---- D12/D13: engine marks long-example steps ----
edit(ENGINE,
     "    var phone = window.bdPhone.buildPhone(step, n, QUESTIONS.length);",
     "    var phone = window.bdPhone.buildPhone(step, n, QUESTIONS.length);\n"
     "    /* FIX12 D12/D13 — long-example steps get the room-back layout (see phone-style3.html). Pic steps hide the face once in to enter; info steps keep their face and get the card trims only. */\n"
     "    if (!step.fields && step.pic) phone.classList.add('bd-long-ex');\n"
     "    if (!step.fields && step.info) phone.classList.add('bd-long-info');",
     'd12-mark-long-example-steps')

# ---- N2: deed-sentence move guard — reader is optional (it does not
# exist in the document, so the old guard ALWAYS bailed and the sentence
# stayed in the 248px circle, pushing Enter under the ring) ----
edit(PORTAL,
     "  if (!stage || !portal || !content || !sentence || !reader) return;",
     "  if (!stage || !portal || !content || !sentence) return; /* FIX12 N2 — #fpDeedReader does not exist in this document, so requiring it bailed the whole move and the deed sentence stayed in the circle, clipping Enter by 40px. The reader is optional now, looked up lazily in place(). */",
     'n2-deed-guard-reader-optional')
edit(PORTAL,
     "        stage.insertBefore(reader, sentence.nextSibling);",
     "        if (reader) stage.insertBefore(reader, sentence.nextSibling);",
     'n2-deed-move-reader-lazy')
edit(PORTAL,
     "        content.insertBefore(reader, returning);",
     "        if (reader) content.insertBefore(reader, returning);",
     'n2-deed-move-back-reader-lazy')

# ---- N2: phone portal 248 -> 288px so the remaining stack fits the circle
# (main N 140 + presence ~38 + input 39 + Enter 37 + margins ~= 276) ----
edit(PORTAL,
     "  .portal{width:min(72vw,248px);height:min(72vw,248px)}",
     "  .portal{width:min(72vw,288px);height:min(72vw,288px)} /* FIX12 N2 — 248 -> 288: with the deed sentence moved out, the stack (~276px) fits the circle and Enter sits whole inside it. */",
     'n2-portal-288')

# ---- N4: EARLY delegated entrance-name save + restore, as its own script
# right after the deed script (parses long before the 33 MB walk script) ----
N4_SCRIPT = (
    "<script>\n"
    "/* FIX12 N4 — EARLY delegated entrance-name save + restore: runs at parse time, right after the entry form, long before the 33 MB walk script parses. A name typed in the first seconds is saved; the restore poll runs until the live node carries the saved name (90s cap, clears on success) and never re-restores after the user types. The later _sv3 poll stays as a backup. */\n"
    "(function(){\n"
    "  try {\n"
    "    document.addEventListener('input', function(e){ try { if (e.target && e.target.id === 'userName') { if (!window.__n4restoring) window.__n4typed = true; localStorage.setItem('nayanet_smart_name', (e.target.value || '').trim()); } } catch(err){} }, true);\n"
    "    var _n4t = 0;\n"
    "    var _n4iv = setInterval(function(){ _n4t++;\n"
    "      try { var _n = document.getElementById('userName'); var _sv = localStorage.getItem('nayanet_smart_name');\n"
    "        if (window.__n4typed) { clearInterval(_n4iv); return; }\n"
    "        if (_n && _sv) { if (!_n.value) { window.__n4restoring = true; _n.value = _sv; _n.dispatchEvent(new Event('input')); window.__n4restoring = false; } clearInterval(_n4iv); }\n"
    "      } catch(err){}\n"
    "      if (_n4t > 225) clearInterval(_n4iv);\n"
    "    }, 400);\n"
    "  } catch(e){}\n"
    "})();\n"
    "</script>\n"
)
edit(PORTAL,
     "})();\n</script>\n<div class=\"returning\" id=\"returningView\" hidden>",
     "})();\n</script>\n" + N4_SCRIPT + "<div class=\"returning\" id=\"returningView\" hidden>",
     'n4-early-save-restore')

# ---- N4: _sv3 backup poll — 20 -> 225 tries, typed-guard, clear on success ----
edit(BUILD,
     "if (_n && _sv3 && !_n.value) { _n.value = _sv3; _n.dispatchEvent(new Event(\\'input\\')); }",
     "if (_n && _sv3 && !_n.value && !window.__n4typed) { _n.value = _sv3; window.__n4restoring = true; _n.dispatchEvent(new Event(\\'input\\')); window.__n4restoring = false; clearInterval(_iv); } /* FIX12 N4 — restore until it lands, never after the user types. */",
     'n4-sv3-typed-guard')
edit(BUILD,
     "if (++_tries > 20) clearInterval(_iv);",
     "if (++_tries > 225) clearInterval(_iv); /* FIX12 N4 — 8s -> 90s cap. */",
     'n4-sv3-225-tries')

# ---- FIX12 asserts in the build ----
edit(BUILD,
     "assert('FIX11 D13 reveal card clears its last line (28px bottom padding)', s.includes('padding:20px 18px 28px'));",
     "assert('FIX11 D13 reveal card clears its last line (28px bottom padding)', s.includes('padding:20px 18px 28px'));\n"
     "assert('FIX12 D12/D13 example whole at first paint: info text 17px, long-example room-back layout, reveal card fills overlay', s.includes('.bd-info-text{font-family:Marcellus,Georgia,serif;font-size:17px') && s.includes('bd-long-ex') && s.includes('max-height:none;flex:1 1 auto') && s.includes('top:-84px'));\n"
     "assert('FIX12 D17 short viewports scroll: fp-locked lifted under max-height 520px', s.includes('html.fp-locked,html.fp-locked body{height:auto;overflow-y:auto}'));\n"
     "assert('FIX12 N2 deed sentence moves out of the circle at phone width (reader optional) + portal 288px', !s.includes(\"if (!stage || !portal || !content || !sentence || !reader) return;\") && s.includes('min(72vw,288px)'));\n"
     "assert('FIX12 N4 early entrance-name save + restore poll (90s, clears on success)', s.includes('__n4typed') && s.includes('_n4t > 225'));\n"
     "assert('FIX12 N3 end trailing line fits: end face 108px', s.includes('width:108px;height:108px'));",
     'fix12-asserts')

def main():
    # Verify every anchor exactly-once BEFORE writing anything.
    for path, old, new, label in edits:
        with open(path, encoding='utf-8') as f:
            text = f.read()
        n = text.count(old)
        if n != 1:
            print('ANCHOR FAIL %s: %r occurs %d times in %s' % (label, old[:80], n, path))
            sys.exit(1)
    for path, old, new, label in edits:
        with open(path, encoding='utf-8') as f:
            text = f.read()
        text = text.replace(old, new, 1)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text)
        print('patched', label)
    print('FIX12 patch applied: %d edits, 0 failures' % len(edits))

if __name__ == '__main__':
    main()
