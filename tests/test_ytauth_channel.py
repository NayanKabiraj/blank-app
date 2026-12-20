from shorts import ytauth


def test_wrong_channel_refused(monkeypatch, tmp_path):
    monkeypatch.setattr(ytauth, "CHANNEL_IDS_FILE", tmp_path / "ids.json")
    assert ytauth.check_channel("storybook", "UCother", "Rupkothar")
    assert ytauth.check_channel("storybook", ytauth.EXPECTED_CHANNEL_IDS["storybook"], "Rasoi") == ""


def test_same_channel_for_two_keys_refused(monkeypatch, tmp_path):
    f = tmp_path / "ids.json"
    f.write_text('{"storybook": {"id": "UC1", "title": "A"}}')
    monkeypatch.setattr(ytauth, "CHANNEL_IDS_FILE", f)
    monkeypatch.setattr(ytauth, "EXPECTED_CHANNEL_IDS", {})
    assert ytauth.check_channel("account2", "UC1", "A")
    assert ytauth.check_channel("account2", "UC2", "B") == ""
