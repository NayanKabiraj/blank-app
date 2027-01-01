"""The whole run, from the script to the report. Used by the command line and the dashboard."""
import json
import re
import shutil
from pathlib import Path

from analysis.tools import Tools, load as load_tools
from database.db import DB
from generation.image_generator import CannotRun, backend
from intelligence import creative_director, story_extractor, variation_manager
from rendering.export import bundle
from reports import html_report
from research import competitor_analysis, performance_analysis, text_research, thumbnail_downloader, youtube_search
from settings import at, log

STAGES = ["story", "research", "competitors", "concepts", "pictures", "report"]
SHARE = dict(zip(STAGES, (.02, .1, .3, .35, .95, 1.0)))


def dry_tools() -> Tools:
    """Stand-ins for the models, so a dry run needs no download. Their opinions are fixed numbers."""
    import numpy as np

    class C:
        def images(self, ims):
            v = np.stack([(lambda a: a - a.mean() + 1e-3)(im[::max(im.shape[0] // 8, 1), ::max(im.shape[1] // 8, 1)][:8, :8].astype(np.float32).mean(2).ravel()) for im in ims])
            return v / np.linalg.norm(v, axis=1, keepdims=True)

        def text(self, ts):
            return np.stack([np.ones(64, np.float32) / 8 for _ in ts])

        def choose(self, v, words):
            p = np.full(len(words), .4 / max(len(words) - 1, 1))
            p[0] = .6
            return p / p.sum()

    class D:
        def boxes(self, im):
            return [{"kind": "animal", "conf": .9, "box": [.3, .3, .6, .9]}]
    return Tools(C(), D(), None)


def run(title: str, script: str, cfg: dict, animal="", location="", background="", frames=None, headlines=None, dry=False, tools=None, db=None, pid=None, search=None, brief=None) -> dict:
    """brief (optional): {"words": {...}, "promises": {"1": ...}, "pictures": {"1": ...}} written by a person; everything else is found by the program."""
    lg, db = log(), db or DB(at(cfg["database"]))
    slug = re.sub(r"[^\w-]+", "-", title.lower()).strip("-")[:50] or "project"
    pid = pid or db.put("projects", {"title": title, "animal": animal, "location": location, "language": cfg["language"], "status": "running"})
    folder = at(cfg["output_dir"]) / f"{pid:04d}-{slug}"
    folder.mkdir(parents=True, exist_ok=True)

    def tell(stage, part=0.0, text=""):
        i = STAGES.index(stage)
        lo = SHARE[STAGES[i - 1]] if i else 0
        db.change("projects", {"id": pid}, stage=text or stage, progress=round(lo + (SHARE[stage] - lo) * part, 3), folder=str(folder))
        lg.info("%s", text or stage)
    try:
        tell("story", 0, "reading the script")
        story = story_extractor.extract(title, script, animal, location, background)
        animal = story["animal"]
        db.change("projects", {"id": pid}, animal=animal, story={k: v for k, v in story.items() if k != "text"})
        tell("research", 0, "looking for other videos on this subject")
        if dry:
            vids, note = [], {"source": "none", "queries": youtube_search.queries(title, animal, location), "found": 0, "errors": ["dry run: no search was made"]}
        else:
            vids, note = (search or youtube_search.search)(title, animal, location, cfg, db)
        performance_analysis.measure(vids)
        tools = tools or (dry_tools() if dry else load_tools(cfg))
        tell("competitors", 0, f"measuring {len(vids)} thumbnails of others")
        if vids:
            thumbnail_downloader.download(vids, at("data") / "competitors")
        note["analysis"] = competitor_analysis.analyse(vids, tools, animal)
        for v in vids:
            db.put("videos", {"project_id": pid, **{k: v.get(k) for k in ("video_id", "title", "channel", "url", "thumbnail_url", "views", "likes", "comments", "published", "age_days", "subscribers", "views_per_day",
                                                                       "views_per_sub", "engagement", "relative", "query", "source", "thumb_path", "features", "style")}})
        (folder / "research.json").write_text(json.dumps({"research": note, "videos": vids}, ensure_ascii=False, indent=1), encoding="utf-8")
        tell("concepts", 0, "choosing five ideas")
        cons = creative_director.concepts(story, cfg, {**(headlines or {}), **{int(k): v for k, v in (brief or {}).get("promises", {}).items()}}, {int(k): v for k, v in (brief or {}).get("pictures", {}).items()})[:cfg["variations"]]
        seeds = [] if dry else [s for s in (f"{location.split(',')[0]} {animal}".strip(), f"man eating {animal}", title) if s]
        note["text"] = text_research.study(vids, seeds, hl="hi" if cfg["language"] == "hi" else "en")
        if cfg["lettering"] == "stack":
            w = text_research.choose(story, note["text"], cfg["language"], (brief or {}).get("words"))
            for c in cons:
                c["look"] = (brief or {}).get("look", "poster")
                c["words"] = {**w, **(brief or {}).get("words_for", {}).get(str(c["concept"]), {})}
            note["words"] = w
        tell("pictures", 0, "preparing the pictures")
        errors = []
        try:
            gen = backend(cfg, tools, frames, animal, dry)
        except CannotRun as e:
            raise CannotRun(f"{e}") from None
        thumbs, errs = variation_manager.run(pid, cons, gen, tools, cfg, folder, db, animal, [] if dry else variation_manager.record(cfg["analysis"]["layout_record"]), lambda f, s: tell("pictures", f, s))
        errors += errs
        tell("report", .5, "writing the report")
        files = []
        for t in thumbs:
            f = folder / f"{t['rank']}_{t['name'].lower().replace(' ', '_')}.jpg"
            shutil.copy(t["path"], f)
            t["path"] = str(f)
            files.append(f)
            db.change("thumbnails", {"project_id": pid, "concept": t["concept"], "attempt": t["attempt"]}, path=str(f))
        page = html_report.write(folder, {"id": pid, "title": title, "animal": animal, "location": story["location"]}, story, thumbs, vids, note, errors, cfg, gen.name)
        if files:
            bundle(files + [page], folder / "thumbnails.zip")
        if errors:
            (folder / "errors.txt").write_text("\n".join(errors), encoding="utf-8")
        state = "done" if len(thumbs) == len(cons) else "incomplete"
        db.change("projects", {"id": pid}, status=state, stage="finished", progress=1.0, error="\n".join(errors) or None)
        return {"id": pid, "status": state, "folder": str(folder), "report": str(page), "backend": gen.name, "thumbnails": thumbs, "errors": errors, "research": note}
    except Exception as e:
        db.change("projects", {"id": pid}, status="failed", error=f"{type(e).__name__}: {e}")
        (folder / "errors.txt").write_text(f"{type(e).__name__}: {e}", encoding="utf-8")
        raise
