"""Thumbnail for a claymation video: a clay frame (1080x1920 upscaled) under the channel's terracotta headline band. Same band as Paper UI."""
from __future__ import annotations

from pathlib import Path

from ..paperui import thumbnail as paper_thumb


def for_script(script, frame: Path, out_jpg: Path, short: bool = True) -> Path:
    return paper_thumb.for_script(script, frame, out_jpg, short=short)
