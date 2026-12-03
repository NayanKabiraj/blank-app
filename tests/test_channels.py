"""Upload channels (2 Dec 2026): CuriousLoop ("main") and ScaryStories ("scary") have separate sign-ins and queue entries."""
import json
from types import SimpleNamespace

import pytest
from tests.test_oauth_mobile import FakeHttp


@pytest.fixture()
def env(tmp_path, monkeypatch):
    monkeypatch.setenv("YT_CLIENT_ID", "id")
    monkeypatch.setenv("YT_CLIENT_SECRET", "secret")
    monkeypatch.setenv("YT_REFRESH_TOKEN", "main-secret-token")
    from shorts import config, pending, ytauth
    monkeypatch.setattr(config, "DATA_DIR", tmp_path / "data")
    monkeypatch.setattr(config, "YT_CLIENT_ID", "id")
    monkeypatch.setattr(config, "YT_CLIENT_SECRET", "secret")
    monkeypatch.setattr(config, "YT_REFRESH_TOKENS", {"en": "main-secret-token", "hi": "main-secret-token"})
    monkeypatch.setattr(ytauth, "PENDING", tmp_path / "data" / "oauth_pending.json")
    monkeypatch.setattr(ytauth, "STATUS", tmp_path / "data" / "oauth_status.json")
    monkeypatch.setattr(pending, "QUEUE", tmp_path / "unpublished")
    for st in pending._states.values():
        st.update(quota=False, auth=False, scope=False)
    pending._states.clear()
    pending._states["main"] = pending._state
    (tmp_path / "data").mkdir()
    return SimpleNamespace(config=config, pending=pending, ytauth=ytauth, tmp=tmp_path)


def test_scary_never_falls_back_to_the_main_token(env):
    assert env.ytauth.candidates("en", "main") == ["main-secret-token"]
    assert env.ytauth.candidates("en", "scary") == []
    env.ytauth.token_file("scary").write_bytes(env.ytauth._fernet().encrypt(b"scary-token"))
    assert env.ytauth.candidates("en", "scary") == ["scary-token"]
    assert env.ytauth.candidates("hi", "scary") == ["scary-token"]          # one token per extra channel, both languages
    assert "scary-token" not in env.ytauth.candidates("en", "main")


def test_authorization_request_names_the_channel(env):
    rec = env.ytauth.request_authorization("by hand", channel="scary")
    assert rec["channel"] == "scary"
    text = env.ytauth.banner(rec)
    assert "ScaryStories" in text and "choose the ScaryStories channel" in text
    main = env.ytauth.request_authorization("by hand", channel="main")      # a different channel replaces the pending request
    assert main["channel"] == "main" and "Channel:" not in env.ytauth.banner(main)


def test_callback_stores_the_token_for_the_requested_channel(env, monkeypatch):
    rec = env.ytauth.request_authorization("by hand", channel="scary")

    class R:
        status_code = 200
        content = b"1"

        def __init__(self, body):
            self._b = body

        def json(self):
            return self._b
    calls = []

    def fake_post(url, data=None, timeout=0):
        calls.append(data.get("grant_type"))
        if data.get("grant_type") == "authorization_code":
            return R({"scope": env.ytauth.REQUIRED_SCOPE, "refresh_token": "new-scary"})
        return R({"access_token": "x"})
    monkeypatch.setattr(env.ytauth.requests, "post", fake_post)
    ok, msg = env.ytauth.complete("code", rec["state"])
    assert ok, msg
    assert env.ytauth.token_file("scary").exists() and not env.ytauth.token_file("en").exists()
    assert env.ytauth.load_saved_token("en", "scary") == "new-scary"


def test_same_day_videos_never_overwrite_each_other_in_the_queue(env, tmp_path):
    v = tmp_path / "v.mp4"
    v.write_bytes(b"x" * 100)
    mk = lambda title: SimpleNamespace(title=title, description="d" * 90, tags=["a"])
    a = env.pending.enqueue(v, mk("First"), "en", True, None, None, "t", "2026-12-02", "err")
    b = env.pending.enqueue(v, mk("Second"), "en", True, None, None, "t", "2026-12-02", "err")
    again = env.pending.enqueue(v, mk("Second"), "en", True, None, None, "t", "2026-12-02", "err")     # a re-run replaces its own entry
    assert a != b and b == again
    assert sorted(p.name for p in env.pending.pending()) == ["2026-12-02_short_en", "2026-12-02_short_en-2"]
    s = env.pending.enqueue(v, mk("Story"), "en", True, None, None, "t", "2026-12-02", "err", channel="scary")
    meta = json.loads((s / "meta.json").read_text(encoding="utf-8"))
    assert meta["channel"] == "scary" and s.name.endswith("_scary")


def test_a_blocked_channel_does_not_stop_the_other(env, monkeypatch):
    v = env.tmp / "v.mp4"
    v.write_bytes(b"x" * 100)
    mk = lambda title: SimpleNamespace(title=title, description="d" * 90, tags=["a"])
    env.pending.enqueue(v, mk("Main one"), "en", True, None, None, "t", "2026-12-03", "err")
    env.pending.enqueue(v, mk("Scary one"), "en", True, None, None, "t", "2026-12-03", "err", channel="scary")
    seen = []

    def fake_upload(video, script, lang, **kw):
        seen.append((script.title, kw.get("channel")))
        if kw.get("channel") == "main":
            raise FakeHttp(400, "uploadLimitExceeded")
        return "VID"
    monkeypatch.setattr("shorts.upload.upload", fake_upload)
    monkeypatch.setattr("shorts.upload.can_upload", lambda lang: True)
    r = env.pending.flush()
    assert ("Scary one", "scary") in seen and r["quota"] is True
    assert [e["video_id"] for e in r["uploaded"]] == ["VID"] and r["left"] == 1
