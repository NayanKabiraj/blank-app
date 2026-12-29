"""Long-form documentaries: Rupkothar Rannaghor (owner, 13 Dec 2026: Bengali food-history films, 8-10 min, two a week) and
StorySutra (owner, 14 Dec 2026: Hindi history documentaries, about 15 min, two a week; written by shorts/histdoc.py).

The pictures are VideoExpress image-to-video clips (clips_only jobs, 16:9, 10 s each) and the narrator is Videosly
(one line per scene, so its scene list gives every line's exact length). This module cuts the film itself:

- every clip is stretched to its line so it never holds a frozen frame (owner: "clips get stuck before the next one");
- every shot gets a visible push-in, pull-out or pan (owner: "I don't see the pan/zoom effect");
- 0.6 s crossfades centred on each new line, Bengali labels and a title card (libass, so the script is shaped correctly);
- a 20 s end screen with room for YouTube's end cards, chapters from the exact line starts.

    python -m shorts.docfilm check   jobs/rupkotha-doc/<film>/film.json
    python -m shorts.docfilm build   jobs/rupkotha-doc/<film>/film.json out.mp4
    python -m shorts.docfilm publish jobs/rupkotha-doc/<film>/film.json out.mp4 [channel]
    python -m shorts.docfilm thumbnail jobs/rupkotha-doc/<film>/film.json <video_id> [channel]   (set it later, e.g. after channel verification)

film.json: {"title", "description", "tags": [5-8], "lang", "privacy", "topic", "narration": [Videosly mp4 links in order],
"durations": [seconds per line], "beats": [{"clip": url, "text": line, "chapter": str|null, "label": str|null}],
"title_card": str, "motion": "none" (optional: no zoom/pan added), "end": {"clip": url, "channel": str, "line": str}, "thumbnail": "thumbnail.jpg", "sources": [str]}
No video is committed (rule 41): the film is built on the runner and uploaded from there.
"""
from __future__ import annotations

import datetime as dt
import json
import time
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

REPO = Path(__file__).resolve().parent.parent
T = 0.6                       # crossfade
END = 20.0                    # end screen
W, H, FPS = 1920, 1080, 30
CLIP_PREFIX = "https://raw.githubusercontent.com/NayanKabiraj/blank-app/videoexpress-out/"
VOICE_PREFIX = "https://assets.videosly.ai/"
HISTORY = Path("data/docfilm/history.json")
FONTS = {"bn": ("Noto Serif Bengali", "Noto Sans Bengali"), "hi": ("Noto Serif Devanagari", "Noto Sans Devanagari")}
TEXT = {
    "bn": {"chapters": "অধ্যায়:", "sources": "তথ্যসূত্র: ", "ai": "ভয়েসওভারে এআই কণ্ঠ এবং এআই-তে তৈরি ছবি ব্যবহার করা হয়েছে।"},
    "hi": {"chapters": "अध्याय:", "sources": "स्रोत: ", "ai": "इस वीडियो में एआई आवाज़ और एआई से बनी ऐतिहासिक चित्रकारी का उपयोग किया गया है; चित्र कलात्मक पुनर्निर्माण हैं, असली तस्वीरें नहीं।"},
}
STYLES = [
    "Style: navy,Noto Serif Bengali,38,&H00FFFFFF,&H00FFFFFF,&H00602A1B,&H80000000,1,0,0,0,100,100,0,0,3,10,2,8,30,30,40,1",
    "Style: red,Noto Serif Bengali,38,&H00FFFFFF,&H00FFFFFF,&H00202090,&H80000000,1,0,0,0,100,100,0,0,3,10,2,8,30,30,40,1",
    "Style: title,Noto Serif Bengali,60,&H0000D7FF,&H00FFFFFF,&H00101010,&H80000000,1,0,0,0,100,100,0,0,1,5,3,2,40,40,80,1",
    "Style: ch,Noto Serif Bengali,64,&H0000D7FF,&H00FFFFFF,&H00101010,&H80000000,1,0,0,0,100,100,0,0,1,5,3,8,40,40,60,1",
    "Style: sub,Noto Sans Bengali,40,&H00FFFFFF,&H00FFFFFF,&H001C1CD8,&H00000000,1,0,0,0,100,100,0,0,3,10,0,8,40,40,160,1",
]


def load(path) -> dict:
    film = json.loads(Path(path).read_text(encoding="utf-8"))
    tempo = float(film.get("voice_tempo", 1.0))        # owner, 27 Dec 2026: "slow down the narration a bit more" (0.92 = 8% slower)
    if tempo != 1.0 and not film.get("_tempo_applied"):
        film["durations"] = [x / tempo for x in film["durations"]]       # the Videosly line lengths, stretched the same way as the voice
        film["_tempo_applied"] = True
    return film


def check(film: dict) -> list[str]:
    out = []
    for k in ("title", "description", "narration", "durations", "beats", "title_card", "end"):
        if not film.get(k):
            out.append(f"{k} is required")
    if out:
        return out
    if not 5 <= len(film.get("tags") or []) <= 8:
        out.append("5-8 tags (rule 12)")
    if len(film["title"]) > 100:
        out.append("title is over 100 characters")
    if film.get("privacy", "public") not in ("public", "private"):
        out.append("privacy must be public or private")
    if len(film["durations"]) != len(film["beats"]):
        out.append(f"{len(film['durations'])} durations for {len(film['beats'])} beats")
    if any(not 2 <= d <= 15 for d in film["durations"]):
        out.append("every line lasts 2-15 s (a clip is 10 s; longer lines need splitting)")
    for u in film["narration"]:
        if not (u.startswith(VOICE_PREFIX) and u.endswith(".mp4")):
            out.append(f"narration must be a Videosly mp4 link: {u}")
    for i, b in enumerate(film["beats"], 1):
        if not str(b.get("clip", "")).startswith(CLIP_PREFIX):
            out.append(f"beat {i}: clip must be a videoexpress-out link")
        if not (b.get("text") or "").strip():
            out.append(f"beat {i}: text (the narration line) is required")
    if not str(film["end"].get("clip", "")).startswith(CLIP_PREFIX):
        out.append("end.clip must be a videoexpress-out link")
    m = film.get("music")
    if m:
        if not (REPO / str(m.get("file", ""))).is_file():
            out.append(f"music file not found: {m.get('file')}")
        if not 0 < float(m.get("volume", 0)) <= 0.4:
            out.append("music volume must be above 0 and at most 0.4 (the narration must stay audible)")
    ca = film.get("clip_audio")
    if ca and not 0 < float(ca.get("volume", 0.07)) <= 0.15:
        out.append("clip_audio volume must be above 0 and at most 0.15 (the narration must stay audible)")
    chapters = chapter_lines(film)
    if len(chapters) < 3 or not chapters[0].startswith("0:00 "):
        out.append("at least 3 chapters, the first on beat 1 (YouTube shows chapters only then)")
    return out


def starts(film: dict) -> list[float]:
    d = film["durations"]
    return [round(sum(d[:i]), 3) for i in range(len(d))]


def chapter_lines(film: dict) -> list[str]:
    S, out = starts(film), []
    for i, b in enumerate(film["beats"]):
        if b.get("chapter"):
            t = int(S[i])
            out.append(f"{t // 60}:{t % 60:02d} {b['chapter']}")
    return out


def description(film: dict) -> str:
    t = TEXT.get(film.get("lang", "bn"), TEXT["bn"])
    parts = [film["description"].strip(), t["chapters"] + "\n" + "\n".join(chapter_lines(film))]
    if film.get("sources"):
        parts.append(t["sources"] + "; ".join(film["sources"]))
    parts.append(t["ai"])
    return "\n\n".join(parts)[:4900]


def _ts(x: float) -> str:
    h, x = divmod(x, 3600)
    m, s = divmod(x, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def _ass(events: list[str], lang: str = "bn") -> str:
    serif, sans = FONTS.get(lang, FONTS["bn"])
    styles = [st.replace("Noto Serif Bengali", serif).replace("Noto Sans Bengali", sans) for st in STYLES]
    head = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1280", "PlayResY: 720", "", "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
            *styles, "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    return "\n".join(head + events) + "\n"


def motion(i: int, L: float) -> str:
    """zoompan on a 1.5x upscale (smooth): push-in, pull-out, pan right, pan left in turn."""
    n = max(int(L * FPS), 1)
    z0, z1 = [(1.0, 1.18), (1.18, 1.0), (1.14, 1.14), (1.14, 1.14)][i % 4]
    cx, cy = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    if i % 4 == 2:
        cx = f"(iw-iw/zoom)*on/{n}"
    if i % 4 == 3:
        cx = f"(iw-iw/zoom)*(1-on/{n})"
    return f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='{cx}':y='{cy}':d=1:s={W}x{H}:fps={FPS}"


def _ff(*args):
    for attempt in range(6):                    # raw.githubusercontent.com answers 429 under load (24 Dec 2026): wait and retry
        try:
            subprocess.check_call(["ffmpeg", "-v", "error", "-y", *map(str, args)])
            return
        except subprocess.CalledProcessError:
            if attempt == 5:
                raise
            print(f"ffmpeg failed (attempt {attempt + 1}), retrying", flush=True)
            time.sleep(30 * (attempt + 1))


def clip_seconds(url: str) -> float:
    """Length of a clip (ffprobe, also over http); 10 s when it cannot be read (every VideoExpress image clip is 10 s)."""
    try:
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", url], capture_output=True, text=True, timeout=120).stdout.strip())
    except Exception:  # noqa: BLE001
        return 10.0


def slow_factor(url: str, L: float, slow: float) -> float:
    return max(slow, L / max(clip_seconds(url) - 0.1, 1.0))      # slow the clip just enough that it lasts the whole line (text-to-video clips are 6-10 s)


def segment_audio(url: str, L: float, f: float, out: Path) -> Path:
    """The clip's own sound (film.json `clip_audio`), slowed like its picture and cut to L seconds; silence when the clip has no sound."""
    try:
        _ff("-i", url, "-vn", "-ac", "2", "-ar", "48000", "-af", f"atempo={1 / f:.4f},apad,atrim=0:{L:.3f},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.3,afade=t=out:st={max(L - 0.4, 0):.2f}:d=0.4", "-c:a", "pcm_s16le", out)
    except subprocess.CalledProcessError:
        _ff("-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{L:.3f}", "-c:a", "pcm_s16le", out)
    return out


def segment(i: int, url: str, L: float, out: Path, static: bool = False, slow: float = 1.0) -> Path:
    f = slow_factor(url, L, slow)
    # static: film.json "motion": "none" (owner, 20 Dec 2026, CuriousLoop: no zoom or pan added in the cut)
    mv = f"scale={W}:{H}" if static else f"scale={W * 3 // 2}:{H * 3 // 2},{motion(i, L)}"
    vf = (f"setpts=PTS*{f:.4f},fps={FPS},{mv},"
          f"trim=duration={L:.3f},setpts=PTS-STARTPTS,format=yuv420p")
    _ff("-i", url, "-an", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", out)
    return out


def _loop_bed(src: Path, dur: float, work: Path, xf: float = 6.0) -> Path:
    """The music bed repeated, with crossfaded seams, until it covers `dur` seconds (a 3 min track under a 9 min film
    used to stop after the first pass: owner, 27 Dec 2026)."""
    import math
    length = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
                                  capture_output=True, text=True).stdout.strip())
    if length >= dur:
        return src
    n = 1 + math.ceil((dur - length) / (length - xf))
    out = work / "bed_loop.wav"
    fc, prev = [], "[0:a]"
    for k in range(1, n):
        fc.append(f"{prev}[{k}:a]acrossfade=d={xf}:c1=tri:c2=tri[b{k}]")
        prev = f"[b{k}]"
    _ff(*sum((["-i", str(src)] for _ in range(n)), []), "-filter_complex", ";".join(fc), "-map", prev, "-ac", "2", "-ar", "48000", out)
    return out


def build(film: dict, out: str | Path, work: Path | None = None) -> Path:
    problems = check(film)
    if problems:
        raise ValueError("; ".join(problems))
    work = Path(work or tempfile.mkdtemp(prefix="docfilm_"))
    work.mkdir(parents=True, exist_ok=True)
    d, S, beats = film["durations"], starts(film), film["beats"]
    total = sum(d)
    segs, ca_parts = [], []
    cam = film.get("clip_audio")                                  # {"volume": 0.07}: the clips' own sound (water, wind, birds) mixed far under the narration
    for i, b in enumerate(beats):
        L = d[i] + (T / 2 if i == 0 else T * 1.5 if i == len(d) - 1 else T)
        segs.append(segment(i, b["clip"], L, work / f"s{i:02d}.mp4", film.get("motion") == "none", float(film.get("slowmo", 1.0))))
        if cam:
            ca_parts.append(segment_audio(b["clip"], d[i], slow_factor(b["clip"], L, float(film.get("slowmo", 1.0))), work / f"a{i:02d}.wav"))
        print(f"segment {i + 1}/{len(beats)}", flush=True)
    end = film["end"]
    (work / "end.ass").write_text(_ass([
        f"Dialogue: 0,{_ts(0.4)},{_ts(END)},ch,,0,0,0,,{{\\fad(500,0)}}{end.get('channel', '')}",
        f"Dialogue: 0,{_ts(0.9)},{_ts(END)},sub,,0,0,0,,{{\\fad(500,0)}}{end.get('line', '')}"], film.get("lang", "bn")), encoding="utf-8")
    zoom_end = (f"scale={W}:{H}" if film.get("motion") == "none" else
                f"scale={W * 3 // 2}:{H * 3 // 2},zoompan=z='1.05+0.08*on/{int(END * FPS)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}")
    vf = (f"setpts=PTS*2.1,fps={FPS},{zoom_end},boxblur=6:1,eq=brightness=-0.12,"
          f"trim=duration={END},setpts=PTS-STARTPTS,ass={work / 'end.ass'},format=yuv420p")
    _ff("-i", end["clip"], "-an", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", work / "end.mp4")
    segs.append(work / "end.mp4")
    events, k = [f"Dialogue: 0,{_ts(0.3)},{_ts(4.8)},title,,0,0,0,,{{\\fad(300,400)}}{film['title_card']}"], 0
    for i, b in enumerate(beats):
        if b.get("label") and i > 0:
            t = S[i] + 0.5
            events.append(f"Dialogue: 0,{_ts(t)},{_ts(t + 4.0)},{['navy', 'red'][k % 2]},,0,0,0,,{{\\fad(350,350)}}{b['label']}")
            k += 1
    (work / "labels.ass").write_text(_ass(events, film.get("lang", "bn")), encoding="utf-8")
    voice = work / "voice.wav"
    parts = []
    for j, u in enumerate(film["narration"]):
        p = work / f"v{j}.wav"
        _ff("-i", u, "-vn", "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", p)
        parts.append(p)
    _ff(*sum((["-i", p] for p in parts), []), "-filter_complex", "".join(f"[{j}:a]" for j in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1",
        "-c:a", "pcm_s16le", voice)
    if float(film.get("voice_tempo", 1.0)) != 1.0:        # slower narration without a pitch change (atempo)
        slowed = work / "voice_slow.wav"
        _ff("-i", voice, "-filter:a", f"atempo={float(film['voice_tempo'])}", "-c:a", "pcm_s16le", slowed)
        voice = slowed
    got = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(voice)]))
    if abs(got - total) > 1.5:
        raise ValueError(f"the narration lasts {got:.1f} s but the line durations add up to {total:.1f} s: re-read the Videosly scene list")
    # Chunked cross-fades (24 Dec 2026): one xfade chain over 139 inputs exhausted the runner (shutdown signal, twice), so the segments are
    # joined in groups of CH into intermediate files first; the groups are then cross-faded with the same global offsets.
    n, CH = len(segs), 12

    def _off(i: int) -> float:
        return S[i] - T / 2 if i < len(d) else total + T / 2

    chunks = []
    for a in range(0, n, CH):
        b = min(a + CH, n)
        if b - a == 1:
            chunks.append((_off(a) if a else 0.0, segs[a]))
            continue
        origin = _off(a) if a else 0.0
        fcc, prev = [], "[0:v]"
        for j in range(1, b - a):
            fcc.append(f"{prev}[{j}:v]xfade=transition=fade:duration={T}:offset={_off(a + j) - origin:.3f}[y{j}]")
            prev = f"[y{j}]"
        cf = work / f"chunk{a:03d}.mp4"
        _ff(*sum((["-i", sg] for sg in segs[a:b]), []), "-filter_complex", ";".join(fcc), "-map", prev, "-an",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", cf)
        chunks.append((origin, cf))
        print(f"chunk {a // CH + 1}/{(n + CH - 1) // CH}", flush=True)
    fc, prev = [], "[0:v]"
    for k in range(1, len(chunks)):
        fc.append(f"{prev}[{k}:v]xfade=transition=fade:duration={T}:offset={chunks[k][0]:.3f}[x{k}]")
        prev = f"[x{k}]"
    mus = film.get("music")
    fc.append(f"{prev}ass={work / 'labels.ass'}[vo]")
    mix = [f"[{len(chunks)}:a]"]
    dur = total + END
    if mus:          # owner's music bed (26 Dec 2026): mixed under the narration BEFORE loudnorm, so its level relative to the voice is the one the samples had
        fc.append(f"[{len(chunks) + 1}:a]atrim=0:{dur:.2f},asetpts=PTS-STARTPTS,volume={float(mus['volume'])},afade=t=in:st=0:d={float(mus.get('fade_in', 3))},"
                  f"afade=t=out:st={dur - float(mus.get('fade_out', 4)):.2f}:d={float(mus.get('fade_out', 4))}[mus]")
        mix.append("[mus]")
    camb = None
    if cam:          # owner, 29 Dec 2026: the text-to-video clips carry their own sound; it stays far below the narration (default 0.07)
        camb = work / "clip_audio.wav"
        _ff(*sum((["-i", str(p)] for p in ca_parts), []), "-filter_complex", "".join(f"[{j}:a]" for j in range(len(ca_parts))) + f"concat=n={len(ca_parts)}:v=0:a=1", "-c:a", "pcm_s16le", camb)
        ci = len(chunks) + 1 + (1 if mus else 0)
        fc.append(f"[{ci}:a]atrim=0:{dur:.2f},asetpts=PTS-STARTPTS,volume={float(cam.get('volume', 0.07))}[cam]")
        mix.append("[cam]")
    if len(mix) > 1:
        fc.append("".join(mix) + f"amix=inputs={len(mix)}:duration=longest:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,apad[ao]")
    else:
        fc.append(f"[{len(chunks)}:a]loudnorm=I=-16:TP=-1.5:LRA=11,apad[ao]")
    _ff(*sum((["-i", cf] for _, cf in chunks), []), "-i", voice, *(["-i", str(_loop_bed(REPO / mus["file"], total + END, work))] if mus else []), *(["-i", str(camb)] if camb else []),
        "-filter_complex", ";".join(fc), "-map", "[vo]", "-map", "[ao]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
        "-t", f"{total + END:.2f}", out)
    return Path(out)


def qa(video: Path) -> dict:
    """Frozen stretches (>= 0.5 s) and loudness of the finished film."""
    log = subprocess.run(["ffmpeg", "-v", "info", "-i", str(video), "-vf", "scale=320:-1,freezedetect=n=0.001:d=0.5", "-af", "volumedetect",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    freezes = [ln.split("freeze_start: ")[1].strip() for ln in log.splitlines() if "freeze_start" in ln]
    mean = next((ln.split("mean_volume: ")[1] for ln in log.splitlines() if "mean_volume" in ln), "?")
    return {"freezes": freezes, "mean_volume": mean}


def publish(film: dict, video: Path, channel: str = "account2", film_dir: Path | None = None) -> dict:
    from . import schedule, upload
    privacy = film.get("privacy", "public")
    slot = schedule.publish_at(privacy, channel, short=False)
    script = SimpleNamespace(title=film["title"], description=film["description"], tags=list(film["tags"]))
    thumb = (film_dir / film["thumbnail"]) if film_dir and film.get("thumbnail") else None
    vid = upload.upload(Path(video), script, film.get("lang", "bn"), short=False, description=description(film),
                        privacy=privacy, thumbnail=thumb, synthetic=True, channel=channel)
    res = {"video_id": vid, "url": f"https://youtube.com/watch?v={vid}", "channel": channel, "release": slot.isoformat() if slot else None}
    HISTORY.parent.mkdir(parents=True, exist_ok=True)
    hist = json.loads(HISTORY.read_text(encoding="utf-8")) if HISTORY.exists() else []
    hist.append({"date": dt.date.today().isoformat(), "topic": film.get("topic", ""), "title": film["title"], **res})
    HISTORY.write_text(json.dumps(hist, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return res


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in ("check", "build", "publish", "thumbnail"):
        print(__doc__)
        return 2
    path = Path(argv[1])
    film = load(path)
    if argv[0] == "check":
        problems = check(film)
        print("\n".join(f"PROBLEM: {p}" for p in problems) or f"FILM OK: {len(film['beats'])} lines, {sum(film['durations']) + END:.0f} s with the end screen")
        print("\n".join(chapter_lines(film)))
        return 1 if problems else 0
    if argv[0] == "build":
        out = build(film, argv[2])
        print(json.dumps(qa(out)))
        return 0
    if argv[0] == "thumbnail":
        from googleapiclient.discovery import build as gbuild
        from . import upload, ytauth
        creds = ytauth.credentials(film.get("lang", "bn"), upload.SCOPES, argv[3] if len(argv) > 3 else "account2")
        yt = gbuild("youtube", "v3", credentials=creds, cache_discovery=False)
        ok = upload.set_thumbnail(yt, argv[2], path.parent / film["thumbnail"])
        print(json.dumps({"video_id": argv[2], "thumbnail_set": ok}))
        return 0 if ok else 1
    print(json.dumps(publish(film, Path(argv[2]), argv[3] if len(argv) > 3 else "account2", path.parent), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
