"""Create a documentary project folder.

    python3 new_project.py <series: jim-corbett|indian-history|world-history> <slug> [--tier 15] [--lang hi] [--title "..."]
Creates documentary-studio/projects/<series>/<slug>/ with the stage folders, manifest.json, progress.json, approval.json (everything "not given") and the templates copied in.
"""
from __future__ import annotations
import json, shutil, sys
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import STUDIO, load_yaml

STAGES = ["research", "story", "script", "narration", "visuals", "audio", "film", "quality", "youtube"]


def create(series: str, slug: str, tier: int = 10, lang: str = "hi", title: str = "") -> Path:
    cfg = load_yaml("production.yaml")
    if series not in ("jim-corbett", "indian-history", "world-history"):
        raise SystemExit("series must be jim-corbett, indian-history or world-history")
    if tier not in cfg["project"]["tiers_minutes"] or lang not in cfg["project"]["languages"]:
        raise SystemExit("unsupported tier or language")
    d = STUDIO / "projects" / series / slug
    if d.exists():
        raise SystemExit(f"{d} already exists (never overwrite a project)")
    for s in STAGES:
        (d / s).mkdir(parents=True)
    t = STUDIO / "templates"
    shutil.copy(t / "research-template.md", d / "research" / "dossier.md")
    shutil.copy(t / "documentary-outline.md", d / "story" / "outline.md")
    shutil.copy(t / "narration-template.md", d / "narration" / "narration.md")
    shutil.copy(t / "scene-template.json", d / "visuals" / "scene-template.json")
    shutil.copy(t / "production-checklist.md", d / "quality" / "production-checklist.md")
    shutil.copy(t / "youtube-package.md", d / "youtube" / "youtube-package.md")
    wpm = load_yaml("narration.yaml")["languages"][lang]["words_per_minute"]
    manifest = {"title": title or slug, "slug": slug, "series": "jungle" if series == "jim-corbett" else "history", "folder_series": series, "language": lang,
                "tier_minutes": tier, "word_budget": int(tier * wpm), "created": date.today().isoformat(), "stages": STAGES}
    (d / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    (d / "progress.json").write_text(json.dumps({s: "not started" for s in STAGES}, indent=1), encoding="utf-8")
    (d / "approval.json").write_text(json.dumps({"paid_generation": None, "final_export": None, "publishing": None,
        "note": "set each to {\"approved_by\": ..., \"date\": ...} only after the user's explicit yes; null means not approved"}, indent=1), encoding="utf-8")
    return d


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2:
        print(__doc__); raise SystemExit(2)
    opt = lambda k, dflt: a[a.index(k) + 1] if k in a else dflt
    print(create(a[0], a[1], int(opt("--tier", 10)), opt("--lang", "hi"), opt("--title", "")))
