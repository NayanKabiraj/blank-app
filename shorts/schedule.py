"""Spread the day's uploads over the day instead of releasing them in one burst (owner request, 5 Dec 2026).

Six uploads in one minute look like bulk posting and compete with each other in the feed; spaced releases each get their own window. Every video is still UPLOADED
when the pipeline runs, but with YouTube's `publishAt` it goes public at its slot (the upload itself is then `private` until that moment).

    YT_SCHEDULE = waking (default) | even | off
      waking : 08:00 11:00 14:00 17:00 20:00 22:30   (Indian waking hours, about 3 hours apart)
      even   : 00:00 04:00 08:00 12:00 16:00 20:00   (every 4 hours, India + US/global)
    YT_TZ = Asia/Kolkata (the zone the slot times are in)

SAFETY (CLAUDE.md rule 6): a video uploaded as private stays private. Slots are only used when the video's privacy is `public` (the owner sets `YT_PRIVACY=public`);
with the default private uploads nothing is scheduled and this module does nothing.

    python3 -m shorts.schedule slots [channel] [long]   # today's slot times (storybook, account2 have their own plans, see CHANNEL_PLANS)
    python3 -m shorts.schedule next [channel] [long]    # the next free slot (does not reserve it)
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
# Owner request, 14 Dec 2026: "schedule the timing by doing research about which timings are more favourable where the highest viewers are scrolling Shorts".
# Per-channel slots (IST) for the two channels that are posted to from 15 Dec 2026 (CLAUDE.md rule 50), chosen in strategy/posting-times.md: Shorts go out
# 1-2 hours BEFORE the evening peak (8-11 pm) or the afternoon window (1-4 pm) so YouTube has indexed them when viewers arrive; a long documentary goes in the
# evening prime. Other channels keep the YT_SCHEDULE plan. These are hypotheses from blog-level sources and a small own sample, reviewed on 28 Dec 2026.
CHANNEL_PLANS = {
    "storybook": {"short": ["12:30", "19:30"], "long": ["21:00"]},     # StorySutra: Hindi hacks at midday, the bedtime story before 8 pm, documentaries at 9 pm
    "account2": {"short": ["13:00", "18:30"], "long": ["21:00"]},      # Rupkothar Rannaghor: hack Short after lunch, recipe Short before dinner prep, documentaries at 9 pm
    "main": {"long": ["21:00"]},          # CuriousLoop: a Hindi history documentary every second day at 9 pm (owner, 20 Dec 2026)
}
LEAD_MINUTES = 20            # YouTube needs the slot to be in the future; keep a margin for the upload itself
STATE = config.DATA_DIR / "upload_slots.json"


def mode() -> str:
    m = os.getenv("YT_SCHEDULE", "waking").strip().lower()
    return m if m in PLANS else "off"


def _tz() -> ZoneInfo:
    return ZoneInfo(os.getenv("YT_TZ", "Asia/Kolkata"))


def _hhmm(plan: str | None, channel: str | None, short: bool) -> list[str]:
    if plan is None and channel in CHANNEL_PLANS and mode() != "off" and ("short" if short else "long") in CHANNEL_PLANS[channel]:
        return CHANNEL_PLANS[channel]["short" if short else "long"]
    return PLANS.get(plan or mode(), [])


def slot_times(day: dt.date, plan: str | None = None, channel: str | None = None, short: bool = True) -> list[dt.datetime]:
    tz = _tz()
    out = []
    for hhmm in _hhmm(plan, channel, short):
        h, m = (int(x) for x in hhmm.split(":"))
        out.append(dt.datetime.combine(day, dt.time(h, m), tzinfo=tz))
    return out


def _load(path: Path = STATE) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return {}


def next_slot(channel: str = "main", now: dt.datetime | None = None, state: dict | None = None, short: bool = True) -> dt.datetime | None:
    """The earliest slot that is at least LEAD_MINUTES away and not yet taken on this channel (None when scheduling is off)."""
    if mode() == "off":
        return None
    now = now or dt.datetime.now(dt.timezone.utc)
    taken = {dt.datetime.fromisoformat(x) for x in (state if state is not None else _load()).get(channel, [])}
    earliest = now + dt.timedelta(minutes=LEAD_MINUTES)
    day = earliest.astimezone(_tz()).date()
    for d in range(0, 8):
        for s in slot_times(day + dt.timedelta(days=d), channel=channel, short=short):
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


def publish_at(privacy: str, channel: str = "main", short: bool = True) -> dt.datetime | None:
    """The release slot for an upload, or None (private/unlisted uploads are never scheduled: they stay as the owner set them)."""
    if privacy != "public":
        return None
    return next_slot(channel, short=short)


def rfc3339(slot: dt.datetime) -> str:
    return slot.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else "slots"
    if cmd == "slots":                          # slots [channel] [long]
        ch = argv[1] if len(argv) > 1 else None
        for s in slot_times(dt.datetime.now(_tz()).date(), channel=ch, short=not (len(argv) > 2 and argv[2] == "long")):
            print(s.isoformat())
        return 0
    if cmd == "next":                           # next [channel] [long]
        s = next_slot(argv[1] if len(argv) > 1 else "main", short=not (len(argv) > 2 and argv[2] == "long"))
        print(s.isoformat() if s else "scheduling is off (YT_SCHEDULE=off)")
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
