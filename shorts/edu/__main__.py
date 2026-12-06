from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

from . import catalog, check as chk, ledger, planner


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m shorts.edu")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--date", default=dt.date.today().isoformat())
    p.add_argument("--slots", type=int, default=5)
    p.add_argument("--trend-domains", default="")
    p.add_argument("--series", default="", help="domains allowed again on consecutive days (a multi-part series)")
    p.add_argument("--json", action="store_true")
    c = sub.add_parser("check")
    c.add_argument("plan")
    r = sub.add_parser("record")
    r.add_argument("plan")
    r.add_argument("--video-id", default="")
    sub.add_parser("report")
    sub.add_parser("domains")
    sub.add_parser("formats")
    sub.add_parser("levels")
    a = ap.parse_args(argv)
    if a.cmd == "plan":
        try:
            hist = json.loads((planner.LEDGER.parents[1] / "history.json").read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            hist = []
        slots = planner.plan_day(a.date, a.slots, history=hist, trend_domains=[x for x in a.trend_domains.split(",") if x], series=[x for x in a.series.split(",") if x])
        print(json.dumps(slots, ensure_ascii=False, indent=1) if a.json else planner.render(slots, a.date))
    elif a.cmd == "check":
        plan = json.loads(Path(a.plan).read_text(encoding="utf-8"))
        err, warn = chk.check(plan)
        for e in err:
            print("ERROR:", e)
        for w in warn:
            print("warn:", w)
        ready, why = chk.publish_ready(plan)
        print("EDU CHECK:", "FAILED" if err else "OK", f"({len(err)} errors, {len(warn)} warnings)" + ("; REVIEW-GATED" if chk.review_gated(plan) else ""))
        print("PUBLISH-READY:", "yes" if ready else "NO - " + "; ".join(why))
        return 1 if err else 0
    elif a.cmd == "record":
        plan = json.loads(Path(a.plan).read_text(encoding="utf-8"))
        err, _ = chk.check(plan)
        if err:
            print("not recorded: the edu check fails (run `check`)")
            return 1
        e = ledger.record(plan, {"en": a.video_id} if a.video_id else None)
        print("recorded:", e["domain"], e["format"], e["level"], e["topic"])
    elif a.cmd == "report":
        print(ledger.report())
    elif a.cmd == "domains":
        for d in catalog.DOMAINS.values():
            print(f"{d['id']:<16} {d['name']}  [{d['sensitivity']}]  -> {d['family']}")
    elif a.cmd == "formats":
        for f in catalog.FORMATS.values():
            print(f"{f['id']:<18} {f['name']}  {f['seconds'][0]}-{f['seconds'][1]}s  suits: {f['suits'] if f['suits'] == 'any' else ', '.join(f['suits'])}")
    elif a.cmd == "levels":
        for k, v in catalog.LEVELS.items():
            print(f"{k:<13} {v['audience']}: <= {v['max_words_per_sentence']} words/sentence; jargon: {v['jargon']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
