import datetime as dt

from research import performance_analysis as pa, thumbnail_downloader as td, youtube_search as ys

NOW = dt.datetime(2027, 1, 1, tzinfo=dt.timezone.utc)


def hit(i, title="leopard night", **k):
    return {"id": f"v{i}", "title": title, "channel": "c", "view_count": 100 * (i + 1), **k}


def test_queries_are_unique_and_limited():
    q = ys.queries("Leopard!", "leopard", "Rudraprayag, India", 5)
    assert len(q) == len(set(q)) == 5 and "Rudraprayag leopard" in q


def test_public_search_needs_no_key_and_is_cached(cfg, db, monkeypatch):
    for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"):
        monkeypatch.delenv(k, raising=False)
    calls = []
    find = lambda q, n: calls.append(q) or [hit(1), hit(2), hit(3, "cooking rice")]
    v, note = ys.search("Night leopard", "leopard", "", cfg, db, find)
    assert note["source"] == "public" and [x["video_id"] for x in v] == ["v2", "v1"]       # the unrelated video is gone
    n = len(calls)
    ys.search("Night leopard", "leopard", "", cfg, db, find)
    assert len(calls) == n


class Api:
    def __init__(self, fail=False):
        self.fail = fail

    def videos(self):
        return self

    channels = videos

    def list(self, part, id):
        self.part, self.ids = part, id.split(",")
        return self

    def execute(self):
        if self.fail:
            raise RuntimeError("quota")
        if "snippet" in self.part:
            return {"items": [{"id": i, "snippet": {"title": "leopard", "channelTitle": "c", "channelId": "ch", "publishedAt": "2026-12-22T00:00:00Z", "thumbnails": {}}, "statistics": {"viewCount": "1000", "likeCount": "50"}} for i in self.ids]}
        return {"items": [{"id": "ch", "statistics": {"subscriberCount": "500"}}]}


def test_existing_youtube_api_fills_the_numbers(cfg):
    v, note = ys.search("leopard", "leopard", "", cfg, None, lambda q, n: [hit(1)], Api())
    pa.measure(v, NOW)
    assert note["source"] == "youtube_api" and v[0]["views_per_day"] == 100 and v[0]["views_per_sub"] == 2 and v[0]["engagement"] == .05 and v[0]["comments"] is None


def test_api_failure_falls_back_to_public_numbers(cfg):
    v, note = ys.search("leopard", "leopard", "", cfg, None, lambda q, n: [hit(1)], Api(fail=True))
    assert v and note["source"] == "public" and "quota" in note["errors"][-1]


def test_search_without_network_reports_it(cfg):
    def down(q, n):
        raise OSError("no network")
    v, note = ys.search("leopard", "leopard", "", cfg, None, down)
    assert v == [] and note["source"] == "none" and note["errors"]


def test_missing_numbers_stay_missing():
    v = pa.measure([{"views": None}, {"views": 5}], NOW)
    assert v[0]["views_per_day"] is None and v[1]["engagement"] is None


def test_download_checks_that_it_is_a_picture(tmp_path):
    class R:
        def __init__(self, b):
            self.status_code, self.content = 200, b

    class S:
        def get(self, u, timeout):
            return R(b"\xff\xd8\xff" + b"0" * 3000) if "good" in u else R(b"<html>" + b"0" * 3000)
    v = [{"video_id": "good", "thumbnail_url": "x/good.jpg"}, {"video_id": "bad", "thumbnail_url": "x/bad.jpg"}]
    assert td.download(v, tmp_path, S()) == 1 and v[1]["thumb_path"] is None
