import json

from shorts import titles
from shorts.videoexpress import plan


def test_norm_ignores_hashtags_case_and_punctuation():
    assert titles.norm("Kitchen Tips | रसोई #a #b") == titles.norm("kitchen tips - रसोई")


def test_duplicate_title_is_refused(tmp_path):
    (tmp_path / "titles_used.json").write_text(json.dumps(["रसोई के 5 बचत वाले नुस्खे | Kitchen Tips in Hindi"]), encoding="utf-8")
    job = {"upload": {"title": "रसोई के 5 बचत वाले नुस्खे | Kitchen Tips in Hindi #x #y"}}
    assert titles.problems(job, root=tmp_path)
    assert not titles.problems({"upload": {"title": "लहसुन झटपट छीलने का तरीका | 5 नुस्खे"}}, root=tmp_path)
    assert titles.problems({"upload": {"title": "Fresh new title"}}, also=["fresh NEW title!"], root=tmp_path)


def _job(first):
    sc = lambda n: {"image_prompt": "a", "video_prompt": "b", "narration": n, "seconds": 10, "transition": "cut"}
    return {"channel": "storybook", "scenes": [sc(first), sc("दो")]}


def test_storysutra_first_line_must_be_a_promise_or_surprise():
    def bad(first):
        return [p for p in plan.validate(_job(first)) if "first narration line" in p]
    assert bad("आज हम एक कहानी सुनेंगे।")
    assert bad("नमस्ते दोस्तों, आज कुछ नया है!")
    assert bad("एक छोटी कहानी जो सब जानते हैं।")
    assert not bad("क्या आप जानते हैं, लहसुन चुटकी में छिलता है?")
    assert not bad("रसोई की 5 आदतें, जो खाना बचाती हैं!")
