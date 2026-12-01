"""Read-only probe of the VideoExpress API (owner request 1 Dec 2026): finds the docs / API host and tests the key with GET requests only.
Never creates, renders or publishes anything. The key comes from the VIDEOEXPRESS_API_KEY environment variable and is never printed."""
import json
import os
import re
import sys

import requests

KEY = os.environ.get("VIDEOEXPRESS_API_KEY", "").strip()
if not KEY:
    sys.exit("VIDEOEXPRESS_API_KEY is not set (add it as a repository secret).")
UA = {"User-Agent": "Mozilla/5.0 (probe)"}
HOSTS = ["https://videoexpress.ai", "https://www.videoexpress.ai", "https://api.videoexpress.ai", "https://app.videoexpress.ai"]
DOC_PATHS = ["/", "/api", "/docs", "/developers", "/developer", "/api-docs", "/openapi.json", "/swagger.json", "/api/docs", "/api/openapi.json", "/pricing"]
AUTH_PATHS = ["/api/v1/me", "/api/me", "/v1/me", "/api/v1/user", "/api/v1/account", "/api/v1/credits", "/api/credits", "/v1/credits", "/api/v1/videos", "/v1/videos", "/api/videos",
              "/api/v1/templates", "/api/v1/projects", "/api/v1/voices"]
SCHEMES = [("Authorization", f"Bearer {KEY}"), ("x-api-key", KEY), ("X-API-Key", KEY), ("api-key", KEY), ("Authorization", f"Token {KEY}")]


def clip(t, n=400):
    return re.sub(r"\s+", " ", t.replace(KEY, "***"))[:n]


def get(url, headers=None):
    try:
        r = requests.get(url, headers={**UA, **(headers or {})}, timeout=20, allow_redirects=True)
        return r
    except Exception as e:  # noqa: BLE001
        print(f"  ERR {url}: {clip(str(e), 160)}")
        return None


print("== 1. public pages (no key)")
found = set()
for h in HOSTS:
    for p in DOC_PATHS:
        r = get(h + p)
        if r is None:
            if p == "/":
                break
            continue
        ct = r.headers.get("content-type", "")
        print(f"{r.status_code} {h}{p} [{ct.split(';')[0]}] {len(r.text)}b")
        if r.status_code == 200 and "html" in ct or "json" in ct:
            for m in re.findall(r"""(?:href|src|url)=["']([^"']*(?:api|docs?|developer|openapi|swagger)[^"']*)["']""", r.text, re.I)[:12]:
                found.add(m)
            if p in ("/openapi.json", "/swagger.json", "/api/openapi.json") and r.status_code == 200:
                print("  OPENAPI:", clip(r.text, 1500))
            elif p in ("/api", "/docs", "/developers", "/api-docs") and r.status_code == 200:
                print("  BODY:", clip(re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", r.text, flags=re.S), 900))
print("links mentioning api/docs:", sorted(found)[:30])

print("== 2. key tests (GET only)")
for h in HOSTS:
    r0 = get(h + "/")
    if r0 is None:
        continue
    for p in AUTH_PATHS:
        for name, val in SCHEMES[:2]:
            r = get(h + p, {name: val})
            if r is None:
                break
            tag = "OK " if r.status_code == 200 else "   "
            if r.status_code not in (404, 405):
                print(f"{tag}{r.status_code} {h}{p} ({name}) [{r.headers.get('content-type','').split(';')[0]}] {clip(r.text, 300)}")
print("done")
