from __future__ import annotations
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
STUDIO = ROOT / "documentary-studio"

def load_yaml(name: str) -> dict:
    import yaml
    return yaml.safe_load((STUDIO / "config" / name).read_text(encoding="utf-8"))

TAGS = re.compile(r"\[(?:PAUSE|LONG PAUSE|WHISPER|LOW VOICE|EMPHASIS|SLOW|BUILD INTENSITY|EMOTIONAL|SILENCE)\]")

def strip_tags(t: str) -> str:
    return re.sub(r"\s+", " ", TAGS.sub("", t)).strip()

def words(t: str) -> int:
    return len(strip_tags(t).split())
