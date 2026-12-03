"""anidoodle chalkboard Short entry point (owner request, 3 Dec 2026): the SAME plan schema as the other Shorts (`shorts.plan.Plan`; `graphic` is ignored) with
`animation_pack` = the id of the film in `anidoodle/films/<id>/film.ts` (each language). Same upload queue, thumbnail, history and closing line as the other styles;
uploads go to the main CuriousLoop channel (explainers, what-if, myth, mind and body).

    python -m shorts.anidoodle.run --plan-file plan.json              # render + upload
    python -m shorts.anidoodle.run --plan-file plan.json --dry-run    # render only
    python -m shorts.anidoodle.run --plan-file plan.json --validate-only
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import logging
import shutil
import sys
from pathlib import Path

from .. import config, pending, strategy, upload
from ..plan import Plan
from ..lineart import thumbnail as thumbs
from . import build

log = logging.getLogger("shorts.anidoodle")


def problems(plan: Plan, langs: list[str] | None = None) -> list[str]:
    """The channel's usual Short checks (hook, intro, questions, word count, SEO, curiosity test ...) plus the film checks (shorts.plan.validate)."""
    from .. import plan as planmod
    return planmod.validate(plan)


def run_short(plan: Plan, langs: list[str], out: Path, dry_run: bool) -> dict:
    scripts = {"en": plan.english, "hi": plan.hindi}
    today = dt.date.today().isoformat()
    results, failures = {}, []
    if not dry_run and upload.can_upload("en"):
        log.info("Queue: %s", pending.flush(langs))
    for lang in langs:
        try:
            script = scripts[lang]
            video, frame = build.build_short(script, lang, plan.mood, out / f"work_{lang}", script.animation_pack)
            final = out / f"{today}_{lang}.mp4"
            shutil.move(video, final)
            thumb = thumbs.for_script(script, frame, out / f"{today}_{lang}.jpg")
            desc = strategy.up_next(script.description, script.next_video, lang)
            (out / f"{today}_{lang}_youtube.txt").write_text(
                f"TITLE:\n{script.title} #Shorts\n\nDESCRIPTION:\n{desc}\n\nTAGS:\n{', '.join(script.tags)}\n\nPINNED COMMENT:\n{script.pinned_comment}\n", encoding="utf-8")
            entry = {"file": final.name, "engine": "anidoodle"}
            day = config.VIDEOS_DIR / today
            day.mkdir(parents=True, exist_ok=True)
            shutil.copy2(final, day / f"anidoodle_{lang}.mp4")
            shutil.copy2(out / f"{today}_{lang}_youtube.txt", day / f"anidoodle_{lang}_youtube.txt")
            shutil.copy2(thumb, day / f"anidoodle_{lang}_thumbnail.jpg")
            entry["saved_to"] = f"videos/{today}/anidoodle_{lang}.mp4"
            if dry_run:
                log.info("Dry run: not uploading %s", final)
            else:
                entry.update(pending.publish(final, script, lang, description=desc, topic=plan.topic, thumbnail=thumb))
            results[lang] = entry
        except Exception:  # noqa: BLE001 - keep going so the other language can still be made
            log.exception("Failed to produce the %s anidoodle Short", lang)
            failures.append(lang)
    if not dry_run and results:
        config.DATA_DIR.mkdir(exist_ok=True)
        hist = json.loads(config.HISTORY_FILE.read_text()) if config.HISTORY_FILE.exists() else []
        hist.append({"date": today, "niche": plan.niche, "topic": plan.topic, "mood": plan.mood, "cluster": plan.cluster, "follow_ups": plan.follow_ups,
                     "next_video": plan.english.next_video, "gate_score": plan.gate_score, "engine": "anidoodle", "videos": results})
        plans_dir = config.DATA_DIR / "plans"
        plans_dir.mkdir(exist_ok=True)
        (plans_dir / f"{today}.json").write_text(plan.model_dump_json(indent=2), encoding="utf-8")
        config.HISTORY_FILE.write_text(json.dumps(hist[-365:], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"results": results, "failures": failures}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan-file", required=True)
    ap.add_argument("--langs", default=config.LANGS)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--validate-only", action="store_true")
    ap.add_argument("--out", default="output_anidoodle")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    langs = [x.strip() for x in args.langs.split(",") if x.strip()]
    raw = Path(args.plan_file).read_text(encoding="utf-8")
    plan = Plan.model_validate_json(raw)
    probs = problems(plan, langs)
    for x in probs:
        log.warning("Plan check: %s", x)
    if args.validate_only:
        log.info("Plan OK: %s | %d problem(s)", plan.topic, len(probs))
        return 1 if probs else 0
    out = Path(args.out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    (out / "plan.json").write_text(raw, encoding="utf-8")
    r = run_short(plan, langs, out, args.dry_run)
    (out / "result.json").write_text(json.dumps(r["results"], ensure_ascii=False, indent=1), encoding="utf-8")
    log.info("Done: %s", json.dumps(r["results"], ensure_ascii=False))
    return 1 if r["failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
