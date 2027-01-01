"""Saves competitor thumbnails for measuring only. They are never used as picture material."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests


def get(v: dict, folder: Path, session=requests) -> str | None:
    f = folder / f"{v['video_id']}.jpg"
    if f.exists() and f.stat().st_size > 1500:
        return str(f)
    for u in (v["thumbnail_url"], f"https://i.ytimg.com/vi/{v['video_id']}/hqdefault.jpg"):
        try:
            r = session.get(u, timeout=20)
            if r.status_code == 200 and len(r.content) > 1500 and r.content[:3] == b"\xff\xd8\xff":
                f.write_bytes(r.content)
                return str(f)
        except requests.RequestException:
            continue
    return None


def download(videos: list[dict], folder: Path, session=requests) -> int:
    folder.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(6) as ex:
        for v, p in zip(videos, ex.map(lambda v: get(v, folder, session), videos)):
            v["thumb_path"] = p
    return sum(bool(v["thumb_path"]) for v in videos)
