"""Where things stand: focal point, empty space, clutter, and how alike two layouts are."""
import cv2
import numpy as np


def saliency(im: np.ndarray) -> np.ndarray:
    """Spectral residual saliency (Hou and Zhang 2007), 0-1, 64x36."""
    g = cv2.resize(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (64, 36), interpolation=cv2.INTER_AREA).astype(np.float32)
    f = np.fft.fft2(g)
    a = np.log(np.abs(f) + 1e-6)
    s = np.abs(np.fft.ifft2(np.exp(a - cv2.blur(a, (3, 3)) + 1j * np.angle(f)))) ** 2
    s = cv2.GaussianBlur(s.astype(np.float32), (0, 0), 2.5)
    return (s - s.min()) / (float(np.ptp(s)) + 1e-9)


def composition(im: np.ndarray, box=None) -> dict:
    """box = (x0, y0, x1, y1) in 0-1 of the main subject, when one was found."""
    s = saliency(im)
    y, x = np.unravel_index(int(s.argmax()), s.shape)
    g = cv2.resize(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (320, 180), interpolation=cv2.INTER_AREA)
    e = cv2.Canny(g, 70, 160)
    cells = np.array([[e[r * 20:r * 20 + 20, c * 20:c * 20 + 20].mean() / 255 for c in range(16)] for r in range(9)])
    fx, fy = (x / 63, y / 35) if box is None else ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)
    thirds = min(abs(fx - t) for t in (1 / 3, 1 / 2, 2 / 3)) + .5 * min(abs(fy - t) for t in (1 / 3, 1 / 2, 2 / 3))
    return {"focal": [round(float(fx), 3), round(float(fy), 3)], "focal_strength": round(float(s.max() - s.mean()), 3), "negative_space": round(float((cells < .04).mean()), 3),
            "complexity": round(float(e.mean()) / 255, 3), "thirds_distance": round(float(thirds), 3)}


def grid(im: np.ndarray) -> np.ndarray:
    """16x9 colour grid; each row loses its own mean, because every landscape is light above and dark below."""
    g = cv2.cvtColor(cv2.resize(im, (16, 9), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(np.float32)
    return g - g.mean(axis=1, keepdims=True)


def layout_like(a: np.ndarray, b: np.ndarray) -> float:
    return float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) or 1))
