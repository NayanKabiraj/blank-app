"""OpenCLIP: picture-text likeness, species, style words, near duplicates."""
import functools

import cv2
import numpy as np


class Clip:
    def __init__(self, model="ViT-B-32", weights="laion2b_s34b_b79k"):
        import open_clip
        import torch
        self.torch = torch
        self.net, _, self.prep = open_clip.create_model_and_transforms(model, pretrained=weights)
        self.net.eval()
        self.tok = open_clip.get_tokenizer(model)
        self._t = functools.lru_cache(4096)(self._text)

    def images(self, ims: list[np.ndarray]) -> np.ndarray:
        from PIL import Image
        out = []
        with self.torch.no_grad():
            for i in range(0, len(ims), 16):
                x = self.torch.stack([self.prep(Image.fromarray(cv2.cvtColor(m, cv2.COLOR_BGR2RGB))) for m in ims[i:i + 16]])
                out.append(self.net.encode_image(x).float().numpy())
        v = np.concatenate(out)
        return v / np.linalg.norm(v, axis=1, keepdims=True)

    def _text(self, t: str) -> np.ndarray:
        with self.torch.no_grad():
            v = self.net.encode_text(self.tok([t])).float().numpy()[0]
        return v / np.linalg.norm(v)

    def text(self, ts) -> np.ndarray:
        return np.stack([self._t(t) for t in ts])

    def choose(self, im_vec: np.ndarray, words: list[str]) -> np.ndarray:
        """Probabilities over descriptions of one picture."""
        s = 100 * self.text(words) @ im_vec
        e = np.exp(s - s.max())
        return e / e.sum()


PAIRS = {  # two opposite descriptions; the share of the first is the value (a creative judgement of a model, not a measurement)
    "tension": ("a tense, dangerous, dramatic movie still", "a calm, boring, ordinary picture"),
    "mystery": ("a dark mysterious suspenseful scene", "a plain bright everyday snapshot"),
    "cinematic": ("a cinematic film poster with dramatic lighting", "a flat amateur photo"),
    "intact": ("a natural animal with correct anatomy", "a deformed, distorted creature with wrong body parts"),
}


def feelings(clip, vec) -> dict:
    return {k: round(float(clip.choose(vec, list(p))[0]), 3) for k, p in PAIRS.items()}


def groups(vecs: np.ndarray, k: int = 5) -> list[int]:
    """Groups competitor thumbnails by look."""
    from sklearn.cluster import KMeans
    if len(vecs) < 3:
        return [0] * len(vecs)
    return KMeans(min(k, max(2, len(vecs) // 4)), n_init=10, random_state=1).fit_predict(vecs).tolist()
