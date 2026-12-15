import shutil
import subprocess

import pytest

from shorts import hookart


def test_hook_art_is_a_transparent_full_frame_picture(tmp_path):
    from PIL import Image
    p = hookart.render("গরম ভোগের খিচুড়ি!", tmp_path / "h.png")
    im = Image.open(p)
    assert im.size == (1080, 1920) and im.mode == "RGBA"
    a = im.getchannel("A")
    assert a.getpixel((5, 5)) == 0                      # transparent corner: the video shows through
    assert a.getbbox()[1] < 500 and a.getbbox()[3] > 1400   # label/title at the top, ribbon low in the frame


def test_build_puts_the_hook_on_the_first_frame(tmp_path):
    if not shutil.which("ffmpeg"):
        pytest.skip("no ffmpeg")
    from shorts import recipecard
    from PIL import Image
    src, out = tmp_path / "s.mp4", tmp_path / "o.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=0x224422:s=1080x1920:d=6:r=25", "-f", "lavfi", "-i", "sine=f=300:d=6", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(src)], check=True)
    job = {"hook": {"text": "গরম খিচুড়ি!"}, "card": {"title": "t", "ingredients": ["a"], "steps": ["b"]}, "durations": [3.0, 3.0],
           "scenes": [{"overlay": ["a"]}]}
    recipecard.build(job, src, out)
    f0, f5 = tmp_path / "f0.png", tmp_path / "f5.png"
    for t, f in ((0.0, f0), (4.0, f5)):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", str(out), "-frames:v", "1", str(f)], check=True)
    pix0 = Image.open(f0).convert("RGB").getpixel((540, 1400))     # inside the red ribbon at the start
    assert pix0[0] > 150 and pix0[1] < 90 and pix0[2] < 90
    assert Image.open(f5).convert("RGB").getpixel((540, 1400))[0] < 90   # gone by 4 s
