"""Where the five pictures come from. Every backend answers make(concept, attempt, seed, avoid) with a BGR picture and a note about its origin.

frames     stills of the film's own clips, the best match for each idea is found with OpenCLIP and YOLO (truest to the film)
comfyui    a local ComfyUI server
diffusers  an open model on this computer, also on a CPU
dry-run    grey test cards, marked as such; never counted as generated pictures
"""
import gc
import hashlib
import json
import subprocess
from pathlib import Path

import cv2
import numpy as np

from analysis.animal_detection import look
from analysis.clip_analysis import feelings
from analysis.color_analysis import colours, read
from generation import workflow_manager as wm
from generation.comfy_client import Comfy
from generation.model_manager import hardware, verdict
from settings import at, log


class CannotRun(RuntimeError):
    pass


class DryRun:
    name = "dry-run"

    def make(self, c, attempt, seed, avoid):
        r = np.random.default_rng(seed + c["concept"] * 97)
        im = np.full((720, 1280, 3), 40 + 12 * c["concept"], np.uint8)
        for _ in range(6):
            cv2.circle(im, (int(r.integers(80, 1200)), int(r.integers(80, 640))), int(r.integers(40, 200)), [int(v) for v in r.integers(30, 200, 3)], -1)
        cv2.putText(im, f"TEST CARD {c['concept']}", (420, 690), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        return cv2.GaussianBlur(im, (0, 0), 3), "test card, not a generated picture"


class ComfyBackend:
    name = "comfyui"

    def __init__(self, cfg, client=None):
        g = self.g = cfg["generation"]
        self.c = client or Comfy(g["comfyui_url"], g["timeout_s"])
        if not self.c.alive():
            raise CannotRun(f"ComfyUI does not answer at {g['comfyui_url']}. Start it (python main.py in the ComfyUI folder), or set generation.backend to diffusers or frames.")
        self.c.check(g["checkpoint"])
        self.w = wm.load(at(g["workflow"]))

    def make(self, c, attempt, seed, avoid):
        xl = "xl" in self.g["checkpoint"].lower()
        size = self.g["size"] or ([1344, 768] if xl else [768, 432])
        b = self.c.run(wm.fill(self.w, c["prompt"], c["negative"], seed, size, checkpoint=self.g["checkpoint"]))
        return cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR), f"ComfyUI, {self.g['checkpoint']}, seed {seed}"


STYLE = {"poster": "cinematic wildlife film still, dramatic light, highly detailed, photo",
         "investigation": "raw wildlife documentary photograph, telephoto lens, low light, mist, muted natural colours, film grain, candid, realistic"}
BIG, SMALL = "SG161222/RealVisXL_V5.0_Lightning", "Lykon/dreamshaper-8-lcm"


def pick_model(name: str, h: dict) -> str:
    """auto = the better open model (SDXL family, 7 GB) when this computer can hold it, else the small one (2 GB)."""
    if name != "auto":
        return name
    room = h["vram_gb"] >= 8 if h["gpu"] else (h["ram_gb"] or 0) >= 14
    return BIG if room else SMALL


class DiffusersBackend:
    name = "diffusers"

    def __init__(self, cfg):
        import torch
        from diffusers import AutoPipelineForText2Image, EulerDiscreteScheduler, LCMScheduler
        g, h = cfg["generation"], hardware()
        m = self.model = pick_model(g["diffusers_model"], h)
        ok, why = verdict("sd1" if m == SMALL else m, h) if m != BIG or h["gpu"] else (True, f"no graphics card was found: {m} runs on the CPU, about two minutes per picture")
        log().info(why)
        if not ok:
            raise CannotRun(why)
        xl, cuda = "xl" in m.lower(), bool(h["gpu"])
        self.torch, self.cuda, self.xl = torch, cuda, xl
        # half precision halves the memory; on a processor only bfloat16 is exact enough, and for the small model full precision is as fast
        kind = torch.float16 if cuda else torch.bfloat16 if xl else torch.float32
        kw = {"torch_dtype": kind} | ({} if xl else {"safety_checker": None, "requires_safety_checker": False})
        try:
            self.p = AutoPipelineForText2Image.from_pretrained(m, variant="fp16", use_safetensors=True, **kw)
        except (OSError, ValueError):
            self.p = AutoPipelineForText2Image.from_pretrained(m, **kw)
        low = m.lower()
        if "lcm" in low:
            self.p.scheduler = LCMScheduler.from_config(self.p.scheduler.config)
        elif "lightning" in low:
            self.p.scheduler = EulerDiscreteScheduler.from_config(self.p.scheduler.config, timestep_spacing="trailing")
        fast = "lcm" in low or "lightning" in low or "turbo" in low
        self.steps, self.guide = g["steps"] or (7 if "lcm" in low else 6 if fast else 28), g["guidance"] or (1.5 if fast else 6.5)
        self.size = g["size"] or ([1152, 648] if xl else [768, 432])
        self.p.set_progress_bar_config(disable=True)
        if cuda and h["vram_gb"] < g["low_vram_gb"]:
            self.p.enable_attention_slicing()
            self.p.enable_model_cpu_offload()
        elif cuda:
            self.p.to("cuda")

    def make(self, c, attempt, seed, avoid):
        w, h = (v - v % 8 for v in self.size)
        # the text model reads about 75 tokens: the idea comes first, the look last
        prompt = f"{c['what'].rstrip('. ')}, {STYLE[c.get('look', 'poster')]}"
        im = self.p(prompt=prompt, negative_prompt=c["negative"], width=w, height=h, num_inference_steps=self.steps, guidance_scale=self.guide, generator=self.torch.Generator("cpu").manual_seed(seed)).images[0]
        gc.collect()
        if self.cuda:
            self.torch.cuda.empty_cache()
        return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR), f"drawn by {self.model.split('/')[-1]} on this computer, seed {seed}"


def moments(f: Path, n: int) -> list[float]:
    if f.suffix.lower() in (".jpg", ".png", ".webp"):
        return [0.0]
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True, check=True).stdout)
    return [round(d * (k + .6) / (n + .2), 2) for k in range(n)]


def still(f: Path, t: float, width: int = 0) -> np.ndarray:
    if f.suffix.lower() in (".jpg", ".png", ".webp"):
        return read(f)
    vf = ["-vf", f"scale={width}:-2"] if width else []
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(f), "-frames:v", "1", *vf, "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True, check=True).stdout
    return cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR)


class FramesBackend:
    name = "frames"

    def __init__(self, cfg, folder, tools, animal):
        self.tools, self.animal, self.folder = tools, animal, Path(folder)
        files = sorted(f for f in self.folder.rglob("*") if f.suffix.lower() in (".mp4", ".webm", ".mov", ".jpg", ".png", ".webp"))
        if not files:
            raise CannotRun(f"no clip or still was found in {folder}")
        self.idx = self.index(files, cfg["generation"]["frames_per_clip"])
        self.vec = np.array([r["vec"] for r in self.idx])

    def index(self, files, n) -> list[dict]:
        store = at("data") / "frames"
        store.mkdir(parents=True, exist_ok=True)
        out = []
        for f in files:                                      # one small file per clip, so new clips are added without measuring the old ones again
            key = hashlib.sha1(f"{f.name}{f.stat().st_size}{n}{self.animal}v2".encode()).hexdigest()[:20]
            s = store / f"{key}.json"
            if not s.exists():
                rows = []
                for t in moments(f, n):
                    im = still(f, t, 640)
                    v = self.tools.clip.images([im])[0]
                    rows.append({"t": t, "vec": [round(float(x), 5) for x in v], "look": look(im, self.tools.det, self.tools.clip, self.animal), "feel": feelings(self.tools.clip, v), "col": colours(im)})
                s.write_text(json.dumps(rows))
            out += [{**r, "file": str(f)} for r in json.loads(s.read_text())]
        log().info("%d moments of %d clips measured", len(out), len(files))
        return out

    def fit(self, c, r, sim) -> float:
        """How well a still suits an idea: the meaning first, then what the idea needs to be visible."""
        k, lo, hi, L = c["concept"], *c["size"], r["look"]
        s = (10 if k == 5 else 6) * sim + .5 * r["feel"]["cinematic"] + .4 * r["feel"]["intact"] + .3 * min(r["col"]["contrast"] / .6, 1)
        size = L["size"]
        if k == 5:
            s -= 2.0 * bool(L["animals"]) + 1.2 * min(L["people"], 2)
        else:
            s += .8 * (lo <= size <= hi) - 1.5 * (L["animals"] == 0) - .8 * (not L["right_animal"]) - .5 * max(L["animals"] - 1, 0)
        if k == 1:
            s += 6 * L["face_visible"] - 1.5 * bool(L["people"]) + min(size, .6)
        if k == 2:
            s -= .8 * bool(L["people"])
        if k == 3:
            s += 1.5 * bool(L["people"]) + .6 * r["feel"]["tension"]
        if k == 4:
            s += .9 * r["feel"]["mystery"] + 1.0 * L["silhouette"] - 1.2 * bool(L["people"]) + .5 * (.35 - min(r["col"]["brightness"], .35)) / .35
        if L["touches"] and k != 1:
            s -= .35 * len(L["touches"])
        return s

    def make(self, c, attempt, seed, avoid):
        q = self.tools.clip.text([f"a painting of {c['what']}", c["what"]]).mean(0)
        sims = self.vec @ (q / np.linalg.norm(q))
        order = sorted(range(len(self.idx)), key=lambda i: -self.fit(c, self.idx[i], float(sims[i])))
        used = {a["file"] for a in avoid}
        seen = []
        for i in order:
            r = self.idx[i]
            if r["file"] in used or any(r["file"] == self.idx[j]["file"] for j in seen) or any(float(self.vec[i] @ np.array(a["vec"])) > .88 for a in avoid if a.get("vec")):
                continue
            seen.append(i)
            if len(seen) > attempt:                          # a retry takes the next best clip
                c["_pick"] = {"file": r["file"], "t": r["t"], "vec": r["vec"]}
                return still(Path(r["file"]), r["t"]), f"still of the film's own clip {Path(r['file']).name} at {r['t']} s"
        raise CannotRun("no further still of the film suits this idea")


def backend(cfg: dict, tools=None, frames=None, animal="", dry=False):
    want = cfg["generation"]["backend"]
    if dry:
        return DryRun()
    if want == "frames" or (want == "auto" and frames):
        if not frames:
            raise CannotRun("the backend 'frames' needs --frames FOLDER with clips or stills")
        return FramesBackend(cfg, frames, tools, animal)
    if want == "comfyui" or (want == "auto" and Comfy(cfg["generation"]["comfyui_url"]).alive()):
        return ComfyBackend(cfg)
    return DiffusersBackend(cfg)
