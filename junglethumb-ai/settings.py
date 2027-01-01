"""Reads config.yaml and the environment. Nothing secret lives in the code or the file."""
import copy
import logging
import os
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent


def load(path: str | Path | None = None, **over) -> dict:
    c = yaml.safe_load(Path(path or ROOT / "config.yaml").read_text(encoding="utf-8"))
    c = copy.deepcopy(c)
    if os.environ.get("COMFYUI_URL"):
        c["generation"]["comfyui_url"] = os.environ["COMFYUI_URL"]
    for k, v in over.items():                                # "generation.backend" -> c["generation"]["backend"]
        if v is None:
            continue
        *head, last = k.split(".")
        d = c
        for h in head:
            d = d[h]
        d[last] = v
    total = sum(v for k, v in c["scoring"].items() if k != "pass_score")
    if total != 100:
        raise ValueError(f"the scoring weights add up to {total}, not 100")
    return c


def at(p: str | Path) -> Path:
    """A path of the config, relative to this folder."""
    return Path(p) if Path(p).is_absolute() else (ROOT / p).resolve()


def log() -> logging.Logger:
    lg = logging.getLogger("junglethumb")
    if not lg.handlers:
        h = logging.StreamHandler()
        h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%H:%M:%S"))
        lg.addHandler(h)
        lg.setLevel(logging.INFO)
    return lg
