"""Format experiments (owner request, 28 Nov 2026): the curiosity-first Short test. Prints today's slot and the count so far for the morning brief.

    python3 -m shorts.experiments            # status line
"""
from __future__ import annotations

import datetime as dt
import json

from . import config

TARGET = 6
FILE = "strategy/experiments/curiosity-test.md"


def done() -> list[dict]:
    try:
        hist = json.loads(config.HISTORY_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return [h for h in hist if h.get("format_test") == "curiosity"]


def brief_line(today: dt.date | None = None) -> str:
    today = today or dt.date.today()
    n = len(done())
    if n >= TARGET:
        return (f"CURIOSITY TEST: {n}/{TARGET} test Shorts made - no more test videos; when each is >= 48 h old, read their viewed % and views/day against the control "
                f"Shorts and apply the decision rule in {FILE}.")
    slot = 1 if today.day % 2 else 2
    return (f"CURIOSITY TEST ({n}/{TARGET} done): today slot {slot} is the test arm - set \"format_test\": \"curiosity\" in that plan (25-40 s, scene 1 = the most interesting fact or "
            f"question, NO intro scene, a visible change in the first 2 s with art from frame 0, 60-85 EN words); the other Shorts stay control. Rules: {FILE}.")


if __name__ == "__main__":
    print(brief_line())
