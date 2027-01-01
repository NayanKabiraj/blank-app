"""Animals and people. YOLOv8 finds the bodies; it was trained on 80 everyday classes without tiger or leopard, so OpenCLIP then says which animal a box shows."""
from pathlib import Path

import numpy as np

COCO_ANIMALS = {14: "bird", 15: "cat", 16: "dog", 17: "horse", 18: "sheep", 19: "cow", 20: "elephant", 21: "bear", 22: "zebra", 23: "giraffe"}
SPECIES = ["leopard", "tiger", "lion", "elephant", "bear", "wolf", "snake", "crocodile", "deer", "wild boar", "monkey", "goat", "dog", "cow", "bird", "snow leopard"]


def weights(name: str, repo: str) -> str:
    from settings import ROOT
    f = ROOT / "models" / name
    if f.exists():
        return str(f)
    from huggingface_hub import hf_hub_download            # public file, no login
    return hf_hub_download(repo, name, local_dir=f.parent)


class Detector:
    def __init__(self, name: str, repo: str, threshold: float = .2):
        from ultralytics import YOLO
        self.net, self.t = YOLO(weights(name, repo)), threshold

    def boxes(self, im: np.ndarray) -> list[dict]:
        h, w = im.shape[:2]
        r = self.net.predict(im, conf=self.t, verbose=False, device="cpu", classes=[0, *COCO_ANIMALS])[0].boxes
        return [{"kind": "person" if int(c) == 0 else "animal", "conf": round(float(p), 2), "box": [round(float(v), 4) for v in (b[0] / w, b[1] / h, b[2] / w, b[3] / h)]}
                for b, c, p in zip(r.xyxy.tolist(), r.cls.tolist(), r.conf.tolist())]


def crop(im: np.ndarray, b, grow: float = .08) -> np.ndarray:
    h, w = im.shape[:2]
    x0, y0, x1, y1 = b[0] - grow * (b[2] - b[0]), b[1] - grow * (b[3] - b[1]), b[2] + grow * (b[2] - b[0]), b[3] + grow * (b[3] - b[1])
    return im[int(max(y0, 0) * h):max(int(min(y1, 1) * h), int(max(y0, 0) * h) + 8), int(max(x0, 0) * w):max(int(min(x1, 1) * w), int(max(x0, 0) * w) + 8)]


def look(im: np.ndarray, det, clip, animal: str) -> dict:
    """Everything about the subjects of one picture."""
    bx = det.boxes(im)
    names = list(dict.fromkeys([animal, *SPECIES]))
    for b in [b for b in bx if b["kind"] == "animal"]:
        p = clip.choose(clip.images([crop(im, b["box"])])[0], [f"a {n}" for n in names])
        b["species"], b["sure"] = names[int(p.argmax())], round(float(p.max()), 2)
    area = lambda b: (b["box"][2] - b["box"][0]) * (b["box"][3] - b["box"][1])
    beasts = sorted([b for b in bx if b["kind"] == "animal"], key=lambda b: (b["species"] == animal, area(b)), reverse=True)
    main = beasts[0] if beasts else None
    out = {"boxes": bx, "animals": len(beasts), "people": sum(b["kind"] == "person" for b in bx), "main": main, "size": round(area(main), 3) if main else 0.0,
           "right_animal": bool(main and main["species"] == animal)}
    if main:                                                 # the face is at one end of the body: cut off when the box touches the top or a side edge with most of its height
        x0, y0, x1, y1 = main["box"]
        out["touches"] = [n for n, t in (("left", x0 < .005), ("top", y0 < .005), ("right", x1 > .995), ("bottom", y1 > .995)) if t]
        p = clip.choose(clip.images([crop(im, main["box"])])[0], [f"a {animal} with its face and both eyes visible", f"a {animal} seen from behind or from the side, face hidden", "a black silhouette of an animal"])
        out["face_visible"], out["silhouette"] = round(float(p[0]), 2), round(float(p[2]), 2)
    else:
        out |= {"touches": [], "face_visible": 0.0, "silhouette": 0.0}
    return out
