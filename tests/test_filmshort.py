from shorts import filmshort as f


def test_captions_follow_the_voice_sentence_by_sentence():
    film = {"beats": [{"text": "पहला वाक्य है। दूसरा, थोड़ा लंबा वाक्य है?", "voice": [0.5, 6.0]}], "durations": [8.0]}
    c = f.captions(film, 0, 8.0)
    assert len(c) == 2 and c[0][1] == 0 and c[-1][2] == 8.0 and c[0][2] == c[1][1] and 0.5 < c[0][2] < 4


def test_framing_covers_every_shot_and_stays_inside_the_picture():
    g = f.framing({"shots": [[2, 0.05, 0.316], [3, 0.95, 0.9]]}, 5)
    assert "split=2" in g and "concat=n=2" in g and "iw*0.0000" in g and "iw*0.1000" in g
