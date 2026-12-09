"""shorts.cleanup --outputs removes only untracked render leftovers."""
import subprocess

from shorts import cleanup, config


def test_outputs_lists_only_untracked_leftovers(tmp_path, monkeypatch):
    root = tmp_path
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    (root / "videos" / "2026-12-07").mkdir(parents=True)
    tracked = root / "videos" / "2026-12-07" / "claymation_en.mp4"
    tracked.write_bytes(b"x")
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    subprocess.run(["git", "-c", "user.email=a@b.c", "-c", "user.name=t", "commit", "-q", "-m", "x"], cwd=root, check=True)
    (root / "videos" / "2026-12-07" / "storybook_en.mp4").write_bytes(b"y")       # untracked dry-run copy
    (root / "output_videoexpress").mkdir()
    (root / "output_videoexpress" / "a.png").write_bytes(b"z")
    (root / "pkg" / "__pycache__").mkdir(parents=True)
    monkeypatch.setattr(config, "ROOT", root)
    names = sorted(str(p.relative_to(root)) for p in cleanup.outputs())
    assert "videos/2026-12-07/storybook_en.mp4" in names
    assert "output_videoexpress" in names
    assert "pkg/__pycache__" in names
    assert "videos/2026-12-07/claymation_en.mp4" not in names               # tracked: never touched
