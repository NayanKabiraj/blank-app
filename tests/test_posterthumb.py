from PIL import Image

from shorts import posterthumb


def test_language_swap_renders_hindi_title_and_english_line(tmp_path):
    frame = tmp_path / "frame.png"
    Image.new("RGB", (1280, 720), (60, 90, 50)).save(frame)
    out = tmp_path / "a.jpg"
    cfg = {"swap": True, "a": "ठाक", "b": "आदमख़ोर", "tagline": "64 मौतें? गिनती विवादित है", "hindi": "The Thak Man-Eating Tigress", "chip": "कुमाऊँ | 1938"}
    posterthumb.render(str(frame), str(out), cfg)
    assert Image.open(out).size == (1280, 720)
    again = tmp_path / "b.jpg"
    posterthumb.render(str(out), str(again), dict(cfg, from_poster=True, keep_from=730))
    assert Image.open(again).size == (1280, 720)


def test_mixed_runs_split_ascii_from_devanagari():
    assert posterthumb._runs("64 मौतें?") == [("64 ", True), ("मौतें", False), ("?", True)]
