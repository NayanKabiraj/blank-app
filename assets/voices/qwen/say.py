"""Hindi narration with an original, designed voice (no real person): Qwen3-TTS, Hindi version. Open weights (Apache 2.0), no key, no login, runs on a processor (about 4 s of work per second of speech).

    pip install torch torchaudio qwen-tts soundfile
    python say.py VOICE lines.txt out.wav          VOICE = b1 (deep bass) | a1 (grave investigator) | c1 (detective baritone); one line of text per line

The three reference clips were made with Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign on 1 Jan 2027. A comma is a real pause for this model."""
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

REF = "रात के सन्नाटे में, इस पहाड़ पर कुछ चल रहा है। लोग उसका नाम तक नहीं लेते, और सुबह, एक घर ख़ाली मिलता है।"
voice, text, out = sys.argv[1:4]
m = Qwen3TTSModel.from_pretrained("viswamaicoe/Qwen3-TTS-12Hz-1.7B-Hindi", device_map="cuda:0" if torch.cuda.is_available() else "cpu", dtype=torch.bfloat16, attn_implementation="sdpa")
x, sr = sf.read(Path(__file__).parent / f"ref_{voice}.flac", dtype="float32")
p, parts = m.create_voice_clone_prompt(ref_audio=(x, sr), ref_text=REF), []
for i, t in enumerate(l.strip() for l in Path(text).read_text(encoding="utf-8").splitlines() if l.strip()):
    torch.manual_seed(7 + i)
    w, fs = m.generate_voice_clone(text=t, language="hindi", voice_clone_prompt=p, max_new_tokens=400)
    parts += [w[0], np.zeros(int(fs * .6), np.float32)]
    print(i + 1, round(len(w[0]) / fs, 2), flush=True)
sf.write(out, np.concatenate(parts), fs)
