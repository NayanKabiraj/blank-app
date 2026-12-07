"""Storybook entry point (sample, 7 Dec 2026): the same plan schema as the other looks.

    python -m shorts.storybook.run --plan-file shorts/storybook/stories/lion_and_clever_rabbit.json --dry-run
"""
from __future__ import annotations

import argparse
import json
import logging
import shutil
import sys
from pathlib import Path

from .. import config
from ..paperui import run as paper_run
from ..plan import Plan
from . import build, thumbnail

log = logging.getLogger("shorts.storybook")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan-file", required=True)
    ap.add_argument("--langs", default=config.LANGS)
    ap.add_argument("--dry-run", action="store_true", help="render but do not upload")
    ap.add_argument("--out", default="output_storybook")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    raw = Path(args.plan_file).read_text(encoding="utf-8")
    plan = Plan.model_validate_json(raw)
    out = Path(args.out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    (out / "plan.json").write_text(raw, encoding="utf-8")
    langs = [x.strip() for x in args.langs.split(",") if x.strip()]
    r = paper_run.run_short(plan, langs, out, args.dry_run, build_mod=build, thumbs_mod=thumbnail, engine="storybook", write_history=False)
    (out / "result.json").write_text(json.dumps(r["results"], ensure_ascii=False, indent=1), encoding="utf-8")
    log.info("Done: %s", json.dumps(r["results"], ensure_ascii=False))
    return 1 if r["failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
