"""Loads a ComfyUI workflow (API format) and fills in prompt, size, seed and checkpoint."""
import copy
import json
from pathlib import Path


def load(path: str | Path) -> dict:
    w = json.loads(Path(path).read_text(encoding="utf-8"))
    kinds = {n.get("class_type") for n in w.values() if isinstance(n, dict)}
    for need in ("KSampler", "CLIPTextEncode", "SaveImage"):
        if need not in kinds:
            raise ValueError(f"{path} is not a usable API-format workflow: no {need} node (in ComfyUI use 'Save (API format)')")
    return w


def fill(w: dict, prompt: str, negative: str, seed: int, size, steps=None, guidance=None, checkpoint=None) -> dict:
    w = copy.deepcopy(w)
    for n in [n for n in w.values() if n["class_type"] == "KSampler"]:
        n["inputs"]["seed"] = seed
        if steps:
            n["inputs"]["steps"] = steps
        if guidance:
            n["inputs"]["cfg"] = guidance
        w[n["inputs"]["positive"][0]]["inputs"]["text"] = prompt
        w[n["inputs"]["negative"][0]]["inputs"]["text"] = negative
    for n in w.values():
        if n["class_type"] == "EmptyLatentImage":
            n["inputs"]["width"], n["inputs"]["height"] = size
        if n["class_type"] == "CheckpointLoaderSimple" and checkpoint:
            n["inputs"]["ckpt_name"] = checkpoint
    return w
