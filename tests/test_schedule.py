"""Upload spacing (5 Dec 2026): slots only for public uploads, the next free slot, nothing scheduled when private or off."""
import datetime as dt
from zoneinfo import ZoneInfo

from shorts import schedule

IST = ZoneInfo("Asia/Kolkata")


def _at(h, m=0):
    return dt.datetime(2026, 12, 6, h, m, tzinfo=IST).astimezone(dt.timezone.utc)


def test_private_and_unlisted_are_never_scheduled(monkeypatch):
    monkeypatch.setenv("YT_SCHEDULE", "waking")
    assert schedule.publish_at("private") is None and schedule.publish_at("unlisted") is None


def test_off_means_no_slot(monkeypatch):
    monkeypatch.setenv("YT_SCHEDULE", "off")
    assert schedule.next_slot("main", _at(7)) is None


def test_waking_slots_are_taken_in_order(monkeypatch):
    monkeypatch.setenv("YT_SCHEDULE", "waking")
    st, got = {}, []
    for _ in range(7):
        s = schedule.next_slot("main", _at(7), st)
        got.append(s.astimezone(IST).strftime("%d %H:%M"))
        st.setdefault("main", []).append(s.astimezone(dt.timezone.utc).isoformat())
    assert got == ["06 08:00", "06 11:00", "06 14:00", "06 17:00", "06 20:00", "06 22:30", "07 08:00"]


def test_even_plan_and_lead_time(monkeypatch):
    monkeypatch.setenv("YT_SCHEDULE", "even")
    s = schedule.next_slot("main", _at(7, 50), {})       # 08:00 is only 10 minutes away: too close, take 12:00
    assert s.astimezone(IST).strftime("%H:%M") == "12:00"


def test_channels_are_independent_and_reserve_persists(monkeypatch, tmp_path):
    monkeypatch.setenv("YT_SCHEDULE", "waking")
    f = tmp_path / "slots.json"
    slot = schedule.next_slot("main", _at(7), {})
    schedule.reserve("main", slot, f, now=_at(7))
    st = schedule._load(f)
    assert schedule.next_slot("main", _at(7), st).astimezone(IST).strftime("%H:%M") == "11:00"
    assert schedule.next_slot("scary", _at(7), st).astimezone(IST).strftime("%H:%M") == "08:00"
    assert schedule.rfc3339(slot).endswith("Z")


def test_storysutra_and_rupkothar_have_their_own_peak_slots(monkeypatch):
    monkeypatch.setenv("YT_SCHEDULE", "waking")
    def seq(channel, short, n):
        st, got = {}, []
        for _ in range(n):
            s = schedule.next_slot(channel, _at(7), st, short=short)
            got.append(s.astimezone(IST).strftime("%d %H:%M"))
            st.setdefault(channel, []).append(s.astimezone(dt.timezone.utc).isoformat())
        return got
    assert seq("storybook", True, 3) == ["06 12:30", "06 19:30", "07 12:30"]
    assert seq("account2", True, 3) == ["06 13:00", "06 18:30", "07 13:00"]
    assert seq("storybook", False, 2) == ["06 21:00", "07 21:00"]      # a long documentary goes in the evening prime
    assert seq("account2", False, 1) == ["06 21:00"]
    assert seq("main", True, 1) == ["06 08:00"]                          # other channels keep the YT_SCHEDULE plan


def test_peak_slots_respect_private_and_off(monkeypatch):
    monkeypatch.setenv("YT_SCHEDULE", "off")
    assert schedule.next_slot("storybook", _at(7)) is None
    monkeypatch.setenv("YT_SCHEDULE", "waking")
    assert schedule.publish_at("private", "storybook") is None


def test_echoes_of_time_films_go_at_18_30_and_21_00_and_its_shorts_keep_the_default_plan():
    assert [t.strftime("%H:%M") for t in schedule.slot_times(dt.date(2026, 12, 21), channel="main", short=False)] == ["18:30", "21:00"]
    assert [t.strftime("%H:%M") for t in schedule.slot_times(dt.date(2026, 12, 21), channel="main", short=True)][0] == "08:00"
