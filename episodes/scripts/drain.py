"""One clip draining from its colours into noir ink while it plays: python3 episodes/scripts/drain.py COLOUR.mp4 INK.mp4 OUT.mp4 START SECONDS"""
import subprocess, sys
a, b, o, s, d = sys.argv[1:6]
k = f"clip((T-{s})/{d},0,1)"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-i", b, "-filter_complex",
    f"[0:v]scale=1920:1080,fps=24,format=gbrp[x];[1:v]scale=1920:1080,fps=24,format=gbrp[y];[x][y]blend=all_expr='A*(1-{k})+B*{k}',format=yuv420p[v]",
    "-map", "[v]", "-map", "0:a?", "-c:a", "copy", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", o], check=True)
