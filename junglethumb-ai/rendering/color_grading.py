"""The house look: deep greens, dark edges, warm light on the subject. Gentle, so the picture stays a picture."""
import cv2
import numpy as np

LOOKS = {  # tint (b, g, r) for shadows and highlights, target brightness. One per idea, so five thumbnails never share one light.
    1: ((.92, 1.0, .96), (.86, 1.0, 1.14), .34), 2: ((1.16, 1.02, .88), (1.10, 1.02, .94), .36), 3: ((.95, 1.02, 1.0), (.90, 1.03, 1.10), .42),
    4: ((1.02, 1.08, .88), (.96, 1.05, 1.0), .30), 5: ((1.05, 1.0, .95), (1.0, 1.0, 1.04), .40)}


def investigate(im: np.ndarray, box=None) -> np.ndarray:
    """The look of a night investigation (owner, 1 Jan 2027): cold, quiet colours, black edges, a soft torch beam on the subject, fine film grain. The animal keeps some of its warm coat."""
    h, w = im.shape[:2]
    x = im.astype(np.float32) / 255
    a, b = np.percentile(x, 1), np.percentile(x, 99.7)
    x = np.clip((x - a) / max(b - a, .2), 0, 1)
    x = x ** np.clip(np.log(.30) / np.log(max(float(x.mean()), .02)), .6, 1.5)
    grey = x.mean(axis=2, keepdims=True)
    cold = np.clip((grey + (x - grey) * .5) * np.array([1.12, 1.03, .86], np.float32), 0, 1)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy, rx, ry = .55 * w, .5 * h, .42 * w, .55 * h
    if box is not None:
        cx, cy, rx, ry = (box[0] + box[2]) / 2 * w, (box[1] + box[3]) / 2 * h, max((box[2] - box[0]) * w * .75, .22 * w), max((box[3] - box[1]) * h * .75, .3 * h)
    beam = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) * .8)[..., None]
    x = cold * (1 - beam) + np.clip(grey + (x - grey) * .95, 0, 1) * beam
    x = np.clip(x * (.5 + .75 * beam) + .02, 0, 1)
    x = np.clip(.5 + (x - .5) * 1.12, 0, 1)
    grain = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (h, w)).astype(np.float32), (0, 0), .8)[..., None]
    out = (np.clip(x + grain * .022, 0, 1) * 255).astype(np.uint8)
    return cv2.addWeighted(out, 1.35, cv2.GaussianBlur(out, (0, 0), 2), -.35, 0)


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
