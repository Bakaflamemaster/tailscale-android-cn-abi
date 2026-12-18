#!/usr/bin/env python3
"""Push local files to GitHub via the Contents REST API (works when git://443 is blocked)."""
import base64
import json
import os
import sys
import urllib.request

TOKEN = os.environ["GH_TOKEN"]
OWNER = "Bakaflamemaster"
REPO = "tailscale-android-cn-abi"
BRANCH = "main"
API = f"https://api.github.com/repos/{OWNER}/{REPO}/contents"


def api(method, url, data=None):
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, method=method, headers={
        "Authorization": f"token {TOKEN}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "push-via-api",
        "Content-Type": "application/json",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, json.load(r)


for path in sys.argv[1:]:
    with open(path, "rb") as f:
        content = f.read()
    url = f"{API}/{path}?ref={BRANCH}"
    try:
        _, meta = api("GET", url)
        sha = meta["sha"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            sha = None
        else:
            raise
    payload = {
        "message": f"Update {path}",
        "content": base64.b64encode(content).decode(),
        "branch": BRANCH,
    }
    if sha:
        payload["sha"] = sha
    status, resp = api("PUT", f"{API}/{path}", payload)
    print(f"{path}: HTTP {status}, commit {resp.get('commit', {}).get('sha', '')[:8]}")
