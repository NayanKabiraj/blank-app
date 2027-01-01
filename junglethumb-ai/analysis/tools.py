"""The heavy models, loaded once. Tests give simple stand-ins instead."""
from dataclasses import dataclass


@dataclass
class Tools:
    clip: object
    det: object
    ocr: object = None


def load(cfg: dict) -> Tools:
    from analysis.animal_detection import Detector
    from analysis.clip_analysis import Clip
    from analysis.text_detection import Ocr
    a = cfg["analysis"]
    return Tools(Clip(a["clip_model"], a["clip_weights"]), Detector(a["detector"], a["detector_repo"], a["detection_threshold"]), Ocr() if a["ocr"] else None)
