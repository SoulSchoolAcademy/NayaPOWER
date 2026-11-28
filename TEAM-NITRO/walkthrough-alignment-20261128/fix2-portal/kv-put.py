#!/usr/bin/env python3
"""Cloudflare KV PUT for the FIX2 agreement file. Same credential pattern
as ~/workspace/project-intelligence/cf-worker.py (registered
custom.cloudflare connection via add_surrogate_to_request; never touches
a raw token). Usage:
  kv-put.py <account_id> <namespace_id> <key> <file>
  kv-get.py <account_id> <namespace_id> <key> <outfile>  (same file, cmd get)
Prints status + size + sha256 for verification.
"""
import sys, hashlib, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request
BASE = "https://api.cloudflare.com/client/v4"

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")

def run(req):
    with urllib.request.build_opener(NoRedirect()).open(req, timeout=120) as resp:
        return resp.status, resp.read()

def main():
    cmd, acct, ns, key = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
    url = f"{BASE}/accounts/{acct}/storage/kv/namespaces/{ns}/values/{key}"
    if cmd == "put":
        data = open(sys.argv[5], "rb").read()
        req = urllib.request.Request(url, data=data, method="PUT",
            headers={"Content-Type": "application/octet-stream"})
        add_surrogate_to_request(req, "custom.cloudflare", allowed_hosts=["api.cloudflare.com"])
        try:
            status, body = run(req)
            print(f"HTTP {status} bytes={len(data)} sha256={hashlib.sha256(data).hexdigest()} resp={body.decode()[:500]}")
        except urllib.error.HTTPError as e:
            print(f"HTTP {e.code} {e.read().decode()[:1000]}")
            sys.exit(1)
    elif cmd == "get":
        req = urllib.request.Request(url, method="GET")
        add_surrogate_to_request(req, "custom.cloudflare", allowed_hosts=["api.cloudflare.com"])
        try:
            status, body = run(req)
            open(sys.argv[5], "wb").write(body)
            print(f"HTTP {status} bytes={len(body)} sha256={hashlib.sha256(body).hexdigest()} file={sys.argv[5]}")
        except urllib.error.HTTPError as e:
            print(f"HTTP {e.code} {e.read().decode()[:1000]}")
            sys.exit(1)

if __name__ == "__main__":
    main()
