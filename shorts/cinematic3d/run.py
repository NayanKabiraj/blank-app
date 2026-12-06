"""CLI: render a plan (the channel's usual Plan JSON) as a cinematic 3D video. Never uploads.

    python -m shorts.cinematic3d.run --plan-file plan.json --lang en [--preview] [--out dir]
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

from . import HISTORY, styles
from .build import build
from ..plan import Plan


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan-file", required=True)
    ap.add_argument("--lang", default="en")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--out", default="output_cinematic3d")
    ap.add_argument("--remember", action="store_true", help="record the look in data/cinematic3d/history.json when the checks pass")
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    plan = Plan.model_validate_json(Path(a.plan_file).read_text(encoding="utf-8"))
    script = plan.english if a.lang == "en" else plan.hindi
    rep = build(script, a.lang, plan.topic, plan.niche, Path(a.out), a.preview, plan.mood)
    print(json.dumps({k: rep.get(k) for k in ("family", "preview", "errors", "seconds", "video")}, ensure_ascii=False))
    if rep.get("quality"):
        for c in rep["quality"]["checks"]:
            print(("PASS " if c["ok"] else "FAIL ") + c["name"] + ": " + c["detail"])
        if a.remember and rep["quality"]["ok"]:
            styles.remember(HISTORY, plan.topic, rep["look"])
    return 0 if not rep.get("errors") and (rep.get("quality", {"ok": True})["ok"]) else 1


if __name__ == "__main__":
    sys.exit(main())
