import pytest

from steam_sort import codes
from steam_sort.prefix import normalize_prefix


@pytest.mark.parametrize("title,lang,expected", [
    ("Half-Life", "en", "Half Life"),
    ("F.E.A.R.", "en", "FEAR"),
    ("Fireboy & Watergirl", "en", "Fireboy and Watergirl"),
    ("Hermanos & Co", "es", "Hermanos y Co"),
    ("The Elder Scrolls", "en", "Elder Scrolls"),
    ("Assassin’s Creed®", "en", "Assassin's Creed"),
    ("STEINS;GATE", "en", "STEINS GATE"),
])
def test_prefix(title, lang, expected):
    assert normalize_prefix(title, lang) == expected


@pytest.mark.parametrize("text", ["05", "05-1", "05-0", "05-0a", "05.5", "05.5-2", "01-03", "10-1+2"])
def test_code_roundtrip(text):
    assert str(codes.Code.parse(text)) == text


@pytest.mark.parametrize("text", ["5", "05-03-1", "03-01", "05-1a", "005"])
def test_bad_codes(text):
    with pytest.raises(ValueError):
        codes.Code.parse(text)


def test_parse_groups():
    p = codes.parse("Resident Evil. Revelations 02")
    assert (p.prefix, p.level, p.group, str(p.code)) == ("Resident Evil", 1, "Revelations", "02")
    p = codes.parse("Resident Evil.. Resistance")
    assert (p.level, p.group, p.code) == (2, "Resistance", None)
    p = codes.parse("Life is Strange 01.5-2")
    assert (p.prefix, p.level, str(p.code)) == ("Life is Strange", 0, "01.5-2")


def test_build():
    assert codes.build("Half Life", "01-2") == "Half Life 01-2"
    assert codes.build("Devil May Cry", level=1, group="DmC") == "Devil May Cry. DmC"
