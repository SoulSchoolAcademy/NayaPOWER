#!/usr/bin/env python3
"""Enable the workers.dev route for a worker (new workers have it disabled
by default -> 404 error code 1042). POST /accounts/{id}/workers/scripts/
{name}/subdomain {"enabled": true}. Uses the registered custom.cloudflare
connection; never touches a raw token."""
import sys, json, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request

ACCT = "b5e2a51b3e883f7722287c5f51b1196b"
NAME = sys.argv[1]
url = f"https://api.cloudflare.com/client/v4/accounts/{ACCT}/workers/scripts/{NAME}/subdomain"
req = urllib.request.Request(url, data=json.dumps({"enabled": True}).encode(),
                             headers={"Content-Type": "application/json"}, method="POST")
add_surrogate_to_request(req, "custom.cloudflare", allowed_hosts=["api.cloudflare.com"])
try:
    with urllib.request.build_opener().open(req, timeout=60) as resp:
        print("HTTP", resp.status, resp.read().decode()[:500])
except urllib.error.HTTPError as e:
    print("HTTP", e.code, e.read().decode()[:1000]); sys.exit(1)
