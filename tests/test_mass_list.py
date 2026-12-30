"""Cases found by running the tool on the list of every game on Steam."""

import pytest

from steam_sort import cli, codes, registry, steam, validate
from steam_sort.order import compare
from steam_sort.prefix import normalize_prefix


def issues(text, library=None):
    return [str(i) for i in validate.check(registry.parse_text(text), library)]


def test_titles_that_look_like_markdown():
    text = "# My games\n#KILLALLZOMBIES\n-KLAUS-\n- Portal\n* Rust\n---\n#\n"
    assert registry.names_from_text(text) == ["#KILLALLZOMBIES", "-KLAUS-", "Portal", "Rust"]
    ids = steam.store_ids("- -KLAUS-: https://store.steampowered.com/app/1")
    assert ids == {"-klaus-": ["1"]}


def test_line_separator_inside_a_title():
    title = "CityDriver - \u2028Alvarez"
    assert registry.names_from_text(f"{title}\r\nPortal\n") == [title, "Portal"]
    assert registry.parse_text(f"X 01 -> {title}")[0].real_name == title
    assert len(steam.store_ids(f"{title}: https://store.steampowered.com/app/1")) == 1


@pytest.mark.parametrize("title, prefix", [
    ("A.I.M.2 Clan Wars", "AIM 2 Clan Wars"),
    ("Worms W.M.D", "Worms WMD"),
    ("E.Z", "EZ"),
    ("S.T.A.L.K.E.R.: Clear Sky", "STALKER Clear Sky"),
    ("O.R.B.I.T.A.L_3", "ORBITAL 3"),
    ("Warhammer 40,000: Gladius", "Warhammer 40000 Gladius"),
    ("1, 2, 3... Bruegel!", "1 2 3 Bruegel"),
    ("Father´s Island", "Father's Island"),
    ("A-Train 8", "A Train 8"),
])
def test_prefix(title, prefix):
    assert normalize_prefix(title) == prefix


def test_prefix_that_starts_with_an_article_is_its_own_saga():
    assert issues("A Train 08 -> A-Train 8\nA Train 09 -> A-Train 9\nTrain 01 -> Train\nTrain 02 -> Train 2") == []


def test_slot_clash_inside_a_sub_series():
    out = issues("S. Bar 01 -> a\nS. Bar 01-1 -> b\nS. Baz 01 -> c")
    assert len(out) == 1 and "S. Bar: 01 has no suffix" in out[0]


def test_same_title_in_two_apps_needs_sort_names():
    for names in (["Saga X", "Saga X"], ["Saga X (app 1)", "Saga X (app 2)"]):
        assert not validate.plan(names).keep_official


def test_app_tag_matches_the_library_title():
    text = "Saga 01-1 -> Saga Moon (app 1)\nSaga 01-2 -> Saga Moon (app 2)\nSaga. Spin -> Saga Spin"
    assert issues(text, ["Saga Moon", "Saga Moon", "Saga Spin"]) == []


def test_unrelated_neighbour_goes_behind_the_saga():
    saga = "Doom 05 -> DOOM Eternal\nDoom. VFR -> DOOM VFR"
    library = ["DOOM Eternal", "DOOM VFR", "Doom Cube"]
    out = issues(saga, library)
    assert len(out) == 1 and "'DoomCube' -> Doom Cube" in out[0]
    assert issues(saga + "\nDoomCube -> Doom Cube", library) == []
    c = compare("Doom. VFR", "DoomCube")
    assert c.order == -1 and c.reliable


def test_title_framed_by_hyphens():
    title = "- Arcane Raise -"
    assert registry.names_from_text(f"- {title}\n{title}\n- Portal") == [title, title, "Portal"]
    assert steam.store_ids(f"- {title}: https://store.steampowered.com/app/7") == {title.casefold(): ["7"]}


def test_invisible_characters_and_odd_spaces_do_not_change_the_match():
    for real, listed in (("Prey", "Prey\u00ad\u00ae"), ("KONON: The Ritual", "KONON: The\u00a0Ritual"),
                         ("Crazy Machines 2: Halloween", "Crazy Machines 2:  Halloween"), ("Portal", "\ufeffPortal\u200b")):
        assert registry.match_key(real) == registry.match_key(listed)
    # How Steam sorts them is unknown, so an order they decide is not reliable.
    assert not compare("Saga\u00a0A", "Saga B").reliable


@pytest.mark.parametrize("title, prefix", [
    ("Medal of Honor(TM) Single Player", "Medal of Honor Single Player"),
    ("Prey\u00ad\u00ae", "Prey"),
    ("(r)evolve", "r evolve"),
    ("การิน ตอนพิธี", "การิน ตอนพิธี"),
])
def test_prefix_marks_and_scripts(title, prefix):
    assert normalize_prefix(title) == prefix


def test_title_without_letters_has_no_prefix(capsys):
    assert cli.main(["prefix", "???"]) == 1
    assert cli.main(["make", "???", "01"]) == 1
    assert "choose one by hand" in capsys.readouterr().err


def test_three_digit_number_in_a_saga():
    out = issues("X 99 -> a\nX 100 -> b\nRoom 404 -> c")
    assert len(out) == 1 and "'X 100' has a three-digit number" in out[0]
    assert issues("X 14.3 -> a\nX 14 -> b") == []


def test_main_line_with_a_dot_goes_behind_many_neighbours():
    library = ["Room", "Room 2", "Room VR", "Room 404", "Room Escape", "Room Service", "Roommates"]
    names = "Room 01 -> Room\nRoom 02 -> Room 2\nRoom. VR -> Room VR"
    out = issues(names, [*library, "Room of Dread"])
    assert len(out) == 1 and "'Room. 01'" in out[0]
    dotted = "Room. 01 -> Room\nRoom. 02 -> Room 2\nRoom.. VR -> Room VR"
    assert issues(dotted, [*library, "Room of Dread"]) == []
    p = codes.parse("Room. 01-1")
    assert (p.prefix, p.level, p.group, str(p.code)) == ("Room", 1, None, "01-1")
    assert "Room.: 01 has no suffix" in issues("Room. 01 -> a\nRoom. 01-1 -> b")[0]


def test_last_digit_that_belongs_to_the_title():
    for name in ("Zx Adult. Furry Futanari 3 in 1", "Zx Adult. Dog Days of Summer v5 1"):
        assert issues(f"{name} -> a") == []
    out = issues("Zx Adult. Furry Futanari 3 -> a")
    assert len(out) == 1 and "one-digit number" in out[0]


def test_themed_categories_take_sub_series_and_spin_offs():
    text = ("Zx Adult. Pop Quiz 01 -> Pop Quiz\nZx Adult. Pop Quiz 02 -> Pop Quiz 2\n"
            "Zx Adult. Pop Quiz. Cam Studio -> Cam Studio\n"
            "Zy Achievements. Blok 01-0 -> Blok Demo\nZy Achievements. Blok 01-1 -> Blok\n"
            "Zy Achievements. Blok 02 -> Blok 2\nZy Achievements. Blok. Memory 01 -> Blok Memory\n"
            "Zy Achievements. Blok. Memory 02 -> Blok Memory 2\nZy Achievements. Blok.. Halloween -> Blok Halloween\n"
            "Zz Software. Map Table 01-0 -> Map Table Demo\nZz Software. Map Table 01-1 -> Map Table")
    assert issues(text) == []


def test_tools_and_soundtracks_close_their_saga():
    text = ("Index 01 -> Index\nIndex 02 -> Index 2\nIndex. Cards -> Index Cards\n"
            "Index.. 2 Dedicated Server -> Index 2 Dedicated Server\n"
            "Index.. 2 Soundtrack -> Index 2 Soundtrack\nIndex.. Editor -> Index Editor")
    assert issues(text) == []
    # official names that already work: the soundtrack always falls behind its game, sequel or not
    for before in ("Hollow Tale", "Hollow Tale 2"):
        assert compare(before, "Hollow Tale Soundtrack").order < 0
