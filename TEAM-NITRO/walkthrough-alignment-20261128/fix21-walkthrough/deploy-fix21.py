#!/usr/bin/env python3
"""FIX21 deploy — Team 3 walkthrough fix21 (Non-Stop To Ten; rebuild on fix19t3).

WORKER-NAME COLLISION, NAMED: the brief ordered worker official-walkthrough-fix19,
but that name ALREADY serves another seat's staged fix19 build (D-19-1/D-19-2,
47,011,210 B, sha 1b80f298..., deployed 2026-11-30T21:07Z, their scorer's live
target). Overwriting it would destroy their staged proof mid-round — the same
collision the fix18 maker named and avoided with fix18t3. This round deploys
to official-walkthrough-fix19t3 instead; the captain rules on the naming.
The fix18t3 worker is NOT touched (correction order) and NOT redirected, so
G3 "old link dead" is intentionally unmet this round — stated plainly in the
maker report. STAGED ONLY. Nothing live.

Gates (refuse = deploy nothing):
 1. official gauge-swap lock 556,933 B sha ee06238a...; 20261128 family
    436,400 B sha 8a25720d... present.
 2. local portal is the just-patched FIX19 portal (sha != fix18t3 base
    53923513...), carries FIX17/FIX18 markers + FIX19 ENTER GUARD + FIX19
    NUDGE, ZERO pink hexes, NO sub-17px font-size, circle N == official
    n-ball-120 sha 179945bd..., no other-seat material (FIX18 LIVING-ORB,
    FIX18B, FIX20, naya_walkthrough_initial).
 3. built worker embeds that portal + the FIX19 guard + the FIX18
    certDatetime spacing fix (3 nbsp seps).
Then PUT worker official-walkthrough-fix19t3, enable workers.dev subdomain,
verify the staged URL by FULL curl download with resume (the 47MB download
truncates from this VM; up to 5 resume attempts reassemble it). Receipt:
evidence/deploy-fix19t3-receipt.json. Byte-verification method (stated in
the maker report): deploy receipt + resumable curl download (bytes+sha vs
local portal) + worker-script sha from the PUT response path.
"""
import sys, os, json, hashlib, subprocess, urllib.request, time, re, base64
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request

BASE = "https://api.cloudflare.com/client/v4"
ACCT = "b5e2a51b3e883f7722287c5f51b1196b"
WORKER_NAME = "official-walkthrough-fix21"
STAGED = "https://official-walkthrough-fix21.nayapower.workers.dev/"
MAKER = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix21-walkthrough/clean-build/"
ROUND = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix21-walkthrough/"
OFFICIAL = "/home/hatch/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261129-Full-Set-GaugeSwap.html"
OFFICIAL_SHA = "ee06238a14f0da3aca9e929972ebe62fcc57062e44dbcdd433846df88b09ac9f"
OLD_VAULT = "/home/hatch/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html"
OLD_VAULT_SHA = "8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971"
BASE19T3_SHA = "be30354c7030165f9aecc594de2a3e568757fbbe2f0a6a95ed6da482e75bae33"
NBALL_SHA = "179945bd3eec85bc4d80518d64a4dd40e24496ac2021b7790edf180172bc3410"
PINK_HEXES = ["#ff69b4", "#e91e63", "#ec407a", "#f06292", "#f48fb1", "#ff4081", "#ff80ab", "#ff1493"]

def sha256(b):
    return hashlib.sha256(b).hexdigest()

def refuse(msg):
    print("GATE1 DEPLOY REFUSED:", msg)
    sys.exit(1)

def main():
    v = open(OFFICIAL, "rb").read()
    if len(v) != 556933 or sha256(v) != OFFICIAL_SHA:
        refuse("official lock mismatch")
    print("GATE1 official lock OK: 556933 B sha256 ee06238a...")
    o = open(OLD_VAULT, "rb").read()
    if len(o) != 436400 or sha256(o) != OLD_VAULT_SHA:
        refuse("20261128 family file missing or changed")
    print("GATE1 20261128 family still present: 436400 B sha256 8a25720d...")
    portal = open(MAKER + "portal.html", "rb").read()
    psha = sha256(portal)
    if psha == BASE19T3_SHA:
        refuse("portal is still the fix19t3 base bytes — fix21 patch did not land")
    print("GATE1 portal OK: %d B sha256 %s" % (len(portal), psha))
    text = portal.decode("utf-8", errors="strict")
    for marker in ["function saveWalkToVault()", "hub_smart_notes",
                   "source: 'vault-citizen-save'", "naya_vault_save_fix17",
                   "FIX17 ENTRANCE ENTER",
                   ".portal .core .content .fp-deed .enter{margin-top:0px !important}",
                   "FIX18 NUDGE", "FIX19 ENTER GUARD", "FIX19 NUDGE", "FIX21", "FIX20 D-A FIT", "FIX20 D-C", "FIX20 D-19-1", "hub-r44.html",
                   ".portal .core .content .fp-main-n img{display:block !important",
                   "height:110px !important"]:
        if marker not in text:
            refuse("marker missing from portal: %s" % marker[:60])
    for bad in ["OFFICAL_N", "IO-star", "naya_vault_save_fix16",
                "'IB-VAULT-' + Date.now()"]:
        if bad in text:
            refuse("superseded text still in portal: %s" % bad[:60])
    if re.search(r"font-size\s*:\s*(?:[0-9](?:\.\d+)?|1[0-6](?:\.\d+)?)px", text):
        refuse("sub-17px font-size still in portal")
    low = text.lower()
    for hx in PINK_HEXES:
        if hx in low:
            refuse("pink hex %s present in portal" % hx)
    for bad18 in ["FIX18 LIVING-ORB", "fx18-living", "FIX18B", "naya_walkthrough_initial", "hub-unified-R23-CANDIDATE"]:
        if bad18 in text:
            refuse("other-seat material in portal (not this round): %s" % bad18)
    m = re.search(r'id="fpCircleNImg" src="data:image/png;base64,([^"]+)"', text)
    if not m:
        refuse("circle N img not found in portal")
    raw = base64.b64decode(m.group(1))
    if len(raw) != 16033 or sha256(raw) != NBALL_SHA:
        refuse("circle N is not the official n-ball-120 (%d B sha %s...)" % (len(raw), sha256(raw)[:12]))
    print("GATE1 markers OK: save + FIX17 + FIX18 seam + FIX19 guard/nudge + no pink + no sub-17px + n-ball-120")
    worker = open(MAKER + "worker-consolidated.js", "rb").read()
    wtext = worker.decode("utf-8", errors="strict")
    if "FIX19 ENTER GUARD" not in wtext or "FIX19 NUDGE" not in wtext or "FIX21" not in wtext or wtext.count("hub-r44.html") < 3:
        refuse("worker does not embed the FIX19 changes")
    if "FIX18 CERTDATETIME" not in wtext or wtext.count('cert-dt-sep\\">&nbsp;</span>') < 3:
        refuse("worker does not embed the FIX18 certDatetime spacing fix")
    print("GATE1 worker OK: %d B sha256 %s" % (len(worker), sha256(worker)))
    import uuid
    boundary = "----fix21-deploy-" + uuid.uuid4().hex[:12]
    meta = open(MAKER + "worker-meta.json", "rb").read()
    parts = []
    parts.append(("--%s\r\nContent-Disposition: form-data; name=\"metadata\"\r\nContent-Type: application/json\r\n\r\n" % boundary).encode() + meta + b"\r\n")
    parts.append(("--%s\r\nContent-Disposition: form-data; name=\"worker.js\"; filename=\"worker.js\"\r\nContent-Type: application/javascript+module\r\n\r\n" % boundary).encode() + worker + b"\r\n")
    parts.append(("--%s--\r\n" % boundary).encode())
    body = b"".join(parts)
    url = "%s/accounts/%s/workers/scripts/%s" % (BASE, ACCT, WORKER_NAME)
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "multipart/form-data; boundary=%s" % boundary}, method="PUT")
    add_surrogate_to_request(req, "custom.cloudflare", allowed_hosts=["api.cloudflare.com"])
    with urllib.request.urlopen(req, timeout=300) as r:
        resp = r.read()
        print("PUT worker ->", WORKER_NAME, "HTTP", r.status, resp[:300].decode(errors="ignore"))
        if r.status not in (200, 201):
            refuse("worker PUT HTTP %d" % r.status)
    sub_url = "%s/accounts/%s/workers/scripts/%s/subdomain" % (BASE, ACCT, WORKER_NAME)
    sub_body = json.dumps({"enabled": True}).encode()
    req2 = urllib.request.Request(sub_url, data=sub_body, headers={"Content-Type": "application/json"}, method="POST")
    add_surrogate_to_request(req2, "custom.cloudflare", allowed_hosts=["api.cloudflare.com"])
    with urllib.request.urlopen(req2, timeout=60) as r:
        print("POST subdomain enable HTTP", r.status, r.read()[:200].decode(errors="ignore"))
    time.sleep(20)
    _tmp = ROUND + "evidence/deploy-fix21-download.html"
    staged = b""
    code = None
    for attempt in range(1, 6):
        _curl = subprocess.run(["curl", "-s", "-C", "-", "-o", _tmp,
                         "-w", "%{http_code} %{size_download}",
                         "-A", "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148 Safari/604.1",
                         STAGED], capture_output=True, text=True, timeout=300)
        print("curl staged attempt %d:" % attempt, _curl.stdout.strip())
        try:
            code, _size = _curl.stdout.strip().split()
        except ValueError:
            code = "?"
        if os.path.exists(_tmp):
            staged = open(_tmp, "rb").read()
        if code == "200" and len(staged) == len(portal) and sha256(staged) == psha:
            break
        print("  staged so far: %d B (want %d B); retrying with resume..." % (len(staged), len(portal)))
        time.sleep(10)
    ssha = sha256(staged) if staged else "none"
    print("staged download: %d B sha256 %s (local %d B sha256 %s)" % (len(staged), ssha, len(portal), psha))
    match = (code == "200" and len(staged) == len(portal) and ssha == psha)
    receipt = {"staged_url": STAGED, "worker": WORKER_NAME,
               "portal_bytes": len(staged), "portal_sha256": ssha,
               "local_portal_bytes": len(portal), "local_portal_sha256": psha,
               "worker_bytes": len(worker), "worker_sha256": sha256(worker),
               "official_lock_bytes": 556933, "official_lock_sha256": OFFICIAL_SHA,
               "old_vault_bytes": 436400, "old_vault_sha256": OLD_VAULT_SHA,
               "verified_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "staged_match": match}
    with open(ROUND + "evidence/deploy-fix21-receipt.json", "w") as f:
        json.dump(receipt, f, indent=1)
    if not match:
        print("DEPLOY PARTIAL (staged download did not match after resumes):", json.dumps(receipt))
        sys.exit(2)
    print("DEPLOY VERIFIED:", json.dumps(receipt))

if __name__ == "__main__":
    main()
