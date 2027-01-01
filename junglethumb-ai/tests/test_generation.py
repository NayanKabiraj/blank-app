import json

import cv2
import numpy as np
import pytest
import requests

from generation import model_manager as mm, workflow_manager as wm
from generation.comfy_client import Comfy, ComfyError
from generation.image_generator import CannotRun, ComfyBackend, backend
from settings import at


class R:
    def __init__(self, j=None, content=b"", code=200):
        self.j, self.content, self.status_code, self.text = j, content, code, json.dumps(j)

    def json(self):
        return self.j

    def raise_for_status(self):
        pass


class Server:
    """A pretended ComfyUI. It proves that the client speaks the right language, not that a picture model ran."""
    def __init__(self, mode="ok"):
        self.mode, self.sent, self.polls = mode, [], 0

    def get(self, u, params=None, timeout=0):
        if "system_stats" in u:
            return R({})
        if "object_info" in u:
            return R({"CheckpointLoaderSimple": {"input": {"required": {"ckpt_name": [["sd_xl_base_1.0.safetensors"]]}}}})
        if "/view" in u:
            return R(content=cv2.imencode(".png", np.full((64, 64, 3), 90, np.uint8))[1].tobytes())
        self.polls += 1
        if self.polls < 2 or self.mode == "slow":
            return R({})
        if self.mode == "error":
            return R({"p": {"status": {"status_str": "error", "messages": ["out of memory"]}}})
        return R({"p": {"outputs": {"9": {"images": [{"filename": "a.png", "subfolder": "", "type": "output"}]}}}})

    def post(self, u, json=None, timeout=0):
        if self.mode == "flaky" and not self.sent:
            self.sent.append(None)
            raise requests.ConnectionError("gone")
        self.sent.append(json)
        return R({"prompt_id": "p"}) if self.mode != "refuse" else R({"error": "bad node"}, code=400)


def test_workflow_is_filled():
    w = wm.fill(wm.load(at("workflows/sdxl_api.json")), "a leopard", "text", 42, [1344, 768], 20, 5, "x.safetensors")
    assert w["6"]["inputs"]["text"] == "a leopard" and w["7"]["inputs"]["text"] == "text" and w["3"]["inputs"]["seed"] == 42 and w["4"]["inputs"]["ckpt_name"] == "x.safetensors"


def test_wrong_workflow_is_refused(tmp_path):
    f = tmp_path / "w.json"
    f.write_text('{"1": {"class_type": "Note", "inputs": {}}}')
    with pytest.raises(ValueError):
        wm.load(f)


@pytest.mark.parametrize("mode", ["ok", "flaky"])
def test_client_gets_the_picture(cfg, mode):
    s = Server(mode)
    c = Comfy("http://x", 5, session=s, sleep=lambda t: None)
    im, note = ComfyBackend(cfg, c).make({"prompt": "p", "negative": "n"}, 0, 7, [])
    assert im.shape == (64, 64, 3) and "seed 7" in note


@pytest.mark.parametrize("mode,word", [("error", "out of memory"), ("refuse", "refused"), ("slow", "stopped")])
def test_client_explains_failures(mode, word):
    with pytest.raises(ComfyError, match=word):
        Comfy("http://x", .05, session=Server(mode), sleep=lambda t: None).run({})


def test_missing_checkpoint_is_named(cfg):
    cfg["generation"]["checkpoint"] = "other.safetensors"
    with pytest.raises(ComfyError, match="other.safetensors"):
        ComfyBackend(cfg, Comfy("http://x", session=Server()))


def test_no_server_says_what_to_do(cfg):
    cfg["generation"].update(backend="comfyui", comfyui_url="http://127.0.0.1:9")
    with pytest.raises(CannotRun, match="Start it"):
        backend(cfg)


def test_hardware_verdicts():
    h = lambda **k: {"gpu": None, "vram_gb": 0, "ram_gb": 16, **k}
    assert mm.verdict("sd_xl_base", h(ram_gb=8))[0] is False
    assert mm.verdict("dreamshaper-8", h())[0] is True
    ok, why = mm.verdict("sd_xl_base", h(gpu="RTX", vram_gb=3))
    assert not ok and "1.5" in why
    assert "low-memory" in mm.verdict("sd_xl_base", h(gpu="RTX", vram_gb=6))[1]
