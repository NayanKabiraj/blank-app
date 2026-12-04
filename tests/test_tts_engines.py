from pathlib import Path

from shorts import config, tts


def test_english_is_strictly_edge_andrew_with_no_fallback(monkeypatch, tmp_path):
    monkeypatch.delenv("SHORTS_FAKE_TTS", raising=False)
    monkeypatch.setattr(config, "EN_VOICE", "edge:en-US-AndrewNeural")
    seen = {}
    monkeypatch.setattr(tts, "_edge", lambda text, out, scale: seen.setdefault("edge", scale) or 1.5)
    monkeypatch.setattr(tts, "_piper", lambda *a: (_ for _ in ()).throw(AssertionError("Piper must never voice English")))
    assert tts.synthesize("hi", tmp_path / "a.wav", "en", 1.1) == 1.1
    assert seen["edge"] == 1.1                      # no Piper pace correction applied to the edge voice

    def boom(*a):
        raise RuntimeError("offline")
    monkeypatch.setattr(tts, "_edge", boom)
    try:
        tts.synthesize("hi", tmp_path / "b.wav", "en")
    except RuntimeError:
        pass
    else:
        raise AssertionError("a failing English voice must fail the run, not switch voices")


def test_default_voice_is_chatterbox_for_both_languages(monkeypatch, tmp_path):
    monkeypatch.delenv("SHORTS_FAKE_TTS", raising=False)
    assert config.TTS_ENGINE == "chatterbox" and config.EN_VOICE == "chatterbox"
    assert (config.CHATTERBOX_EXAGGERATION, config.CHATTERBOX_CFG) == (0.4, 0.5)          # the "calm" setting
    seen = []
    monkeypatch.setattr(tts, "_chatterbox", lambda text, out, lang, scale: seen.append(lang) or 3.0)
    monkeypatch.setattr(tts, "_piper", lambda *a: 99.0)                                    # never reached: no fallback voice
    assert config.CHATTERBOX_PACE == 1.20                                                  # a bit slower than the raw voice (owner, 4 Dec 2026)
    assert tts.synthesize("Hello there", tmp_path / "e.wav", "en") == 3.0
    assert tts.synthesize("नमस्ते", tmp_path / "h.wav", "hi") == 3.0
    assert seen == ["en", "hi"]


def test_hindi_stays_on_piper_pratham(monkeypatch, tmp_path):
    monkeypatch.delenv("SHORTS_FAKE_TTS", raising=False)
    monkeypatch.setattr(config, "TTS_ENGINE", "piper")                                     # the old voices stay available behind TTS_ENGINE=piper
    monkeypatch.setattr(tts, "_piper", lambda *a: 4.0)
    assert tts.synthesize("नमस्ते", tmp_path / "h.wav", "hi") == 4.0
    assert config.VOICES["hi"] == "hi_IN-pratham-medium" or "PIPER_VOICE_HI" in __import__("os").environ
