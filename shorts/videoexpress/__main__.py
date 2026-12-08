"""python -m shorts.videoexpress validate job.json | run job.json [--storage-state state.json]"""
from __future__ import annotations

import argparse
import logging
import os
import sys

from . import plan


def main() -> int:
    ap = argparse.ArgumentParser(prog="shorts.videoexpress")
    ap.add_argument("cmd", choices=("validate", "run"))
    ap.add_argument("job")
    ap.add_argument("--storage-state", default=os.environ.get("VIDEOEXPRESS_STORAGE_STATE", ""))
    ap.add_argument("--headed", action="store_true")
    a = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    job = plan.load(a.job)
    problems = plan.validate(job)
    print(plan.summary(job))
    for p in problems:
        print("PROBLEM:", p)
    if problems:
        return 2
    if a.cmd == "validate":
        print("JOB OK")
        return 0
    have_state = bool(a.storage_state) and os.path.exists(a.storage_state)
    have_login = bool(os.environ.get("USERVE")) and bool(os.environ.get("PASSVE"))
    if not have_state and not have_login:
        print("No way to sign in: set the repository secrets USERVE and PASSVE (or VIDEOEXPRESS_STORAGE_STATE), see shorts/videoexpress/README.md. Nothing was run.")
        return 3
    from . import runner
    try:
        out = runner.run(job, a.storage_state, headless=not a.headed)
    except runner.Blocked as e:
        print("BLOCKED (needs the owner):", e)
        return 4
    except runner.StepError as e:
        print("STEP FAILED:", e)
        return 5
    print("EXPORTED:", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
