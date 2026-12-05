"""Daily viral-Shorts research (5 Dec 2026): rows, digest, brief text and the plan warning. The network part (fetch) runs in the workflow, not here."""
import datetime as dt
import json

from shorts import viral

NOW = dt.datetime(2026, 12, 5, 12, 0, tzinfo=dt.timezone.utc)


def _v(i, title, views, sec, hours_ago, ch="c1"):
    pub = (NOW - dt.timedelta(hours=hours_ago)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"id": f"v{i}", "snippet": {"title": title, "channelTitle": "Ch", "channelId": ch, "publishedAt": pub, "tags": ["a"]},
            "statistics": {"viewCount": str(views)}, "contentDetails": {"duration": f"PT{sec}S"}}


def test_rows_keep_recent_shorts_only_and_rank_by_velocity():
    vids = [_v(1, "Why you jump asleep?", 100000, 30, 10), _v(2, "Old video", 900000, 30, 24 * 20), _v(3, "Long one", 500000, 600, 5), _v(4, "Why do dogs follow you?", 20000, 45, 40)]
    rows = viral.build_rows(vids, {"c1": 500}, NOW, "en")
    assert [r["id"] for r in rows] == ["v1", "v4"]
    assert rows[0]["vph"] == 10000.0 and rows[0]["ratio"] == 100.0


def test_digest_and_summary_text(tmp_path):
    rows = viral.build_rows([_v(i, f"Why does thing {i} happen?", 1000 * (i + 1), 30 + i, 10 + i) for i in range(6)], {"c1": 100}, NOW, "en")
    d = viral.digest(rows)
    en = d["langs"]["en"]
    assert d["available"] and en["share_questions"] == 1.0 and en["leaders"][0]["views"] == 6000 and en["top_openers"] == ["why"]
    f = tmp_path / "latest.json"
    f.write_text(json.dumps({"generated": NOW.isoformat(), "digest": d}), encoding="utf-8")
    text = viral.summary(f)
    assert "Viral Shorts (last 7 days" in text and "EN: median" in text and "Why does thing 5 happen?" in text
    assert viral.digest([]) == {"available": False, "reason": "no recent Shorts returned"}


def test_summary_without_data_says_not_available(tmp_path):
    assert "NOT AVAILABLE" in viral.summary(tmp_path / "missing.json")


def test_plan_warning_only_when_digest_is_fresh(tmp_path, monkeypatch):
    from types import SimpleNamespace
    f = tmp_path / "latest.json"
    monkeypatch.setattr(viral, "OUT", f)
    plan = SimpleNamespace(research_summary="Candidates: x")
    assert viral.plan_problems(plan) == []                                    # no data yet: nothing to ask for
    f.write_text(json.dumps({"generated": dt.datetime.now(dt.timezone.utc).isoformat(), "digest": {"available": True}}), encoding="utf-8")
    assert any("Viral:" in p for p in viral.plan_problems(plan))
    assert viral.plan_problems(SimpleNamespace(research_summary="Viral: question title, 38 s")) == []
