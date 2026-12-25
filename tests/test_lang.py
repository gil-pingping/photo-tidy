from subprocess import CompletedProcess

import pytest

from photo_tidy import lang


@pytest.mark.parametrize("languages, expected", [
    ('(\n    "ko-KR",\n    "en-KR"\n)\n', "ko"),
    ('(\n    "en-US",\n    "ko-KR"\n)\n', "en"),  # only the first language counts
    ("(\n    ko\n)\n", "ko"),
    ('(\n    "fr-FR"\n)\n', "en"),
    ('(\n    "kok-IN"\n)\n', "en"),  # Konkani, not Korean
])
def test_detect_follows_first_mac_language(languages, expected, monkeypatch):
    monkeypatch.setenv("LANG", "ko_KR.UTF-8")
    assert lang.detect(lambda cmd, **kw: CompletedProcess(cmd, 0, languages, "")) == expected


def test_detect_falls_back_to_lang_variable(monkeypatch):
    def missing(*a, **kw):
        raise FileNotFoundError("defaults")

    monkeypatch.setenv("LANG", "ko_KR.UTF-8")
    assert lang.detect(missing) == "ko"
    monkeypatch.delenv("LANG")
    assert lang.detect(missing) == "en"


def test_text_and_plural(monkeypatch):
    monkeypatch.setattr(lang, "current", lambda: "ko")
    assert lang.L("사진", "Photos") == "사진"
    monkeypatch.setattr(lang, "current", lambda: "en")
    assert lang.L("사진", "Photos") == "Photos"
    assert [lang.plural(n, "photo") for n in (0, 1, 1200)] == ["0 photos", "1 photo", "1,200 photos"]
    assert lang.plural(2, "city", "cities") == "2 cities"
