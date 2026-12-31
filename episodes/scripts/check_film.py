"""Last gate before an upload: python3 episodes/scripts/check_film.py EPISODE_FILM_DIR FILM.mp4  (frozen or black picture outside the title cards, silence, loudness, length, size)"""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
D, f = Path(sys.argv[1]), sys.argv[2]
S = json.loads((D / "05_scenes.json").read_text())["scenes"]; bad, t, cards = [], 0.0, []
for s in S:
    d = sum(x["duration_s"] for x in s["shots"]); cards += [(t - .3, t + d + .3)] if s["act"] == "card" else []; t += d
out = lambda *a: subprocess.run(["ffmpeg", "-hide_banner", "-i", f, *a, "-f", "null", "-"], capture_output=True, text=True).stderr
with ThreadPoolExecutor(2) as ex:
    v, a = ex.map(lambda x: out(*x), [("-an", "-vf", "scale=480:-2,freezedetect=n=0.0005:d=0.7,blackdetect=d=0.4:pix_th=0.06"), ("-vn", "-af", "silencedetect=n=-55dB:d=1.5,ebur128=peak=true")])
P = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height", "-of", "json", f], capture_output=True, text=True).stdout)
n = float(P["format"]["duration"]); inside = lambda x: any(p <= x <= q for p, q in cards)
if abs(n - t) > 1: bad.append(f"length {n:.1f} s, plan {t:.1f} s")
if P["streams"][0].get("width") != 1920: bad.append("not 1080p")
bad += [f"frozen picture at {float(x):.1f} s" for x in re.findall(r"freeze_start: ([\d.]+)", v) if not inside(float(x))]
bad += [f"black picture at {float(x):.1f} s" for x in re.findall(r"black_start:([\d.]+)", v) if not inside(float(x))]
bad += [f"silence at {float(x):.1f} s" for x in re.findall(r"silence_start: ([\d.]+)", a) if float(x) < n - 3]
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", a)[-1]); pk = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", a)[-1])
if not -15.5 <= I <= -13: bad.append(f"loudness {I}")
if pk > -.5: bad.append(f"peak {pk}")
print(f"{n / 60:.1f} min, {I} LUFS, peak {pk} dBFS"); print("\n".join(bad) or "FILM OK"); raise SystemExit(bool(bad))
