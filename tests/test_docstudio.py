"""Tests for the documentary studio (86 skills, scripts)."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SC = ROOT / "documentary-studio" / "automation" / "scripts"
sys.path.insert(0, str(SC))

import skills_data  # noqa: E402
import estimate_runtime  # noqa: E402
import validate_skills  # noqa: E402


def test_86_specialists_and_orchestrator():
    assert len(skills_data.SKILLS) == 86
    assert (ROOT / ".claude" / "skills" / "documentary-studio" / "SKILL.md").exists()


def test_all_skills_valid():
    assert validate_skills.main() == 0


def test_skills_up_to_date():
    r = subprocess.run([sys.executable, str(SC / "generate_skills.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout


def test_runtime_estimator_uses_word_counts():
    r = estimate_runtime.estimate(["एक दो तीन चार पाँच छह सात आठ नौ दस"] * 3, 60, {"[PAUSE]": 0.5}, 11)
    assert r["words"] == 30 and r["seconds"] == 30.0
    r2 = estimate_runtime.estimate(["[PAUSE] एक दो"], 60, {"[PAUSE]": 0.5}, 11)
    assert r2["words"] == 2 and r2["seconds"] == 2.5


def test_new_project_creates_gated_structure(monkeypatch):
    import new_project, common
    tmp = Path(tempfile.mkdtemp())
    monkeypatch.setattr(new_project, "STUDIO", ROOT / "documentary-studio")
    d = new_project.create("world-history", "pytest-sample-tmp", 15, "hi")
    try:
        ap = json.loads((d / "approval.json").read_text())
        assert ap["publishing"] is None and ap["paid_generation"] is None
        assert (d / "manifest.json").exists() and json.loads((d / "manifest.json").read_text())["word_budget"] == 15 * 125
    finally:
        import shutil
        shutil.rmtree(d)


def test_runtime_estimator_character_model():
    # measured model: non-space characters / cps + pad, pause tags ignored (the TTS reads the clean text)
    r = estimate_runtime.estimate(["अब स [PAUSE] क ख"], 125, {"[PAUSE]": 5}, 11, cps=2.0, pad=0.5)
    assert r["seconds"] == 3.0  # 5 non-space characters / 2 + 0.5
