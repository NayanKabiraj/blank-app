import time

import pytest


@pytest.fixture
def web(tmp_path, monkeypatch, cfg):
    from fastapi.testclient import TestClient
    import settings
    from app import routes
    from app.api import app
    monkeypatch.setattr(routes.settings, "load", lambda *a, **k: {**cfg, "language": k.get("language") or "en"})
    return TestClient(app)


def test_project_from_form_to_zip(web, script):
    assert "JungleThumb" in web.get("/").text and "leopard" in web.get("/api/options").json()["animals"]
    r = web.post("/api/projects", data={"title": "T", "animal": "leopard", "dry": "true"}, files={"file": ("a.md", script.encode())})
    pid = r.json()["id"]
    for _ in range(100):
        p = web.get(f"/api/projects/{pid}").json()
        if p["status"] not in ("running", "waiting"):
            break
        time.sleep(.2)
    assert p["status"] == "done" and len(p["thumbnails"]) == 5 and p["progress"] == 1
    assert web.get(f"/api/projects/{pid}/file/thumbnails.zip").content[:2] == b"PK"
    assert web.get(f"/api/projects/{pid}/file/report.html").status_code == 200
    assert web.get(f"/api/projects/{pid}/file/..%2F..%2Ft.sqlite").status_code == 404
    assert web.get("/api/projects").json()[0]["title"] == "T"


def test_clear_messages(web):
    assert "narration" in web.post("/api/projects", data={"title": "T"}).json()["detail"]
    assert web.post("/api/projects", data={"title": "T", "script": "a leopard", "frames": "/nowhere"}).status_code == 400
    assert web.get("/api/projects/999").status_code == 404
