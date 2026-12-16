"""TradeSmart India - Support and Resistance: assemble the READY SAMPLE (720p MP4 + SRT) from the real pieces.

Inputs (all real, none faked):
  - the Hindi voice: two Videosly mp4 files (voice only; its pictures are ignored) and the scene durations of each (videosly_open_video),
  - the presenter clips: four VideoExpress clips (silent),
  - the charts in charts/ (SIMULATED, plus the real Nifty 50 chart for scene 5),
  - storyboard.json (which line belongs to which scene).
Output: the film, captions.srt re-timed from the REAL line durations, and a quality check.

    python3 tradesmart/support-resistance/assemble.py durations.json voiceA.mp4 voiceB.mp4 clips_dir out.mp4
durations.json: {"A": [seconds per line, ...], "B": [...]}; clips_dir holds presenter1.mp4 ... presenter4.mp4.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
W, H, FPS = 1280, 720, 25
FONT = "Noto Sans Devanagari"
DISCLAIMER = "यह वीडियो केवल शैक्षणिक उद्देश्य के लिए है। यह किसी प्रकार की निवेश या ट्रेडिंग सलाह नहीं है।"


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def ts_srt(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def ts_ass(t: float) -> str:
    cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def still(img: Path, dur: float, out: Path) -> None:
    n = int(dur * FPS)
    vf = (f"scale=2560:1440,zoompan=z='min(1.0+0.00018*on,1.10)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
          f"fade=t=in:st=0:d=0.5,format=yuv420p")
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", str(img), "-frames:v", str(n), "-vf", vf, "-c:v", "libx264", "-crf", "20", str(out)])


def presenter(clip: Path, dur: float, out: Path) -> None:
    """The 10 s clip is played forward then backward (no jump), looped to the needed length, scaled to 720p."""
    n = int(dur * FPS)
    vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1:a=0,"
          f"loop=loop=-1:size=2000:start=0,trim=duration={dur},setpts=PTS-STARTPTS,fade=t=in:st=0:d=0.4,format=yuv420p")
    run(["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", "-frames:v", str(n), "-c:v", "libx264", "-crf", "20", str(out)])


def main(dur_json: str, va: str, vb: str, clips: str, out: str) -> None:
    dur = json.load(open(dur_json))
    d = dur["A"] + dur["B"]
    sb = json.load(open(HERE / "storyboard.json", encoding="utf-8"))
    lines, scene_of = [], []
    for s in sb["scenes"]:
        for l in s["lines"]:
            lines.append(l)
            scene_of.append(s["id"])
    assert len(lines) == len(d), f"{len(lines)} script lines but {len(d)} voice scenes"
    start = [sum(d[:i]) for i in range(len(d))]
    total = sum(d)
    scene_start = {s: start[scene_of.index(s)] for s in set(scene_of)}
    scene_end = {s: start[len(scene_of) - 1 - scene_of[::-1].index(s)] + d[len(scene_of) - 1 - scene_of[::-1].index(s)] for s in set(scene_of)}
    first = {s: scene_of.index(s) for s in set(scene_of)}
    ch = HERE / "charts"
    P = lambda i: Path(clips) / f"presenter{i}.mp4"

    # visual plan: (kind, source, seconds)
    def span(i0: int, i1: int) -> float:                  # seconds of lines i0..i1-1
        return sum(d[i0:i1])
    plan = []
    for s in sorted(scene_start):
        a, b = first[s], first[s] + scene_of.count(s)
        T = span(a, b)
        if s == 1:
            plan.append(("img", ch / "c1_hook.png", T))
        elif s == 2:
            plan.append(("vid", P(1), T))
        elif s == 3:
            t0 = span(a, a + 1)
            plan += [("vid", P(2), t0), ("img", ch / "c3_support.png", T - t0)]
        elif s == 4:
            plan.append(("img", ch / "c4_resistance.png", T))
        elif s == 5:
            plan.append(("img", ch / "c5_real_nifty.png", T))
        elif s == 6:
            t0 = span(a, a + 2)
            plan += [("vid", P(3), t0), ("img", ch / "c6_mistakes.png", T - t0)]
        else:
            plan.append(("vid", P(4), T))

    with tempfile.TemporaryDirectory() as tmp:
        tmp_p = Path(tmp)
        parts = []
        for k, (kind, src, secs) in enumerate(plan):
            o = tmp_p / f"v{k:02d}.mp4"
            (still if kind == "img" else presenter)(src, secs, o)
            parts.append(o)
        (tmp_p / "list.txt").write_text("".join(f"file '{p}'\n" for p in parts))
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp_p / "list.txt"), "-c", "copy", str(tmp_p / "video.mp4")])

        # voice: the two Videosly files, audio only
        run(["ffmpeg", "-v", "error", "-y", "-i", va, "-i", vb, "-filter_complex", "[0:a][1:a]concat=n=2:v=0:a=1[a]", "-map", "[a]", str(tmp_p / "voice.wav")])
        # quiet synthesized pad (Am chord with a slow tremolo), well under the voice
        pad = (f"sine=f=110:d={total + 2},sine=f=164.81:d={total + 2},sine=f=220:d={total + 2}")
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"sine=f=110:d={total + 2}", "-f", "lavfi", "-i", f"sine=f=164.81:d={total + 2}", "-f", "lavfi",
             "-i", f"sine=f=220:d={total + 2}", "-filter_complex", "[0][1][2]amix=inputs=3,tremolo=f=0.15:d=0.4,lowpass=f=900,volume=0.5[a]", "-map", "[a]", str(tmp_p / "pad.wav")])
        run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp_p / "voice.wav"), "-i", str(tmp_p / "pad.wav"), "-filter_complex",
             "[1:a]volume=0.09[p];[0:a][p]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]", "-map", "[a]", str(tmp_p / "mix.wav")])

        # captions from the REAL line durations
        srt = []
        for i, l in enumerate(lines):
            srt.append(f"{i + 1}\n{ts_srt(start[i] + 0.1)} --> {ts_srt(start[i] + d[i] - 0.1)}\n{l}\n")
        (HERE / "captions.srt").write_text("\n".join(srt), encoding="utf-8")

        # ASS: subtitles, labels, cards, brand, disclaimer
        def box(name: str, col: str, size: int = 38, align: int = 8, mv: int = 40) -> str:
            return f"Style: {name},{FONT},{size},&H00FFFFFF,&H00FFFFFF,&H{col},&H80000000,1,0,0,0,100,100,0,0,3,10,2,{align},30,30,{mv},1"
        styles = [
            f"Style: sub,{FONT},40,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,3,1,2,60,60,70,1",
            box("green", "005E1F", 40, 9, 60), box("red", "202090", 40, 9, 140), box("navy", "602A1B", 34, 8, 60), box("gold", "0B6FA8", 38, 8, 130),
            f"Style: brand,{FONT},26,&H0042C5F5,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,2,1,7,28,28,14,1",
            f"Style: disc,{FONT},20,&H00D9C2B8,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,2,0,2,30,30,16,1",
        ]
        ev = []

        def add(style: str, t0: float, t1: float, text: str) -> None:
            ev.append(f"Dialogue: 0,{ts_ass(t0)},{ts_ass(t1)},{style},,0,0,0,,{text}")
        for i, l in enumerate(lines):
            add("sub", start[i] + 0.1, start[i] + d[i] - 0.1, l)
        add("brand", 0, total, "TradeSmart India")
        add("disc", 0, total, DISCLAIMER)
        S = lambda sc, k: first[sc] + k                    # global line index of the k-th line of scene sc
        e = lambda sc: scene_end[sc]
        add("green", start[S(2, 4)], e(2), "SUPPORT = संभावित खरीदारी क्षेत्र")
        add("red", start[S(2, 5)], e(2), "RESISTANCE = संभावित बिकवाली क्षेत्र")
        add("gold", start[S(3, 4)], start[S(3, 5)] + d[S(3, 5)], "Zone = क्षेत्र, एक सटीक कीमत नहीं")
        add("green", start[S(4, 2)], start[S(4, 3)], "BREAKOUT: close ऊपर + volume ↑")
        add("red", start[S(4, 3)], start[S(4, 4)], "REJECTION: wick ऊपर, close अंदर")
        # scene 5: the chart carries its own title, source, dates and the historical-data note, so no extra label covers the zones
        for k, t in enumerate(["1. बहुत सारे levels", "2. Zone = सटीक कीमत नहीं", "3. हर breakout पर खरीद", "4. Stop loss / position sizing की अनदेखी"], 1):
            add("red", start[S(6, k)], start[S(6, k)] + d[S(6, k)], t)
        for k, t in enumerate(["1 संभावित क्षेत्र", "2 Zone, सटीक कीमत नहीं", "3 Close + volume", "4 कम levels", "5 Stop loss + position size"], 1):
            add("gold", start[S(7, k)], start[S(7, k)] + d[S(7, k)], t)
        add("green", start[S(8, 0)], start[S(8, 1)], "Subscribe: TradeSmart India")
        ass = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "", "[V4+ Styles]",
               "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding"] + styles + \
              ["", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"] + ev
        (tmp_p / "s.ass").write_text("\n".join(ass), encoding="utf-8")
        run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp_p / "video.mp4"), "-i", str(tmp_p / "mix.wav"), "-vf", f"ass={tmp_p / 's.ass'}", "-c:v", "libx264", "-crf", "23",
             "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-s", f"{W}x{H}", "-shortest", "-movflags", "+faststart", out])
    print("wrote", out, f"{total:.1f} s of voice")


if __name__ == "__main__":
    main(*sys.argv[1:6])
