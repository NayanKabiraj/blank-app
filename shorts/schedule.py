"""Spread the day's uploads over the day instead of releasing them in one burst (owner request, 5 Dec 2026).

Six uploads in one minute look like bulk posting and compete with each other in the feed; spaced releases each get their own window. Every video is still UPLOADED
when the pipeline runs, but with YouTube's `publishAt` it goes public at its slot (the upload itself is then `private` until that moment).

    YT_SCHEDULE = waking (default) | even | off
      waking : 08:00 11:00 14:00 17:00 20:00 22:30   (Indian waking hours, about 3 hours apart)
      even   : 00:00 04:00 08:00 12:00 16:00 20:00   (every 4 hours, India + US/global)
    YT_TZ = Asia/Kolkata (the zone the slot times are in)

SAFETY (CLAUDE.md rule 6): a video uploaded as private stays private. Slots are only used when the video's privacy is `public` (the owner sets `YT_PRIVACY=public`);
with the default private uploads nothing is scheduled and this module does nothing.

    python3 -m shorts.schedule slots            # today's slot times
    python3 -m shorts.schedule next [channel]   # the next free slot (does not reserve it)
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

from . import config

PLANS = {"waking": ["08:00", "11:00", "14:00", "17:00", "20:00", "22:30"],
         "even": ["00:00", "04:00", "08:00", "12:00", "16:00", "20:00"]}
LEAD_MINUTES = 20            # YouTube needs the slot to be in the future; keep a margin for the upload itself
STATE = config.DATA_DIR / "upload_slots.json"


def mode() -> str:
    m = os.getenv("YT_SCHEDULE", "waking").strip().lower()
    return m if m in PLANS else "off"


def _tz() -> ZoneInfo:
    return ZoneInfo(os.getenv("YT_TZ", "Asia/Kolkata"))


def slot_times(day: dt.date, plan: str | None = None) -> list[dt.datetime]:
    plan = plan or mode()
    tz = _tz()
    out = []
    for hhmm in PLANS.get(plan, []):
        h, m = (int(x) for x in hhmm.split(":"))
        out.append(dt.datetime.combine(day, dt.time(h, m), tzinfo=tz))
    return out


def _load(path: Path = STATE) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return {}


def next_slot(channel: str = "main", now: dt.datetime | None = None, state: dict | None = None) -> dt.datetime | None:
    """The earliest slot that is at least LEAD_MINUTES away and not yet taken on this channel (None when scheduling is off)."""
    if mode() == "off":
        return None
    now = now or dt.datetime.now(dt.timezone.utc)
    taken = {dt.datetime.fromisoformat(x) for x in (state if state is not None else _load()).get(channel, [])}
    earliest = now + dt.timedelta(minutes=LEAD_MINUTES)
    day = earliest.astimezone(_tz()).date()
    for d in range(0, 8):
        for s in slot_times(day + dt.timedelta(days=d)):
            if s >= earliest and s.astimezone(dt.timezone.utc) not in {t.astimezone(dt.timezone.utc) for t in taken}:
                return s
    return None


def reserve(channel: str, slot: dt.datetime, path: Path = STATE, now: dt.datetime | None = None) -> None:
    """Remember a slot as used (kept in data/upload_slots.json, committed with the day's other data)."""
    now = now or dt.datetime.now(dt.timezone.utc)
    st = _load(path)
    keep = [x for x in st.get(channel, []) if dt.datetime.fromisoformat(x) > now - dt.timedelta(days=2)]
    keep.append(slot.astimezone(dt.timezone.utc).isoformat(timespec="seconds"))
    st[channel] = sorted(set(keep))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(st, indent=1) + "\n", encoding="utf-8")


def publish_at(privacy: str, channel: str = "main") -> dt.datetime | None:
    """The release slot for an upload, or None (private/unlisted uploads are never scheduled: they stay as the owner set them)."""
    if privacy != "public":
        return None
    return next_slot(channel)


def rfc3339(slot: dt.datetime) -> str:
    return slot.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else "slots"
    if cmd == "slots":
        for s in slot_times(dt.datetime.now(_tz()).date()):
            print(s.isoformat())
        return 0
    if cmd == "next":
        s = next_slot(argv[1] if len(argv) > 1 else "main")
        print(s.isoformat() if s else "scheduling is off (YT_SCHEDULE=off)")
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
