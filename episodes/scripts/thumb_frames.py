"""Links the clips that are really in the film into one folder for JungleThumb.   thumb_frames.py FILM_DIR RAW_DIR OUT_DIR"""
import runpy, sys
from pathlib import Path
D, R, O = map(Path, sys.argv[1:4]); O.mkdir(parents=True, exist_ok=True); [f.unlink() for f in O.iterdir()]
have = [R / f"{p['name']}.mp4" for p in runpy.run_path(str(D / "make_clips.py"))["build"]()[0]]
have = [f for f in have if f.exists()]; [(O / f.name).symlink_to(f.resolve()) for f in have]; print(len(have), "clips")
