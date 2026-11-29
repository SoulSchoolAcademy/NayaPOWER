#!/usr/bin/env python3
"""FIX10 — put the 11 rotation pictures into WELCOME_ASSETS KV.
Uses the registered custom.cloudflare connection (surrogate auth, never a
raw token), same pattern as cf-worker.py. Keys must match the staging
worker route: key = 'wbf-' + filename, route serves /<filename>.
Verifies each key with a GET after the PUT.
"""
import sys, urllib.request, hashlib, json
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request

BASE = "https://api.cloudflare.com/client/v4"
ACCT = "b5e2a51b3e883f7722287c5f51b1196b"
NS = "1cf80db6183245d19dd5296645a12bd0"
IMG = "/home/hatch/workspace/user/media_library/image/"
FILES = [
    ("Naya_Narzan.webp", "nayapic-naya-narzan.webp", "image/webp"),
    ("NAYA_POWER.jpg", "nayapic-naya-power.jpg", "image/jpeg"),
    ("Naya_Profile_2.jpg", "nayapic-naya-profile-2.jpg", "image/jpeg"),
    ("Naya_Profile_3.jpg", "nayapic-naya-profile-3.jpg", "image/jpeg"),
    ("Naya_Profile_4.jpg", "nayapic-naya-profile-4.jpg", "image/jpeg"),
    ("Naya_Profile_7.jpg", "nayapic-naya-profile-7.jpg", "image/jpeg"),
    ("Naya_Profile_black_face_zoom.jpg", "nayapic-naya-profile-black-face-zoom.jpg", "image/jpeg"),
    ("Sophia.png", "nayapic-sophia.png", "image/png"),
    ("Terra.png", "nayapic-terra.png", "image/png"),
    ("Naya.jpg", "nayapic-naya.jpg", "image/jpeg"),
    ("Astraea-c6e99738.jpg", "nayapic-astraea.jpg", "image/jpeg"),
]

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused")

def run(req):
    with urllib.request.build_opener(NoRedirect()).open(req, timeout=120) as resp:
        return resp.status, resp.read()

def authed(url, method="GET", data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    add_surrogate_to_request(req, "custom.cloudflare", allowed_hosts=["api.cloudflare.com"])
    return req

for src, name, ct in FILES:
    key = "wbf-" + name
    data = open(IMG + src, "rb").read()
    url = f"{BASE}/accounts/{ACCT}/storage/kv/namespaces/{NS}/values/{key}"
    try:
        st, body = run(authed(url, "PUT", data, {"Content-Type": ct}))
        ok = json.loads(body).get("success") if body else False
        print(f"PUT {name} {len(data)}B -> HTTP {st} success={ok}", flush=True)
        if not ok:
            print("  body:", body[:500]); sys.exit(1)
    except urllib.error.HTTPError as e:
        print(f"PUT {name} HTTP {e.code} {e.read().decode()[:500]}"); sys.exit(1)
    # verify: GET the value back, compare sha
    try:
        st, back = run(authed(url, "GET"))
        match = hashlib.sha256(back).hexdigest() == hashlib.sha256(data).hexdigest()
        print(f"  GET verify {len(back)}B sha_match={match}", flush=True)
        if not match:
            sys.exit(1)
    except urllib.error.HTTPError as e:
        print(f"GET {name} HTTP {e.code} {e.read().decode()[:300]}"); sys.exit(1)
print("KV DONE — all 11 verified")
