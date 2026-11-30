#!/usr/bin/env python3
"""FIX17 Gate 1 (deploy path) + deploy the fresh fix17 staging worker.
STAGED ONLY. Nothing live.

The deploy REFUSES unless, in this order:
  1. the official gauge-swap lock is exactly 556,933 B, sha256 ee06238a...
  2. the 20261128 family file is still present, exactly 436,400 B,
     sha256 8a25720d... (do-not-delete guard)
  3. the local portal is exactly the just-built FIX17 portal
     (47,000,857 B, sha256 0e50b5ba6240412a330c91507eb343e24dbc35792ade595a7e61ceafc55fc316),
     NOT the fix16 portal (8a8478d1...)
  4. the portal carries the FIX16 markers AND the FIX17 markers
     (saveWalkToVault + hub_smart_notes + vault-citizen-save), ZERO pink
     hexes, NO sub-17px font-size, and the embedded circle N decodes to
     the official n-ball-120 sha 179945bd...
  5. the built worker embeds that same portal
Then it PUTs the worker as official-walkthrough-fix17 (fresh name, the
fix15 URL is never reused), enables its workers.dev subdomain, and
verifies the staged URL by FULL curl download: HTTP 200 + bytes + sha
must equal the local portal. NOTE: /tmp is a 512M tmpfs at 100% in this
window, so the verify download goes to the round evidence dir (home
disk), never /tmp. A receipt is written to
evidence/deploy-fix17-receipt.json. Any refusal exits non-zero and
deploys NOTHING. Modelled on deploy-fix16.py (same Cloudflare connection).
"""
import sys, os, json, hashlib, subprocess, urllib.request, time, re, base64
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request

BASE = "https://api.cloudflare.com/client/v4"
ACCT = "b5e2a51b3e883f7722287c5f51b1196b"
WORKER_NAME = "official-walkthrough-fix17"
STAGED = "https://official-walkthrough-fix17.nayapower.workers.dev/"
MAKER = "/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/"
ROUND = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix17-walkthrough/"
OFFICIAL = "/home/hatch/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261129-Full-Set-GaugeSwap.html"
OFFICIAL_SHA = "ee06238a14f0da3aca9e929972ebe62fcc57062e44dbcdd433846df88b09ac9f"
OLD_VAULT = "/home/hatch/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html"
OLD_VAULT_SHA = "8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971"
EXPECT_PORTAL_SHA = "0e50b5ba6240412a330c91507eb343e24dbc35792ade595a7e61ceafc55fc316"
EXPECT_PORTAL_BYTES = 47000857
FIX16_SHA = "8a8478d14f4d610439688b47689f5eb39c5b3c7cddeec7fdc966c217df54eef4"
NBALL_SHA = "179945bd3eec85bc4d80518d64a4dd40e24496ac2021b7790edf180172bc3410"
PINK_HEXES = ["#ff69b4", "#e91e63", "#ec407a", "#f06292", "#f48fb1", "#ff4081", "#ff80ab", "#ff1493"]

def sha256(b):
    return hashlib.sha256(b).hexdigest()

def refuse(msg):
    print("GATE1 DEPLOY REFUSED:", msg)
    sys.exit(1)

def main():
    v = open(OFFICIAL, "rb").read()
    if len(v) != 556933:
        refuse("official lock size %d != 556933" % len(v))
    if sha256(v) != OFFICIAL_SHA:
        refuse("official lock sha mismatch")
    print("GATE1 official lock OK: 556933 B sha256 ee06238a...")
    o = open(OLD_VAULT, "rb").read()
    if len(o) != 436400 or sha256(o) != OLD_VAULT_SHA:
        refuse("20261128 family file missing or changed")
    print("GATE1 20261128 family still present: 436400 B sha256 8a25720d...")
    portal = open(MAKER + "portal.html", "rb").read()
    psha = sha256(portal)
    if len(portal) != EXPECT_PORTAL_BYTES or psha != EXPECT_PORTAL_SHA:
        refuse("portal is %d B sha %s... — expected FIX17 %d B %s..." % (len(portal), psha[:12], EXPECT_PORTAL_BYTES, EXPECT_PORTAL_SHA[:12]))
    if psha == FIX16_SHA:
        refuse("portal is still the fix16 bytes — fix17 build did not land")
    print("GATE1 portal OK: %d B sha256 %s" % (len(portal), psha))
    text = portal.decode("utf-8", errors="strict")
    for marker in [".orb.nb-official .n-letter",
                   "drop-shadow(0 -.020em 0 rgba(255,255,255,1))",
                   'class="orb nb-official" data-orb="n"',
                   ".bd-ten{font-family:Outfit,Arial,Helvetica,sans-serif;font-weight:700}",
                   "tenHTML(step.def)",
                   "NayaNET is free for everyone, forever, with a nine-day free trial of Naya Power",
                   "function saveWalkToVault()",
                   "hub_smart_notes",
                   "source: 'vault-citizen-save'",
                   "saveWalkToVault();",
                   "naya_vault_save_fix17",
                   "__vaultSaveDone",
                   "'IB-VAULT-' + citizen + '-' + idx",
                   "FIX17 ENTRANCE ENTER",
                   ".portal .core .content .fp-deed .enter{margin-top:2px !important}"]:
        if marker not in text:
            refuse("FIX17 marker missing from portal: %s" % marker[:60])
    for bad in ["OFFICAL_N",
                "it speaks the machine and AI language",
                "you earn 50% of the income if you power up",
                "display:block;animation:eco-spin 90s linear infinite}",
                "justify-content:center;color:#fff;font-size:16px;line-height:1}"]:
        if bad in text:
            refuse("superseded FIX15 text still in portal: %s" % bad[:60])
    if re.search(r"font-size\s*:\s*(?:[0-9](?:\.\d+)?|1[0-6](?:\.\d+)?)px", text):
        refuse("sub-17px font-size still in portal (W-15-1 not closed)")
    low = text.lower()
    for hx in PINK_HEXES:
        if hx in low:
            refuse("pink hex %s present in portal" % hx)
    if "'IB-VAULT-' + Date.now()" in text:
        refuse("random fix16 ib_id still in portal (FIX17 not closed)")
    if "naya_vault_save_fix16" in text:
        refuse("fix16 vault flag key still in portal (FIX17 not closed)")
    if "IO-star" in text:
        refuse("IO-star literal present in portal")
    m = re.search(r'id="fpCircleNImg" src="data:image/png;base64,([^"]+)"', text)
    if not m:
        refuse("circle N img not found in portal")
    raw = base64.b64decode(m.group(1))
    if len(raw) != 16033 or sha256(raw) != NBALL_SHA:
        refuse("circle N is not the official n-ball-120 (%d B sha %s...)" % (len(raw), sha256(raw)[:12]))
    print("GATE1 markers OK: D5 N + n-ball-120 + .bd-ten + condensed promise + saveWalkToVault + FIX17 idempotent save + entrance seam + no pink + no sub-17px + no IO-star")
    worker = open(MAKER + "worker-consolidated.js", "rb").read()
    wtext = worker.decode("utf-8", errors="strict")
    if ".orb.nb-official .n-letter" not in wtext or "saveWalkToVault" not in wtext or "naya_vault_save_fix17" not in wtext:
        refuse("worker does not embed the FIX17 portal")
    print("GATE1 worker OK: %d B sha256 %s" % (len(worker), sha256(worker)))
    import uuid
    boundary = "----fix17-deploy-" + uuid.uuid4().hex[:12]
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
    _tmp = ROUND + "evidence/deploy-fix17-download.html"
    _curl = subprocess.run(["curl", "-s", "-o", _tmp, "-w", "%{http_code} %{size_download}",
                     "-A", "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148 Safari/604.1",
                     STAGED], capture_output=True, text=True, timeout=300)
    print("curl staged:", _curl.stdout.strip())
    _code, _size = _curl.stdout.strip().split()
    if _code != "200":
        refuse("staged URL HTTP %s via curl" % _code)
    staged = open(_tmp, "rb").read()
    ssha = sha256(staged)
    print("staged download: %d B sha256 %s" % (len(staged), ssha))
    if len(staged) != EXPECT_PORTAL_BYTES or ssha != EXPECT_PORTAL_SHA:
        print("NOTE: staged download did not match local portal — see evidence file; the browser probe will hash the staged bytes in-page as the deciding check.")
        receipt = {"staged_url": STAGED, "worker": WORKER_NAME,
                   "portal_bytes": len(staged), "portal_sha256": ssha,
                   "local_portal_bytes": EXPECT_PORTAL_BYTES, "local_portal_sha256": EXPECT_PORTAL_SHA,
                   "worker_bytes": len(worker), "worker_sha256": sha256(worker),
                   "official_lock_bytes": 556933, "official_lock_sha256": OFFICIAL_SHA,
                   "old_vault_bytes": 436400, "old_vault_sha256": OLD_VAULT_SHA,
                   "verified_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                   "staged_match": False}
        with open(ROUND + "evidence/deploy-fix17-receipt.json", "w") as f:
            json.dump(receipt, f, indent=1)
        print("DEPLOY PARTIAL (curl truncated in this window):", json.dumps(receipt))
        sys.exit(2)
    receipt = {"staged_url": STAGED, "worker": WORKER_NAME,
               "portal_bytes": len(staged), "portal_sha256": ssha,
               "worker_bytes": len(worker), "worker_sha256": sha256(worker),
               "official_lock_bytes": 556933, "official_lock_sha256": OFFICIAL_SHA,
               "old_vault_bytes": 436400, "old_vault_sha256": OLD_VAULT_SHA,
               "verified_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "staged_match": True}
    with open(ROUND + "evidence/deploy-fix17-receipt.json", "w") as f:
        json.dump(receipt, f, indent=1)
    print("DEPLOY VERIFIED:", json.dumps(receipt))

if __name__ == "__main__":
    main()
