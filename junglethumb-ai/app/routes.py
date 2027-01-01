"""What the dashboard asks for. One project runs at a time, in the background."""
import json
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fastapi import APIRouter, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

import pipeline
import settings
from database.db import DB
from intelligence.story_extractor import ANIMALS
from settings import at

router, pool, lock = APIRouter(), ThreadPoolExecutor(1), threading.Lock()
_tools = None


def database() -> DB:
    return DB(at(settings.load()["database"]))


def work(pid, title, script, animal, location, background, frames, language, backend, dry):
    global _tools
    cfg = settings.load(**{"language": language, "generation.backend": backend})
    try:
        if not dry and _tools is None:                       # the models stay loaded for the next project
            with lock:
                from analysis.tools import load
                _tools = load(cfg)
        pipeline.run(title, script, cfg, animal, location, background, frames or None, None, dry, None if dry else _tools, database(), pid)
    except Exception as e:                                   # the reason is stored with the project and shown in the dashboard
        database().change("projects", {"id": pid}, status="failed", error=f"{type(e).__name__}: {e}")


@router.get("/options")
def options():
    c = settings.load()
    return {"animals": list(ANIMALS), "weights": c["scoring"], "language": c["language"]}


@router.get("/hardware")
def hardware():
    from generation.model_manager import hardware as h       # slow the first time: it loads torch
    return h()


@router.post("/projects")
async def start(title: str = Form(...), animal: str = Form(""), location: str = Form(""), background: str = Form(""), script: str = Form(""), frames: str = Form(""), language: str = Form("en"),
                backend: str = Form("auto"), dry: bool = Form(False), file: UploadFile | None = None):
    if file and file.filename:
        try:
            script = (await file.read(2_000_001)).decode("utf-8")
        except UnicodeDecodeError:
            raise HTTPException(400, "The file is not a text file in UTF-8.")
    if not script.strip():
        raise HTTPException(400, "Add the narration: upload a Markdown file or paste the text.")
    if len(script) > 2_000_000:
        raise HTTPException(400, "The narration is larger than 2 MB.")
    if language not in ("en", "hi") or backend not in ("auto", "frames", "comfyui", "diffusers"):
        raise HTTPException(400, "Unknown language or picture source.")
    if frames and not Path(frames).is_dir():
        raise HTTPException(400, f"There is no folder {frames} on this computer.")
    pid = database().put("projects", {"title": title.strip(), "animal": animal, "location": location, "language": language, "status": "waiting", "stage": "waiting for its turn", "progress": 0})
    pool.submit(work, pid, title.strip(), script, animal, location, background, frames, language, backend, dry)
    return {"id": pid}


@router.get("/projects")
def projects():
    return database().rows("SELECT id, title, animal, location, status, stage, progress, created FROM projects ORDER BY id DESC LIMIT 100")


@router.get("/projects/{pid}")
def project(pid: int):
    db = database()
    p = db.project(pid)
    if not p:
        raise HTTPException(404, "There is no such project.")
    load = lambda r, ks: {**r, **{k: json.loads(r[k]) if r.get(k) else None for k in ks}}
    th = [load(r, ("metrics", "scores", "problems")) for r in db.rows("SELECT * FROM thumbnails WHERE project_id=? ORDER BY COALESCE(rank, 99), concept, attempt", pid)]
    vi = [load(r, ("features",)) for r in db.rows("SELECT * FROM videos WHERE project_id=? ORDER BY COALESCE(relative, 0) DESC LIMIT 40", pid)]
    f = Path(p["folder"] or ".") / "research.json"
    return {**p, "story": json.loads(p["story"]) if p["story"] else None, "thumbnails": [t for t in th if t["rank"]], "attempts": len(th), "videos": vi, "research": json.loads(f.read_text(encoding="utf-8"))["research"] if p["folder"] and f.exists() else None}


@router.get("/projects/{pid}/file/{name:path}")
def file(pid: int, name: str):
    p = database().project(pid)
    if not p or not p["folder"]:
        raise HTTPException(404, "There is no such project.")
    root = Path(p["folder"]).resolve()
    f = (root / name).resolve()
    if not f.is_relative_to(root) or not f.is_file():
        raise HTTPException(404, "There is no such file.")
    return FileResponse(f, filename=f.name if f.suffix in (".zip", ".jpg") and "download" in name else None)
