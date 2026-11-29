#!/usr/bin/env python3
"""FIX13 Gate 1 (deploy path) + deploy the fresh fix13 staging worker.
STAGED ONLY. Nothing live.

The deploy REFUSES unless, in this order:
  1. the locked family vault is exactly 436,400 B, sha256 8a25720d...
  2. the local portal.html is exactly the just-built FIX13 portal
     (47,435,154 B, sha256 fe9570cc3601c5fd404ff4f249547b57b8279227c368f7911f64d2cbc9fccf9d),
     NOT the fix12 portal (3de17e32...)
  3. the portal carries the FIX13 markers and ZERO pink hexes
  4. the built worker embeds that same portal
Then it PUTs the worker as official-walkthrough-fix13 (fresh name, the
fix12 URL is never reused), enables its workers.dev subdomain, and
verifies the staged URL by FULL curl download: HTTP 200 + bytes + sha
must equal the local portal. A receipt is written to
evidence/deploy-fix13-receipt.json. Any refusal exits non-zero and
deploys NOTHING.
Modelled on fix12's kill-old-link.py (same Cloudflare connection).
"""
import sys, os, json, hashlib, subprocess, urllib.request, time
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request

BASE = "https://api.cloudflare.com/client/v4"
ACCT = "b5e2a51b3e883f7722287c5f51b1196b"
WORKER_NAME = "official-walkthrough-fix13"
STAGED = "https://official-walkthrough-fix13.nayapower.workers.dev/"
MAKER = "/home/hatch/workspace/team-nitro/walkthrough-official-20261127/fix8/maker/"
ROUND = "/home/hatch/workspace/team-nitro/walkthrough-alignment-20261128/fix13-walkthrough/"
VAULT = "/home/hatch/workspace/team-nitro/element-family-vault/NayaNET-Element-Family-Locked-20261128.html"
VAULT_SHA = "8a25720d4a73e3a528aa0321e116d9fd0728a35f1ffc8a7de165d5944a4a8971"
EXPECT_PORTAL_SHA = "f2c1ec764a52e15f0ce37dcce6516acc9c43483ed37cd4eb6e4657e75a5708f2"
EXPECT_PORTAL_BYTES = 47444232
FIX12_SHA = "3de17e32ce2fff42155b8f65e1cf110b12c0c0308388ae3c8f323edfb94e636d"
PINK_HEXES = ["#ff69b4", "#e91e63", "#ec407a", "#f06292", "#f48fb1", "#ff4081", "#ff80ab"]

def sha256(b):
    return hashlib.sha256(b).hexdigest()

def refuse(msg):
    print("GATE1 DEPLOY REFUSED:", msg)
    sys.exit(1)

def main():
    # 1. vault fingerprint
    v = open(VAULT, "rb").read()
    if len(v) != 436400:
        refuse("vault size %d != 436400" % len(v))
    if sha256(v) != VAULT_SHA:
        refuse("vault sha mismatch")
    print("GATE1 vault OK: 436400 B sha256 8a25720d... (mtime %s)" % time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(os.path.getmtime(VAULT))))
    # 2. local portal is the just-built FIX13 portal, not fix12
    portal = open(MAKER + "portal.html", "rb").read()
    psha = sha256(portal)
    if len(portal) != EXPECT_PORTAL_BYTES or psha != EXPECT_PORTAL_SHA:
        refuse("portal is %d B sha %s... — expected FIX13 %d B %s..." % (len(portal), psha[:12], EXPECT_PORTAL_BYTES, EXPECT_PORTAL_SHA[:12]))
    if psha == FIX12_SHA:
        refuse("portal is still the fix12 bytes")
    print("GATE1 portal OK: %d B sha256 %s (mtime %s)" % (len(portal), psha, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(os.path.getmtime(MAKER + "portal.html")))))
    # 3. FIX13 markers + zero pink
    text = portal.decode("utf-8", errors="strict")
    for marker in [".bd-check span{display:flex;align-items:center;gap:12px",
                   ".bd-multisel-panel .bd-checks{display:flex;flex-direction:column",
                   ".bd-info-btn .orb{--s:48px}",
                   ".bd-info-btn .orb .glyph svg{stroke-width:3}"]:
        if marker not in text:
            refuse("FIX13 marker missing from portal: %s" % marker[:60])
    for bad in [".bd-check span{display:inline-block",
                ".bd-check input:checked+span{background:var(--lit",
                ".bd-checks .bd-check:nth-child(4n+2){--lit:#0f52ba"]:
        if bad in text:
            refuse("superseded pill/colour text still in portal: %s" % bad[:60])
    low = text.lower()
    for hx in PINK_HEXES:
        if hx in low:
            refuse("pink hex %s present in portal" % hx)
    print("GATE1 markers OK: FIX13 rows + 48px I present, pill/fill/cycle gone, pink hexes 0")
    # 4. worker embeds the same portal
    worker = open(MAKER + "worker-consolidated.js", "rb").read()
    wtext = worker.decode("utf-8", errors="strict")
    if ".bd-check span{display:flex;align-items:center;gap:12px" not in wtext:
        refuse("worker does not embed the FIX13 portal")
    print("GATE1 worker OK: %d B sha256 %s" % (len(worker), sha256(worker)))
    # PUT the worker
    import uuid
    boundary = "----fix13-deploy-" + uuid.uuid4().hex[:12]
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
    # enable workers.dev subdomain
    sub_url = "%s/accounts/%s/workers/scripts/%s/subdomain" % (BASE, ACCT, WORKER_NAME)
    sub_body = json.dumps({"enabled": True}).encode()
    req2 = urllib.request.Request(sub_url, data=sub_body, headers={"Content-Type": "application/json"}, method="POST")
    add_surrogate_to_request(req2, "custom.cloudflare", allowed_hosts=["api.cloudflare.com"])
    with urllib.request.urlopen(req2, timeout=60) as r:
        print("POST subdomain enable HTTP", r.status, r.read()[:200].decode(errors="ignore"))
    # verify by full download — via curl, not urllib: urllib's read of
    # this 47 MB body dies mid-stream (IncompleteRead at 28-42 MB);
    # curl downloads it whole (proven on the fix12 build). Browser UA
    # (Cloudflare 1010 refuses urllib's default UA on *.workers.dev).
    import subprocess as _sp
    _tmp = "/tmp/fix13-verify-download.html"
    _curl = _sp.run(["curl", "-s", "-o", _tmp, "-w", "%{http_code} %{size_download}",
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
        refuse("staged bytes do not match local portal")
    receipt = {"staged_url": STAGED, "worker": WORKER_NAME,
               "portal_bytes": len(staged), "portal_sha256": ssha,
               "worker_bytes": len(worker), "worker_sha256": sha256(worker),
               "vault_bytes": 436400, "vault_sha256": VAULT_SHA,
               "verified_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    with open(ROUND + "evidence/deploy-fix13-receipt.json", "w") as f:
        json.dump(receipt, f, indent=1)
    print("DEPLOY VERIFIED:", json.dumps(receipt))

if __name__ == "__main__":
    main()
