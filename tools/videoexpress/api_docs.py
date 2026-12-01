"""Prints the public API docs of api.videoexpress.ai (no key needed) so the endpoints can be read. GET only."""
import requests

r = requests.get("https://api.videoexpress.ai/docs", headers={"User-Agent": "Mozilla/5.0 (probe)"}, timeout=30)
print(r.status_code, r.headers.get("content-type"), len(r.text))
print(r.text)
