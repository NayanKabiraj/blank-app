"""Build a whole episode film from what git and Videosly hold: clips from `videoexpress-out`, the narration recordings, the ink moments, the cut.

    python3 episodes/scripts/build_film.py EPISODE_FILM_DIR WORK_DIR OUT.mp4 [fetch|voice|ink|cut ...]     (no step = all)

EPISODE_FILM_DIR holds make_clips.py (shot list with `ink` / `drain`), make_scenes.py, durations.json and recordings.json: [{"url", "lines"}] in order.
"""
import json, runpy, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent; ROOT = HERE.parents[1]
run = lambda *a, **k: subprocess.run([str(x) for x in a], check=True, **k)


def fetch(D, W, P):
    subprocess.run(["git", "-C", str(ROOT), "fetch", "-q", "--depth", "1", "origin", "+videoexpress-out:refs/remotes/origin/videoexpress-out"], check=True)
    have = set(run("git", "-C", ROOT, "ls-tree", "-r", "--name-only", "refs/remotes/origin/videoexpress-out", capture_output=True, text=True).stdout.split())
    byname = {Path(x).name: x for x in have}; missing = [p["name"] for p in P if f"{p['name']}_final.mp4" not in byname]
    (W / "raw").mkdir(parents=True, exist_ok=True)

    def one(p):
        f = byname.get(f"{p['name']}_final.mp4")
        if f:
            b = run("git", "-C", ROOT, "show", f"refs/remotes/origin/videoexpress-out:{f}", capture_output=True).stdout; o = W / "raw" / f"{p['name']}.mp4"
            if not o.exists() or o.stat().st_size != len(b): o.write_bytes(b); (W / "clips" / o.name).unlink(missing_ok=True)
    with ThreadPoolExecutor(6) as ex: list(ex.map(one, P))
    print("clips", len(P) - len(missing), "missing", missing); return missing


def voice(D, W, P):
    dur, pos, lst = json.loads((D / "durations.json").read_text()), 0, ""
    if (D / "voice_map.json").exists():                      # lines taken from several recordings: [[recording, start, seconds], ...] in film order
        R, M = json.loads((D / "recordings.json").read_text()), json.loads((D / "voice_map.json").read_text()); assert len(M) == len(dur)
        for k, r in enumerate(R):
            f = W / f"rec{k}.mp4"
            if not f.exists(): run("curl", "-fsSL", "--retry", 3, "-o", f, r["url"])
        for k, (r, a, n) in enumerate(M):
            o = W / f"line{k:03d}.wav"; run("ffmpeg", "-v", "error", "-y", "-ss", a, "-i", W / f"rec{r}.mp4", "-vn", "-ac", 2, "-ar", 48000, "-af", f"apad,atrim=0:{n:.3f}", o); lst += f"file '{o.resolve()}'\n"
        (W / "v.txt").write_text(lst); run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", 0, "-i", W / "v.txt", "-c", "copy", W / "voice.wav"); print("voice", sum(dur)); return
    for k, r in enumerate(json.loads((D / "recordings.json").read_text())):
        f, o = W / f"v{k}.mp4", W / f"v{k}.wav"
        if not f.exists(): run("curl", "-fsSL", "--retry", 3, "-o", f, r["url"])
        t = sum(dur[pos:pos + r["lines"]]); pos += r["lines"]
        run("ffmpeg", "-v", "error", "-y", "-i", f, "-vn", "-ac", 2, "-ar", 48000, "-af", f"apad,atrim=0:{t:.3f}", o); lst += f"file '{o.resolve()}'\n"
    assert pos == len(dur), f"{pos} recorded lines, {len(dur)} lengths"
    (W / "v.txt").write_text(lst); run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", 0, "-i", W / "v.txt", "-c", "copy", W / "voice.wav"); print("voice", sum(dur))


def ink(D, W, P):
    C = W / "clips"; C.mkdir(exist_ok=True); I = W / "ink"
    for p in P:
        a, b = W / "raw" / f"{p['name']}.mp4", C / f"{p['name']}.mp4"
        if not p["fx"] and a.exists() and not b.exists(): b.symlink_to(a.resolve())
    todo = [p for p in P if p["fx"] and not (C / f"{p['name']}.mp4").exists()]
    for p in [p for p in todo if p["fx"] == "reverse"]:        # a man walking away, played in reverse, steps backwards; used once only
        run("ffmpeg", "-v", "error", "-y", "-i", W / "raw" / f"{p['name']}.mp4", "-an", "-vf", "reverse", "-c:v", "libx264", "-preset", "veryfast", "-crf", 17, C / f"{p['name']}.mp4")
    todo = [p for p in todo if p["fx"] != "reverse"]
    if todo: run(sys.executable, HERE / "noir.py", W / "raw", I, *[p["name"] for p in todo])
    shots = {s["clip"]: s for sc in json.loads((D / "05_scenes.json").read_text())["scenes"] for s in sc["shots"] if s.get("clip")}
    for p in todo:
        n = p["name"] + ".mp4"
        if p["fx"] == "ink": (C / n).symlink_to((I / n).resolve())
        else:
            s = shots[p["name"]]; run(sys.executable, HERE / "drain.py", W / "raw" / n, I / n, C / n, round(s["in"] + s["duration_s"] * .3, 2), round(s["duration_s"] * .5, 2))
    print("ink", [p["name"] for p in todo])


def cut(D, W, P):
    J, src = json.loads((D / "05_scenes.json").read_text()), D / "05_scenes.json"
    if J.get("score_source"):                                # a film score of cues: the tracks are fetched, not kept in git
        (W / "score").mkdir(exist_ok=True)
        for f in {c["file"] for c in J["score"]}:
            if not (W / "score" / f).exists(): run("curl", "-fsSL", "--retry", 3, "-o", W / "score" / f, J["score_source"] + f[:-4].replace("_", "%20") + ".mp3")
        J["score_dir"] = str((W / "score").resolve()); src = W / "scenes.json"; src.write_text(json.dumps(J, ensure_ascii=False))
    run(sys.executable, HERE / "assemble.py", src, W / "clips", W / "voice.wav", W / "out.mp4")


if __name__ == "__main__":
    D, W, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]); W.mkdir(parents=True, exist_ok=True); (W / "clips").mkdir(exist_ok=True)
    P, _ = runpy.run_path(str(D / "make_clips.py"))["build"]()
    run(sys.executable, D / "make_scenes.py")
    for step in sys.argv[4:] or ["fetch", "voice", "ink", "cut"]:
        if {"fetch": fetch, "voice": voice, "ink": ink, "cut": cut}[step](D, W, P) and step == "fetch" and len(sys.argv) < 5: raise SystemExit("clips are missing")
    if (W / "out.mp4").exists(): (W / "out.mp4").rename(out)
