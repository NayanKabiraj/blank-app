"""Read-only test of the documented VideoExpress endpoints with the user key (X-API-Key). GET only; prints a summary, never the key or the email."""
import json
import os
import re

import requests

KEY = os.environ["VIDEOEXPRESS_API_KEY"].strip()
B = "https://api.videoexpress.ai/v1"
UA = {"User-Agent": "Mozilla/5.0 (probe)"}


def show(path, headers, params=None):
    r = requests.get(B + path, headers={**UA, **headers}, params=params, timeout=30)
    body = r.text.replace(KEY, "***")
    body = re.sub(r'[\w.+-]+@[\w-]+\.[\w.]+', "<email>", body)
    print(f"{r.status_code} GET {path} {params or ''} hdrs={sorted(headers)} -> {body[:900]}")
    return r


print("== user key only (X-API-Key)")
for p, q in (("/user_data", None), ("/categories", None), ("/documents", {"limit": 10, "type": "video"})):
    show(p, {"X-API-Key": KEY}, q)
print("== user key as Authorization / as X-App-Key too (is the app key the same value?)")
show("/user_data", {"X-API-Key": KEY, "X-App-Key": KEY})
show("/user_data", {"Authorization": f"Bearer {KEY}"})
