"""The house look: deep greens, dark edges, warm light on the subject. Gentle, so the picture stays a picture."""
import cv2
import numpy as np

LOOKS = {  # tint (b, g, r) for shadows and highlights, target brightness. One per idea, so five thumbnails never share one light.
    1: ((.92, 1.0, .96), (.86, 1.0, 1.14), .34), 2: ((1.16, 1.02, .88), (1.10, 1.02, .94), .36), 3: ((.95, 1.02, 1.0), (.90, 1.03, 1.10), .42),
    4: ((1.02, 1.08, .88), (.96, 1.05, 1.0), .30), 5: ((1.05, 1.0, .95), (1.0, 1.0, 1.04), .40)}


def grade(im: np.ndarray, concept: int, box=None) -> np.ndarray:
    lo, hi, want = LOOKS[concept]
    x = im.astype(np.float32) / 255
    a, b = np.percentile(x, 1), np.percentile(x, 99.5)
    x = np.clip((x - a) / max(b - a, .15), 0, 1)
    lum = x.mean(axis=2)
    g = np.clip(np.log(want) / np.log(max(float(lum.mean()), .02)), .5, 1.5)
    x = x ** g
    lum = x.mean(axis=2, keepdims=True)
    x = np.clip(x * (np.array(lo, np.float32) * (1 - lum) + np.array(hi, np.float32) * lum), 0, 1)
    grey = x.mean(axis=2, keepdims=True)
    x = np.clip(grey + (x - grey) * 1.18, 0, 1)
    x = np.clip(.5 + (x - .5) * 1.08, 0, 1)
    h, w = x.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy, rx, ry = .5 * w, .5 * h, .75 * w, .75 * h
    if box is not None:                                      # the surroundings get darker, the subject keeps its light
        cx, cy = (box[0] + box[2]) / 2 * w, (box[1] + box[3]) / 2 * h
        rx, ry = max((box[2] - box[0]) * w, .35 * w), max((box[3] - box[1]) * h, .4 * h)
    d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    x *= (1 - .38 * np.clip(d - .7, 0, 1))[..., None]
    out = (np.clip(x, 0, 1) * 255).astype(np.uint8)
    return cv2.addWeighted(out, 1.45, cv2.GaussianBlur(out, (0, 0), 2.2), -.45, 0)
