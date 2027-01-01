"""What this computer can run, in plain words."""
import os
import shutil


def hardware() -> dict:
    h = {"gpu": None, "vram_gb": 0.0, "cpu_cores": os.cpu_count(), "ram_gb": None, "disk_free_gb": round(shutil.disk_usage(".").free / 1e9, 1)}
    try:
        h["ram_gb"] = round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1e9, 1)
    except (ValueError, AttributeError, OSError):            # Windows
        try:
            import psutil
            h["ram_gb"] = round(psutil.virtual_memory().total / 1e9, 1)
        except ImportError:
            pass
    try:
        import torch
        if torch.cuda.is_available():
            p = torch.cuda.get_device_properties(0)
            h["gpu"], h["vram_gb"] = p.name, round(p.total_memory / 1e9, 1)
    except ImportError:
        pass
    return h


NEED = {"xl": (8, 16), "flux": (12, 24), "sd1": (4, 8)}      # VRAM for a GPU, RAM for a CPU, in GB


def verdict(model: str, h: dict) -> tuple[bool, str]:
    """(can it run, explanation)"""
    m = model.lower()
    kind = "flux" if "flux" in m else "xl" if "xl" in m else "sd1"
    vram, ram = NEED[kind]
    if h["gpu"]:
        if h["vram_gb"] >= vram:
            return True, f"{h['gpu']} with {h['vram_gb']} GB runs {model}"
        if h["vram_gb"] >= vram / 2:
            return True, f"{h['gpu']} has {h['vram_gb']} GB; {model} wants {vram} GB, so low-memory mode is used and it is slower"
        return False, f"{model} needs about {vram} GB of graphics memory, this card has {h['vram_gb']} GB: choose a Stable Diffusion 1.5 model"
    if h["ram_gb"] and h["ram_gb"] < ram:
        return False, f"no graphics card was found and {model} needs about {ram} GB of memory on a CPU, this computer has {h['ram_gb']} GB"
    return True, f"no graphics card was found: {model} runs on the CPU, minutes per picture"
