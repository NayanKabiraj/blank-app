#!/usr/bin/env python3
"""exposure_check.py frame.png [more.png ...]: mean luma, crushed blacks and clipped whites for rendered frames."""
import sys

import numpy as np
from PIL import Image

for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert("L"), dtype=np.float32) / 255.0
    mean, black, white = float(a.mean()), float((a < 0.03).mean()), float((a > 0.98).mean())
    verdict = "OK"
    if mean < 0.05:
        verdict = "too dark"
    elif mean > 0.6:
        verdict = "too bright"
    elif white > 0.02:
        verdict = "clipped whites"
    print(f"{p}: luma {mean:.2f} blacks {black * 100:.1f}% whites {white * 100:.2f}% -> {verdict}")
