#!/usr/bin/env python3
"""Set GitHub Actions repository secrets via the REST API (libsodium sealed box)."""
import base64
import json
import os
import sys
import urllib.request

import nacl.public

TOKEN = os.environ["GH_TOKEN"]
OWNER = "Bakaflamemaster"
REPO = "tailscale-android-cn-abi"
API = f"https://api.github.com/repos/{OWNER}/{REPO}/actions/secrets"


def api_get(url):
    req = urllib.request.Request(url, headers={
        "Authorization": f"token {TOKEN}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "set-secrets-script",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def api_put(url, data):
    body = json.dumps(data).encode()
    req = urllib.request.Request(url, data=body, method="PUT", headers={
        "Authorization": f"token {TOKEN}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "set-secrets-script",
        "Content-Type": "application/json",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read().decode()[:200]


key = api_get(f"{API}/public-key")
pub = nacl.public.PublicKey(base64.b64decode(key["key"]))
key_id = key["key_id"]
print(f"public key id: {key_id}")

with open(r"C:\tools\tailscale-release.jks.base64", "r", encoding="utf-8") as f:
    jks_b64 = f.read().strip()

secrets = {
    "JKS_BASE64": jks_b64,
    "JKS_PASSWORD": "tailscale-local",
    "JKS_KEY_ALIAS": "tailscale",
}

for name, value in secrets.items():
    enc = nacl.public.SealedBox(pub).encrypt(value.encode())
    status, resp = api_put(f"{API}/{name}", {
        "key_id": key_id,
        "encrypted_value": base64.b64encode(enc).decode(),
    })
    print(f"{name}: HTTP {status} {resp}")
