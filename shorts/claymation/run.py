"""Claymation entry point (owner decision 6 Dec 2026): the SAME plan schema and the same upload queue, thumbnail and history as Paper UI, with the clay look.

    python -m shorts.claymation.run --plan-file plan.json                 # Short: render + upload
    python -m shorts.claymation.run --plan-file plan.json --dry-run       # render only (outputs go to ./output_claymation, nothing is written to videos/)
    python -m shorts.claymation.run --plan-file plan.json --validate-only

Documentaries are NOT clay yet: a 6-8 minute 16:9 film is about 5,000 frames, more than one runner can render in its 6 hour limit, so `--documentary` is handed to Paper UI with a warning until sharded rendering exists.
"""
from __future__ import annotations

import argparse
import json
import datetime as dt
import logging
import os
import shutil
import sys
from pathlib import Path

from .. import config
from ..paperui import run as paper_run
from ..plan import Plan, validate
from . import build, thumbnail

log = logging.getLogger("shorts.claymation")


def history_from(folder: str) -> int:
    """`run history <dir>`: merge the result.json files the per-language jobs produced into one history entry (same idea as shorts.director.run)."""
    base = Path(folder)
    results, plan_file = {}, None
    for rj in sorted(base.rglob("result.json")):
        results.update(json.loads(rj.read_text(encoding="utf-8")))
        plan_file = plan_file or next(iter(rj.parent.glob("plan.json")), None)
    if not results or not plan_file:
        log.warning("history: no results found in %s", folder)
        return 0
    paper_run.write_short_history(Plan.model_validate_json(plan_file.read_text(encoding="utf-8")), results, dt.date.today().isoformat(), "claymation")
    log.info("history written for %s", sorted(results))
    return 0


def main() -> int:
    if len(sys.argv) > 2 and sys.argv[1] == "history":
        return history_from(sys.argv[2])
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan-file", required=True)
    ap.add_argument("--langs", default=config.LANGS)
    ap.add_argument("--documentary", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="render but do not upload")
    ap.add_argument("--validate-only", action="store_true")
    ap.add_argument("--keep-in-repo", action="store_true")
    ap.add_argument("--out", default="output_claymation")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    if args.documentary:
        log.warning("Claymation documentaries need sharded rendering (not built yet): rendering this one with Paper UI")
        sys.argv = [sys.argv[0], *[a for a in sys.argv[1:] if a != "--out"]]
        return paper_run.main()
    langs = [x.strip() for x in args.langs.split(",") if x.strip()]
    raw = Path(args.plan_file).read_text(encoding="utf-8")
    plan = Plan.model_validate_json(raw)
    problems = validate(plan)
    from .. import viral
    problems = [*problems, *viral.plan_problems(plan)]
    for p in problems:
        log.warning("Plan check: %s", p)
    if args.validate_only:
        log.info("Plan OK: %s | %d problem(s)", plan.topic, len(problems))
        return 0
    out = Path(args.out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    (out / "plan.json").write_text(raw, encoding="utf-8")
    # per-language runners (daily-shorts.yml) set CLAY_DEFER_HISTORY: one `history` job writes the topic memory after both finish
    r = paper_run.run_short(plan, langs, out, args.dry_run, build_mod=build, thumbs_mod=thumbnail, engine="claymation", write_history=not os.environ.get("CLAY_DEFER_HISTORY"))
    (out / "result.json").write_text(json.dumps(r["results"], ensure_ascii=False, indent=1), encoding="utf-8")
    log.info("Done: %s", json.dumps(r["results"], ensure_ascii=False))
    return 1 if r["failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
