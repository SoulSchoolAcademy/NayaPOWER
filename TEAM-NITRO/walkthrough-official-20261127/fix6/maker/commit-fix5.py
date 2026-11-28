# File FIX5 (small files + rebuild inputs) to branch walkthrough-official-20261127.
# Blobs via gh-app-api ONLY, base64 piped (no multi-MB JSON staged to disk).
# portal.html (47 MB) + worker-consolidated.js (47 MB) are NOT filed: the blobs
# API 422s them ("input too large") — proven in fix1. They are REBUILDABLE:
# portal-v1.html + build scripts + phone parts + the 14 pictures ARE filed
# here, and the rebuild was proven byte-identical twice locally
# (portal f022ef8e..., worker de4da690...). Parent = current branch head.
import json, subprocess, sys, os
GH = '/home/hatch/workspace/custom-connectors/custom.legacy-github/bin/gh-app-api'
REPO = 'SoulSchoolAcademy/NayaPOWER'
BRANCH = 'walkthrough-official-20261127'
DIR = 'TEAM-NITRO/walkthrough-official-20261127/fix5/maker/'
LANE = '/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix5/maker/'
def api(method, path, body=None):
    args = [GH, method, path]
    if body is not None:
        args.append('@' + body)
    out = subprocess.run(args, capture_output=True, text=True, timeout=300)
    if out.returncode != 0:
        print('API FAIL', method, path, out.stdout[:500], out.stderr[:500]); sys.exit(1)
    return json.loads(out.stdout)
def blob_for(local):
    cmd = ("base64 -w0 %s | jq -Rs '{content: ., encoding: \"base64\"}' | %s POST /repos/%s/git/blobs @/dev/stdin" % (local, GH, REPO))
    out = subprocess.run(['bash', '-c', cmd], capture_output=True, text=True, timeout=300)
    if out.returncode != 0:
        print('BLOB FAIL', local, out.stdout[:500], out.stderr[:500]); sys.exit(1)
    return json.loads(out.stdout)['sha']
FILES = ['portal-v1.html', 'identity.html', 'identity-consolidated.html', 'worker-meta.json', 'sw.js',
 'build-official.mjs', 'build-worker-official.mjs', 'commit-fix5.py',
 'phone-section3.html', 'phone-style3.html', 'phone-script3.html', 'steps.js', 'engine.js',
 'media/1_THE_VAULT.jpg', 'media/2_HOW_WE_SNYC.jpg', 'media/3_NANOVERSE.jpg',
 'media/4_HOW_IT_WORKS.jpg', 'media/5_SMART_VAULT.jpg', 'media/6_AUTO_MATCH.jpg',
 'media/7_AUTO_ORGINIZED.jpg',
 'media/a3/a3903dafe3e9ee81ac66c6bb14104fdffcd7483550bd521a141f1c1ea6e538c4.png',
 'media/c0/c017eea7acbc2527b07efa2e61e9233bd0fb61f793b45882c7a867c562a0a8b7.png',
 'media/77/7702f98780b5dec46e146997451f61a4172de44cd93dee9fe6ccf1da37a882da.png',
 'media/f0/f0e21717d412807e5ad25bc58ded1b38be42a1b5f872ae27688c5c7daf1dfcef.png',
 'media/b6/b6cfaacab406f5213c1893c6f305b1f910dc1428a78dcb413004e335b7db4bb2.png',
 'media/42/4248188b4ea181ac848b727c30c7671c5243006cda8f62935241fcf2c2a5dae7.png',
 'media/fa/fa45cb8958e4aa3832c2622936988e8955e620a4c40264a0cd5fc5d940f86cfb.png', 'media/ball-n.webp',
 'evidence/probe-fix5.py', 'evidence/debug-fix5.py',
 'evidence/fix5-390-step1.png', 'evidence/fix5-390-cascade.png', 'evidence/fix5-390-example.png',
 'evidence/fix5-390-guide.png', 'evidence/fix5-390-end.png', 'evidence/fix5-390-pricing.png',
 'evidence/fix5-1440-end.png', 'evidence/probe-fix5b.log']
head = api('GET', '/repos/%s/git/refs/heads/%s' % (REPO, BRANCH))
parent = head['object']['sha']
print('branch head:', parent)
base_commit = api('GET', '/repos/%s/git/commits/%s' % (REPO, parent))
base_tree = base_commit['tree']['sha']
print('base tree:', base_tree)
entries = []
for f in FILES:
    p = LANE + f
    print('blob', f, os.path.getsize(p), 'B...', flush=True)
    sha = blob_for(p)
    print('  ->', sha)
    entries.append({'path': DIR + f, 'mode': '100644', 'type': 'blob', 'sha': sha})
open('/tmp/fix5-tree.json', 'w').write(json.dumps({'base_tree': base_tree, 'tree': entries}))
tree = api('POST', '/repos/%s/git/trees' % REPO, '/tmp/fix5-tree.json')
print('tree:', tree['sha'])
msg = ("Official walkthrough FIX5 2026-11-28 (staged only, nothing live) — "
 "ALL 17 OF SHAWN'S WALKTHROUGH EDITS, voice call 2026-11-28 ~08:18-09:00 MST "
 "(ULTRA PRIORITY, full speed). 25 steps (video out).\n\n"
 "1 PINK OUT: no pink anywhere — all writing white, outer board rim lit "
 "bright white, chosen fields light in their per-field colour (purple -> "
 "blue -> green -> gold) with white text; the ball keeps its Settings "
 "purple arc (the ball IS Settings N exactly).\n"
 "2 REMOVALS: BLACK DIAMOND SERIES, ENTER, YOUR WALKTHROUGH, step counters, "
 "and the 'Type your answer' hint are gone on every step; her picture sits "
 "dead centre above the headline.\n"
 "3 HEADLINE: face + question moved up, country/province/city above the "
 "fold at 390; the frame IS visible at phone width (fix4 D2 closed — "
 "393/852 phone, aluminum bezel, Dynamic Island).\n"
 "4 INPUTS: obsidian black with depth; cascading country -> province -> "
 "city dropdowns, all major Canadian cities + Other opening a type-in; NO "
 "(optional) anywhere; dropdowns everywhere (faith, gender, ethnicity, "
 "everything) each with a type-in option; music is multi-select "
 "checkboxes; max 3 fields per slide (4 absolute max); hobby slide split "
 "— sport + team on the NEXT slide; lit sequence purple/blue/green/gold "
 "per field going down.\n"
 "5 PHONE: battery FULL green bars, no '21'; graphite deepened; Settings "
 "N exactly. FIX4 D1 FIXED: the ball now visibly depresses — the press "
 "is on the inner jewel (.bd-ball:active .bd-ball-jewel scale .96), so "
 "the 5.5s float no longer overrides it (proved live: jewel transform "
 "changes under mousedown).\n"
 "6 SKILLS: no button pills ever — industry dropdown first, skills "
 "dropdown shows ONLY that industry's skills, type-your-own offered, "
 "'or enter other skills' box at the bottom ends the slide.\n"
 "7 CONNECT-WITH: its own board — type it in your own words, then pick "
 "categories from a dropdown, click again from the dropdown; every "
 "dropdown black obsidian, lighting a different colour going down; each "
 "option lights in ITS OWN colour on hover (never all blue).\n"
 "8 VIDEO OUT entirely — no YouTube, no in-phone video; step count 23 "
 "-> 25 (video removed, sports split, connect split, nayanet split).\n"
 "9 MOTTO: its own clean board, black obsidian base, white text.\n"
 "10 I BUTTON on every board, top right (the standing choice): a real "
 "elevated object icon; tap opens FULL SCREEN inside the phone (in "
 "frame, never a pop-up) — simple steps first ('This is the easiest "
 "one: 1. do this, 2. do this, 3. do this'), then the example.\n"
 "11 PICTURE + EXAMPLE FLOW REVERSED on every board: picture FIRST, "
 "alone ~2.2s, THEN the example rises over it, with a little X to close "
 "back to the picture; I reopens the example; the ball takes you in to "
 "enter. Picture-less steps go straight to input.\n"
 "12 GIFT headline 'What is your gift?'; EDUCATION headline 'What is "
 "your education?' (not 'What did you study'); the I button explains "
 "each (gift = your ability/talent, your gift to the world; education "
 "= whatever you did in school, college, courses, self-education).\n"
 "13 END SEQUENCE: 'See my world' takes them right into the Hub (after "
 "the pricing sheet jumps up first — in frame); NO copy-my-answers "
 "button, NO copy button beside the link; the link, ready to go, with "
 "a plus / share-to-mobile button beside it (navigator.share, clipboard "
 "fallback); the affiliate note on screen ('By the way, this is synced "
 "to your profile...'); Smart Hub UNDER Choose plan; Personal only — "
 "Business and Space removed, no extra buttons.\n"
 "14 END MESSAGE: 'Congratulations, you're hired' — not obligated, "
 "doesn't cost anything, yes it's for real; 50% of revenue from anybody "
 "you invite; Naya free for everybody forever; Naya Power/Pro/Max is "
 "where you plug in your AI; nine-day free trial — try the Bugatti "
 "before you buy it, keep her even if you don't like the Bugatti.\n"
 "15 END PAGE gets an Info button too — same full-screen in-frame guide "
 "pattern, explaining it all.\n"
 "16 LAST SLIDE 'WHAT IS NAYANET?' in the simplest words, TWO slides: "
 "AI-operated internet; Naya node / Naya Nano node = the Smart Vault, "
 "your digital vault in the cloud, active intelligence, a little mini "
 "brain nobody else can access; we don't sell your data, don't read "
 "your mail, don't listen to your messages; plug in your AI; how "
 "powerful is a computer not connected to the internet / an AI not "
 "connected to AI net; Naya IS the AI net; 10-star service; collective "
 "intelligence network free for everybody; mother brain free, monthly "
 "charge to plug in your AI, nine-day free trial. NO 'Neo' anywhere, "
 "NO 'AI internet at Nitro Speed' — 'AI-operated internet' only.\n"
 "17 NO POP-UPS: everything stays in frame, frame by frame; the only "
 "exception is full screen and still in frame, with a close (I guide, "
 "Info guide, pricing sheet).\n\n"
 "EYE FIXES AFTER THE FIRST PROBE (my own eye on the screenshots, "
 "same round): (a) the end grid was below the fold at both widths — the "
 "full hired message pushed See my world off screen. Fixed: the end "
 "screen now carries the SHORT hired line (hired, free, 50%, free "
 "forever), the redundant 'You're hired' progress line is hidden, and "
 "the affiliate note sits BELOW the grid; the FULL hired message lives "
 "in the Info guide one tap away. Re-proved: See my world, Choose plan, "
 "Smart hub, Dashboard all visible without scrolling at 390. (b) The "
 "'Tap the ball to go in and enter.' note was hard to read over busy "
 "pictures — it now sits in a dark pill. (c) The X button overlapped "
 "the kicker text ('HOW THIS ONE WORK[S]', 'CHOOSE YOUR PLAN') — "
 "kickers now carry padding-right so the X never covers them.\n\n"
 "PROVED LIVE (probe-fix5.py, Chromium via forwarder, 61/61 PASS, "
 "probe-fix5b.log): 25 steps in order, no video step; picture-first "
 "flow (picture alone -> example rises ~2.2s -> X closes -> I reopens "
 "-> ball enters input -> ball advances); cascade Canada -> Ontario "
 "-> Toronto with purple/blue/green lit order; skills cascade shows "
 "technology skills only; connect categories from the dropdown with "
 "subs; frame visible at 390; battery full green, no number; ball "
 "depresses; end screen hired copy + share-plus + pricing sheet on "
 "'See my world' + Info guide with the full message; answers saved "
 "(localStorage naya_welcome_right_v1, 20+ keys); end reached at 390 "
 "and 1440; 0 page errors both widths. Console: four 503s on "
 "agmt-b*.jpg during the probe run — all four images return 200 on "
 "direct curl immediately after; transient edge blip, not a page "
 "defect (same pattern as fix4). Screenshots in evidence/ (step1, "
 "cascade, example, guide, end, pricing, 1440 end) — read with my own "
 "eye: cascade shows Canada purple / Ontario blue / Toronto green, "
 "all above the fold; example shows the Smart Match picture full-bleed "
 "behind the obsidian example card with the note in its dark pill; end "
 "shows the whole grid above the fold. Design-laws check on the built "
 "portal: 81 FAILs, 4 WARNs — identical counts to fix4, 0 fail lines "
 "mention .bd- (all 81 are §2.3 sub-17px sizes in the R5 base, before "
 "the walk CSS). Certificate: 2 FAILs, same as fix2 (border-color false "
 "positives). Portal 47,524,310 B sha256 "
 "f022ef8e9fb362a3db93808202da8fd403ada9515aebf19762ab393cdfb5aa3d; cert "
 "306,117 B sha256 58574945f837c9e21c4d9767dce62911d0733ff588452924ad7e2b8242c594e1; "
 "worker 47,858,826 B sha256 "
 "de4da6905acc4dc7b1a9ebbdc1cfec6979f5730d041a2af76a74f35845ca9179. "
 "Rebuild proven byte-identical twice. Staged bytes == local bytes "
 "for / and /identity.html after deploy (HTTP 200).")
import tempfile
with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, dir='/tmp') as tf:
    json.dump({'message': msg, 'tree': tree['sha'], 'parents': [parent]}, tf)
    tfpath = tf.name
commit = api('POST', '/repos/%s/git/commits' % REPO, tfpath)
print('commit:', commit['sha'])
with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, dir='/tmp') as tf2:
    json.dump({'sha': commit['sha'], 'force': False}, tf2)
    tfpath2 = tf2.name
ref = api('PATCH', '/repos/%s/git/refs/heads/%s' % (REPO, BRANCH), tfpath2)
print('ref updated:', ref['object']['sha'])
print('COMMIT DONE', commit['sha'])
