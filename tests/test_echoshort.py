from shorts import echoshort


FILM = {"durations": [5.0] * 48}


def test_locate_gives_part_start_and_duration():
    assert echoshort.locate(FILM, 0) == (0, 0.0, 5.0)
    assert echoshort.locate(FILM, 17) == (1, 5.0, 5.0)
    assert echoshort.locate(FILM, 47) == (2, 75.0, 5.0)


def test_check_needs_the_film_link_and_a_short_title():
    spec = {"lines": [{"i": 0}, {"i": 1}, {"i": 2}], "title": "x" * 70, "description": "no link"}
    out = echoshort.check(spec, FILM)
    assert any("65" in p for p in out) and any("link" in p for p in out)
    spec = {"lines": [{"i": 0}, {"i": 1}, {"i": 2}], "title": "ok", "description": "https://youtu.be/abc"}
    assert echoshort.check(spec, FILM) == []
