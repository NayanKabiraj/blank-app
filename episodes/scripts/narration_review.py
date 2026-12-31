"""Narration reviewer (owner, 30 Dec 2026): run BEFORE recording and again on the recorded voice. A film is not built while it says FIX.

    python3 episodes/scripts/narration_review.py text  narration.json clips_job.json
    ASR_PY=<python with faster-whisper> python3 episodes/scripts/narration_review.py voice narration.json voice.mp4 durations.json

Text: length against the footage, silence, hook question, sentence length, banned words, repetition, links between lines, picture words, a picture and a source for every line, the fact reading.
Voice: pace, long gaps, clipping, level of every line, and the spoken words written down by a speech recogniser and compared with the script.
The last check is a reading by Claude: `review` in narration.json holds one note per line after comparing it with the book page; an empty note is a FIX.
"""
import difflib, json, os, re, subprocess, sys, unicodedata, wave
from collections import Counter
from pathlib import Path

WPS = 2.15                                          # Arjun, measured on 30 Dec 2026
BAN = ["जीवन चक्र", "प्रकृति क्रूर", "राजसी प्राणी", "आज हम", "दोस्तों", "circle of life", "nature is brutal", "majestic creature"]
SENSE = "धूप छाँव हवा धुआँ धुंध ठंडी तपती गरम चाँद अँधेरे अँधेरा रोशनी आवाज़ सन्नाटा चरमराया पत्ते पत्तों पत्ता पत्थरों घास झाड़ियों पसीना साँस गंध धूल पंजे दाँत दाँतों चूल्हों पगडंडी चढ़ाई जंगल नदी".split()
STOP = set("और है हैं का की के को से में पर ने वह यह एक उस इस उसे उसके उसकी उसका इसे इसी भी ही तो था थी थे हो कर जो जिस कि नहीं अब फिर दो अपने कोई हर बार बाघ आदमी गाँव रास्ते तक लिए पहले सिर्फ़ जाता जाते जाती रहा रहे रही आगे पीठ गुड़ बोरी बैल हल लकड़ी".split())
LINK = ("इसके", "पर ", "और ", "तभी", "अब ", "फिर", "इसी", "इतने", "लेकिन", "यह ", "वहीं", "कुछ ", "उसी", "कोई ", "इस ", "ऊपर", "बाघ ")
word = lambda t: re.findall(r"[\u0900-\u0963\u0966-\u097f]+", t)
sents = lambda t: [s for s in re.split(r"[।?]", t) if s.strip()]


def text(nar, clips):
    N, C = json.loads(Path(nar).read_text()), {p["name"].split("_")[1]: p for p in json.loads(Path(clips).read_text())["prompts"]}
    L, fix, warn = N["lines"], [], []
    n = [len(word(l["text"])) for l in L]; talk = sum(n) / WPS; foot = sum(C[s]["seconds"] for s in C if s[1:] != "00" or True)
    run = min(foot, talk / .72)
    print(f"{sum(n)} words, about {talk:.0f} s of voice, {foot} s of footage, silence {1 - talk / foot:.0%}")
    if talk > .75 * foot: fix.append(f"too dense: {talk:.0f} s of voice needs {talk / .75:.0f} s of pictures, there are {foot} s; cut about {int(sum(n) - .74 * foot * WPS)} words")
    t = 3
    for l, k in zip(L, n):
        if l["id"] == N["central_question"]:
            end = t + k / WPS * 1.15
            if "?" not in l["text"]: fix.append("the central question line has no question")
            if end > 45: fix.append(f"the question ends at {end:.0f} s, must be inside 45 s")
            print(f"hook question ends at about {end:.0f} s")
        t += k / WPS * 1.25
    seen, starts, prev = Counter(), Counter(), set()
    for l, k in zip(L, n):
        i, x = l["id"], l["text"]
        fix += [f"{i}: exclamation mark"] * ("!" in x) + [f"{i}: banned '{b}'" for b in BAN if b in x] + [f"{i}: Latin letters or digits: {m}" for m in re.findall(r"[A-Za-z0-9]+", x)]
        for s in sents(x):
            w = len(word(s)); starts[" ".join(word(s)[:2])] += 1
            if w > 24: fix.append(f"{i}: sentence of {w} words, split it: {s.strip()[:50]}")
        if not l.get("shots"): fix.append(f"{i}: no picture")
        miss = [s for s in l["shots"] if s not in C]
        if miss: fix.append(f"{i}: unknown picture {miss}")
        have = sum(C[s]["seconds"] for s in l["shots"] if s in C)
        if k / WPS > have: fix.append(f"{i}: {k / WPS:.1f} s of voice on {have} s of pictures")
        if not l.get("source"): fix.append(f"{i}: no source")
        if not N.get("review", {}).get(i): fix.append(f"{i}: not yet read against the book page")
        cur = {w for w in word(x) if w not in STOP}
        if prev and not x.startswith(LINK) and not (cur & prev): warn.append(f"{i}: no link with the line before it")
        prev = cur; seen.update(cur)
        if not any(w in SENSE for w in word(x)): warn.append(f"{i}: nothing to see, hear or feel in the words")
        if re.search(r"(था|थी|थे)।", x): warn.append(f"{i}: past tense in a present-tense telling")
    warn += [f"'{w}' is used in {c} lines" for w, c in seen.items() if c > 3] + [f"{c} sentences start with '{w}'" for w, c in starts.items() if c > 2]
    return fix, warn


def norm(s):
    s = unicodedata.normalize("NFD", s).replace("\u093c", ""); s = unicodedata.normalize("NFC", s)
    return re.sub(r"[^\u0900-\u097f ]", "", s.replace("ँ", "ं").replace("।", " ")).split()


ASR = """
import sys, json, wave
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[1], device="cpu", compute_type="int8", cpu_threads=4)
out = []
for f in sys.argv[2:]:
    w = wave.open(f); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    seg, _ = m.transcribe(x, language="hi", beam_size=2, condition_on_previous_text=False, vad_filter=False)
    out.append(" ".join(s.text for s in seg))
print(json.dumps(out, ensure_ascii=False))
"""


def voice(nar, mp4, dur):
    import numpy as np, tempfile
    N, D, fix, warn = json.loads(Path(nar).read_text()), json.loads(Path(dur).read_text()), [], []
    L = N["lines"]; tmp = Path(tempfile.mkdtemp()); w0 = tmp / "a.wav"
    if len(L) != len(D): return [f"{len(L)} lines but {len(D)} recordings"], []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-vn", "-ac", "1", "-ar", "16000", str(w0)], check=True)
    with wave.open(str(w0)) as w: a = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.
    if (np.abs(a) > .999).sum() > 20: fix.append("the voice clips")
    if abs(len(a) / 16000 - sum(D)) > 1.5: fix.append(f"recording {len(a) / 16000:.1f} s, line lengths add up to {sum(D):.1f} s")
    t, lv, files = 0, [], []
    for l, d in zip(L, D):
        x = a[int(t * 16000):int((t + d) * 16000)]; t += d; f = tmp / f"{l['id']}.wav"; files.append(str(f))
        with wave.open(str(f), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes((x * 32767).astype(np.int16).tobytes())
        e = np.sqrt((x[:len(x) // 800 * 800].reshape(-1, 800) ** 2).mean(1)); on = np.where(e > .008)[0]
        if not len(on): fix.append(f"{l['id']}: silent"); lv.append(0); continue
        gap = max(np.diff(on), default=1) * .05; pace = len(word(l["text"])) / ((on[-1] - on[0] + 1) * .05); lv.append(20 * np.log10(e[e > .008].mean()))
        if gap > 1.6: warn.append(f"{l['id']}: a gap of {gap:.1f} s inside the line")
        if not 1.6 <= pace <= 3.0: warn.append(f"{l['id']}: pace {pace:.1f} words a second")
    m = float(np.median(lv)); warn += [f"{l['id']}: {v - m:+.1f} dB against the other lines" for l, v in zip(L, lv) if abs(v - m) > 3]
    py = os.environ.get("ASR_PY")
    if not py: return fix + ["spoken words NOT checked (set ASR_PY)"], warn
    (tmp / "asr.py").write_text(ASR)
    listen = lambda model, fs: json.loads(subprocess.run([py, str(tmp / "asr.py"), model, *fs], capture_output=True, text=True, check=True).stdout.strip().splitlines()[-1])
    like = lambda l, h: difflib.SequenceMatcher(None, "".join(norm(l["text"])), "".join(norm(h)), autojunk=False).ratio()
    loop = lambda h: any(a == b == c for a, b, c in zip(norm(h), norm(h)[1:], norm(h)[2:]))
    heard = listen("small", files); again = [i for i, h in enumerate(heard) if loop(h) or like(L[i], h) < .82]        # the small model sometimes loops: a stronger one hears those lines again
    for i, h in zip(again, listen("medium", [files[i] for i in again]) if again else []):
        print(f"{L[i]['id']} heard a second time by the stronger recogniser")
        if like(L[i], h) > like(L[i], heard[i]) or loop(heard[i]): heard[i] = h
    for l, h in zip(L, heard):
        s, q = norm(l["text"]), norm(h); r = difflib.SequenceMatcher(None, "".join(s), "".join(q), autojunk=False).ratio()
        odd = [f"{' '.join(s[i:j])} → {' '.join(q[k:m2]) or '(not heard)'}" for op, i, j, k, m2 in difflib.SequenceMatcher(None, s, q, autojunk=False).get_opcodes() if op != "equal" and difflib.SequenceMatcher(None, "".join(s[i:j]), "".join(q[k:m2])).ratio() < .5]
        print(f"{l['id']} heard {r:.0%}", "| " + "; ".join(odd[:5]) if odd else "")
        if r < .70: fix.append(f"{l['id']}: only {r:.0%} of the line was understood, listen to it: {h[:80]}")
    return fix, warn


if __name__ == "__main__":
    fix, warn = (text if sys.argv[1] == "text" else voice)(*sys.argv[2:])
    print(*[f"FIX  {x}" for x in fix], *[f"look {x}" for x in warn], sep="\n"); print("NARRATION OK" if not fix else f"NOT READY: {len(fix)} to fix")
    raise SystemExit(bool(fix))
