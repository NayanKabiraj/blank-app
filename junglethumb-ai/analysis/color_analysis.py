"""Colour, light and sharpness, measured with OpenCV."""
import cv2
import numpy as np


def read(p) -> np.ndarray:
    im = cv2.imdecode(np.fromfile(str(p), np.uint8), cv2.IMREAD_COLOR)
    if im is None:
        raise ValueError(f"not a picture: {p}")
    return im


def bars(im: np.ndarray) -> np.ndarray:
    """YouTube's hqdefault has black bars above and below a 16:9 picture: cut them off."""
    g = im.max(axis=2).mean(axis=1)
    h = len(g)
    e = h // 8
    if abs(im.shape[1] / h - 4 / 3) < .02 and g[:e - 2].mean() < 8 and g[-e + 2:].mean() < 8:
        return im[e:h - e]
    return im


def colours(im: np.ndarray) -> dict:
    s = cv2.resize(im, (160, 90), interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY)
    _, lab, cen = cv2.kmeans(s.reshape(-1, 3).astype(np.float32), 4, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1), 2, cv2.KMEANS_PP_CENTERS)
    order = np.argsort(-np.bincount(lab.ravel(), minlength=4))
    b, _, r = (float(x) for x in s.reshape(-1, 3).mean(0))
    hsv = cv2.cvtColor(s, cv2.COLOR_BGR2HSV)
    full = cv2.cvtColor(cv2.resize(im, (640, 360)), cv2.COLOR_BGR2GRAY)
    return {"dominant": ["#%02x%02x%02x" % tuple(int(v) for v in cen[i][::-1]) for i in order], "warmth": round((r - b) / (r + b + 1e-6), 3), "brightness": round(float(g.mean()) / 255, 3),
            "contrast": round(float(np.percentile(g, 95) - np.percentile(g, 5)) / 255, 3), "saturation": round(float(hsv[..., 1].mean()) / 255, 3),
            "sharpness": round(float(cv2.Laplacian(full, cv2.CV_64F).var()), 1), "width": im.shape[1], "height": im.shape[0]}
