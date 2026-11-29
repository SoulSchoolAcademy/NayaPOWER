#!/usr/bin/env python3
"""FIX13 Gate 3 — kill the fix12 link: replace the old staging worker
(official-walkthrough-fix12) with a tiny worker that 302-redirects every
request to the fresh fix13 link. Run ONLY after the fix13 link is proven.
Uses the registered custom.cloudflare connection (surrogate auth), same
pattern as cf-worker.py. No KV bindings on the redirect worker.
"""
import urllib.request, json, hashlib
import sys
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request

BASE = "https://api.cloudflare.com/client/v4"
ACCT = "b5e2a51b3e883f7722287c5f51b1196b"
NEW = "https://official-walkthrough-fix13.nayapower.workers.dev"
OLD = "official-walkthrough-fix12"

WORKER = """// FIX13 Gate 3 — the fix12 link is DEAD. Every request 302s to the fresh fix13 link.
export default {
  async fetch(req) {
    const u = new URL(req.url);
    return Response.redirect(%s + u.pathname + u.search, 302);
  }
};
""" % json.dumps(NEW)

def authed(url, method="GET", data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    add_surrogate_to_request(req, "custom.cloudflare", allowed_hosts=["api.cloudflare.com"])
    return req

def run(req):
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.status, r.read()

if __name__ == "__main__":
    import uuid
    boundary = "----fix13-redirect-" + uuid.uuid4().hex[:12]
    meta = json.dumps({"main_module": "worker.js"}).encode()
    parts = []
    parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"metadata\"\r\nContent-Type: application/json\r\n\r\n".encode() + meta + b"\r\n")
    parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"worker.js\"; filename=\"worker.js\"\r\nContent-Type: application/javascript+module\r\n\r\n".encode() + WORKER.encode() + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    body = b"".join(parts)
    url = f"{BASE}/accounts/{ACCT}/workers/scripts/{OLD}"
    st, resp = run(authed(url, "PUT", body, {"Content-Type": f"multipart/form-data; boundary={boundary}"}))
    print("PUT redirect worker ->", OLD, "HTTP", st, resp[:300].decode(errors="ignore"))
    print("redirect worker sha256:", hashlib.sha256(WORKER.encode()).hexdigest())
    # verify: the old URL must 302 to the new link
    import subprocess
    out = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code} %{redirect_url}",
                          "https://official-walkthrough-fix12.nayapower.workers.dev/"],
                         capture_output=True, text=True, timeout=120)
    print("old link now:", out.stdout.strip())
