"""Lettering in a picture, found with EasyOCR's detector (open source, no account)."""
import numpy as np


class Ocr:
    def __init__(self):
        import easyocr
        self.r = easyocr.Reader(["en"], gpu=False, verbose=False)

    def find(self, im: np.ndarray) -> dict:
        h, w = im.shape[:2]
        res = [(b, t, c) for b, t, c in self.r.readtext(im) if c > .25 and len(t.strip()) > 1]
        bx = [[min(p[0] for p in b) / w, min(p[1] for p in b) / h, max(p[0] for p in b) / w, max(p[1] for p in b) / h] for b, _, _ in res]
        cov = sum((b[2] - b[0]) * (b[3] - b[1]) for b in bx)
        cx = sum((b[0] + b[2]) / 2 * (b[2] - b[0]) * (b[3] - b[1]) for b in bx) / cov if cov else None
        cy = sum((b[1] + b[3]) / 2 * (b[2] - b[0]) * (b[3] - b[1]) for b in bx) / cov if cov else None
        side = None if cx is None else ("left" if cx < .4 else "right" if cx > .6 else "centre") + "-" + ("top" if cy < .4 else "bottom" if cy > .6 else "middle")
        return {"text": " ".join(t for _, t, _ in res), "coverage": round(float(cov), 3), "position": side, "height": round(float(max((b[3] - b[1] for b in bx), default=0)), 3), "words": sum(len(t.split()) for _, t, _ in res)}
