"""Stage 8 of strategy/wildlife-production-system.md: build a film from its scenes file.

    python3 episodes/scripts/assemble.py SCENES.json CLIPS_DIR VOICE.mp4 OUT.mp4

Shots: clip, in, duration_s, zoom, comic {freeze, split: [clip, in]}, fact_card. Voice lines are cut from one narration file by `voice_s` and placed at each scene's `lead_s`.
Music sits 12 dB lower under narration and stops where a scene has `music_off_from` (seconds into the scene). Output 1080p, 24 fps, -14 LUFS.
"""
import json, re, subprocess, sys, tempfile, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SR = 1920, 1080, 24, 48000
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from comic import comic
HI, HL = str(ROOT / "assets/fonts/Khand-Devanagari-Bold.ttf"), str(ROOT / "assets/fonts/Khand-Latin-Bold.ttf")
GRADE = {"cold_open": "eq=contrast=1.08:saturation=1.08,colorbalance=rs=-0.04:bs=0.06:rh=0.06:bh=-0.05",
         "act1": "eq=contrast=1.04:saturation=1.06,colorbalance=rm=0.04:bm=-0.04:rh=0.03", "noir": "eq=contrast=1.06:saturation=0.92", "paint": "eq=gamma=1.16:saturation=1.03", "card": "null"}


def ff(*a):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-threads", "2", *map(str, a)], check=True)


def text(d, xy, s, size, fill, anchor="mm"):
    """Khand's Devanagari file has no digits or ASCII punctuation, so each run is drawn with the font that has it."""
    fonts = [ImageFont.truetype(p, size, layout_engine=ImageFont.Layout.RAQM) for p in (HI, HL)]
    runs = [(m.group(), fonts[0] if re.match("[\u0900-\u097f]", m.group()) else fonts[1]) for m in re.finditer("[\u0900-\u097f\u200c\u200d]+(?: +[\u0900-\u097f\u200c\u200d]+)*|[^\u0900-\u097f]+", s)]
    x = xy[0] - (sum(d.textlength(r, font=f) for r, f in runs) / 2 if anchor[0] == "m" else 0)
    y = xy[1] + size * .32
    for r, f in runs:
        d.text((x, y), r, font=f, fill=fill, anchor="ls"); x += d.textlength(r, font=f)


def card(rows, out):
    im = Image.new("RGB", (W, H), "black"); d = ImageDraw.Draw(im)
    for y, s, size, fill in rows:
        text(d, (W // 2, y), s, size, tuple(fill))
    im.save(out)


def fact(rows, out):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    d.rectangle((90, 800, 960, 985), fill=(246, 240, 224, 240), outline=(10, 10, 10, 255), width=6)
    text(d, (125, 855), rows[0], 62, (20, 20, 20), "lm"); text(d, (125, 932), rows[1], 40, (90, 30, 20), "lm")
    im.save(out)


def shot(a):
    s, act, clips, out, tmp = a
    n = round(s["duration_s"] * FPS)
    enc = ["-frames:v", n, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", 23, "-pix_fmt", "yuv420p", out]
    if s.get("card"):
        p = tmp / (out.stem + ".png"); card(s["card"], p)
        ff("-loop", 1, "-r", FPS, "-i", p, "-vf", f"fade=in:0:12,fade=out:{n - 12}:12", *enc); return
    c, z = s.get("comic") or {}, s.get("zoom", 1)
    fit = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    zoom = f"crop=iw/{z}:ih/{z}:(iw-iw/{z})*{s.get('zx', .5)}:(ih-ih/{z})*{s.get('zy', .5)}," if z != 1 else ""
    src = ["-ss", s["in"], "-i", clips / f"{s['clip']}.mp4"]
    if c.get("split"):
        o, t = c["split"]; w = W // 2 - 10
        half = f"scale=-2:{H - 28},crop={w - 14}:{H - 28}"
        ff(*src, "-ss", t, "-i", clips / f"{o}.mp4", "-filter_complex",
           f"[0:v]fps={FPS},{GRADE[act]},{half},pad={W // 2}:{H}:14:14[a];[1:v]fps={FPS},{GRADE[act]},{half},pad={W // 2}:{H}:10:14[b];[a][b]hstack,setsar=1,tpad=stop_mode=clone:stop=-1", *enc); return
    if c.get("freeze"):                       # the held frame is redrawn as an inked comic panel with a black border
        raw, inked = tmp / (out.stem + "_f.png"), tmp / (out.stem + "_c.png")
        ff(*src, "-vf", f"{zoom}{fit},{GRADE[act]}", "-frames:v", 1, raw); comic(raw, inked)
        # a slow push-in keeps the held panel alive, so it never looks like a stalled player
        ff("-loop", 1, "-r", FPS, "-i", inked, "-vf", f"scale={W * 2}:{H * 2},zoompan=z='1+0.07*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={W}x{H}:fps={FPS},drawbox=0:0:iw:ih:black:14,setsar=1", *enc); return
    vf = f"{zoom}fps={FPS},{fit},{GRADE[act]},noise=alls=3:allf=t{',drawbox=0:0:iw:ih:black:14' if c.get('border') else ''},setsar=1"
    if s.get("title"):                        # the film's title over a moving picture (owner, 1 Jan 2027: a black card loses viewers)
        p = tmp / (out.stem + ".png"); im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, H), fill=(0, 0, 0, 70))
        for dx, col in ((5, (0, 0, 0, 230)), (0, None)):
            for y, t, size, fill in s["title"]: text(d, (W // 2 + dx, y + dx), t, size, col or tuple(fill))
        im.save(p); e = s["duration_s"]
        ff(*src, "-loop", 1, "-t", e, "-i", p, "-filter_complex", f"[0:v]{vf}[v];[1:v]format=rgba,fade=in:st=0.2:d=0.5:alpha=1,fade=out:st={e - .6:.2f}:d=0.5:alpha=1[t];[v][t]overlay=eof_action=pass", *enc); return
    if s.get("fact_card"):
        p = tmp / (out.stem + ".png"); fact(s["fact_card"], p)
        ff(*src, "-i", p, "-filter_complex", f"[0:v]{vf}[v];[v][1:v]overlay=enable='between(t,0.4,{s['duration_s'] - .2})'", *enc)
    else:
        ff(*src, "-vf", vf, *enc)


def pcm(path, tmp, ss=0, t=None):
    o = tmp / f"p{abs(hash((str(path), ss, t)))}.wav"
    ff("-ss", ss, *(["-t", t] if t else []), "-i", path, "-vn", "-ac", 2, "-ar", SR, o)
    with wave.open(str(o)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768


def looped(m, n, x=4 * SR):
    """The track repeated to the film's length, each join a 4 s equal-power crossfade."""
    q = np.abs(m).max(1) > .004; e = len(m) - int(np.argmax(q[::-1])); m = m[int(np.argmax(q)):e]; out = m.copy(); r = np.linspace(0, np.pi / 2, x)[:, None]
    while len(out) < n:
        out = np.concatenate([out[:-x], out[-x:] * np.cos(r) + m[:x] * np.sin(r), m[x:]])
    return out[:n].astype(np.float32)


def score(F, starts, n, tmp):
    """A film score of cues: F["score"] = [{"scene", "at" (s into it), "file", "from" (s into the track), "db", "fade" (s, crossfade with the cue before)}]. Each cue is levelled over the part that is heard."""
    out, C = np.zeros((n, 2), np.float32), F["score"]
    T = [max(0, int((starts[c["scene"]] + c.get("at", 0)) * SR)) for c in C] + [n]
    for k, c in enumerate(C):
        nxt = C[k + 1].get("fade", 2.5) if k + 1 < len(C) else 0
        a, b = T[k], min(n, T[k + 1] + int(nxt * SR)); x = pcm(Path(F.get("score_dir", ROOT)) / c["file"], tmp, c.get("from", 0))
        x = looped(x, b - a) if len(x) < b - a else x[:b - a].copy(); x *= 10 ** (c.get("db", -20) / 20) / rms(x)
        i, o = int(c.get("fade", 2.5) * SR), int(nxt * SR)
        if k and i: x[:i] *= np.sin(np.linspace(0, np.pi / 2, i))[:, None]
        if o: x[-o:] *= np.cos(np.linspace(0, np.pi / 2, o))[:, None]
        out[a:b] += x
    return out


def rms(x):
    return float(np.sqrt((x ** 2).mean()) + 1e-9)


def main(scenes, clips, voice, out):
    F, clips, tmp = json.loads(Path(scenes).read_text()), Path(clips), Path(tempfile.mkdtemp())
    jobs, t, marks = [], 0.0, []
    for sc in F["scenes"]:
        marks.append((sc, t))
        for s in sc["shots"]:
            jobs.append((s, sc["act"], clips, tmp / f"{len(jobs):03d}.mp4", tmp)); s["_t"] = t; t += round(s["duration_s"] * FPS) / FPS
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(shot, jobs))
    (tmp / "l").write_text("".join(f"file '{j[3]}'\n" for j in jobs))
    N = int(t * SR); vo, am = np.zeros((N, 2), np.float32), np.zeros((N, 2), np.float32)
    env, pos, spans = np.ones(N, np.float32), 0.0, []
    V = pcm(voice, tmp); V *= 10 ** (-20 / 20) / rms(V)
    for sc, t0 in marks:
        if sc.get("voice_s"):
            a = int((t0 + sc["lead_s"]) * SR); x = V[int(sc.get("voice_from", pos) * SR):int((sc.get("voice_from", pos) + sc["voice_s"]) * SR)]; pos = sc.get("voice_from", pos) + sc["voice_s"]
            k = 240; x = x.copy(); x[:k] *= np.linspace(0, 1, k)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]
            vo[a:a + len(x)] += x[:N - a]; spans.append((a / SR, a / SR + sc["voice_s"])); env[max(0, a - SR // 4):a + len(x)] = 10 ** (-F.get("duck_db", 12) / 20)
        if sc.get("music_off_from") is not None:
            env[int((t0 + sc["music_off_from"]) * SR):int((t0 + sum(s["duration_s"] for s in sc["shots"])) * SR)] = 0
    for s, *_ in jobs if F.get("clip_sound") else []:        # muted unless the film asks for it (owner, 31 Dec 2026: only narration and music)
        if not s.get("clip") or (s.get("comic") or {}).get("freeze"):
            continue
        lead = min(.3, s["in"], s["_t"]); x = pcm(clips / f"{s['clip']}.mp4", tmp, s["in"] - lead, s["duration_s"] + lead + .3); a = int((s["_t"] - lead) * SR); x = x[:N - a].copy()
        x = np.clip(x * min(10 ** (-27 / 20) / rms(x), 8), -.25, .25); k = SR * 3 // 10     # the sound of neighbouring shots overlaps, so the bed never cuts out
        x[:k] *= np.linspace(0, 1, k)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]; am[a:a + len(x)] += x
    k = SR // 2; env = np.convolve(np.pad(env, (k // 2, k // 2), "edge"), np.ones(k) / k, "valid")[:N] if N < 1e5 else _smooth(env, k)
    if F.get("score"):
        M = score(F, {sc["scene_id"]: x for sc, x in marks}, N, tmp)
    else:
        M = looped(pcm(ROOT / F["music"]["file"], tmp, 0, t), N); M = M * 10 ** (F["music"]["db"] / 20) / rms(M)
    mu = M * env[:, None]; mu[-SR * 2:] *= np.linspace(1, 0, SR * 2)[:, None]
    mix = np.clip(vo + am + mu, -1, 1)
    with wave.open(str(tmp / "m.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(tmp / "m.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    ln = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}"
    ff("-f", "concat", "-safe", 0, "-i", tmp / "l", "-i", tmp / "m.wav", "-c:v", "copy", "-af", ln, "-ar", SR, "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart", out)
    print(json.dumps({"seconds": round(t, 2), "narration_free": round(1 - sum(b - a for a, b in spans) / t, 3), "voice_spans": [[round(a, 2), round(b, 2)] for a, b in spans]}))


def _smooth(e, k):
    c = np.cumsum(np.concatenate([np.full(k // 2, e[0]), e, np.full(k - k // 2, e[-1])], dtype=np.float64))
    return ((c[k:] - c[:-k]) / k)[:len(e)].astype(np.float32)


if __name__ == "__main__":
    main(*sys.argv[1:5])
