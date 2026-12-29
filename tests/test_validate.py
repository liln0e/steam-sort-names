from steam_sort import registry, validate


def issues(text, library=None):
    return [str(i) for i in validate.check(registry.parse_text(text), library)]


def test_clean_list():
    assert issues("A 01 -> A\nA 02 -> A 2\nA. Spin -> A Spin") == []


def test_years_in_titles_are_not_codes():
    assert issues("Zy Achievements. USA 2020 -> USA 2020\nMetro 2033 -> Metro 2033") == []
    out = issues("A 05-03-1 -> A")
    assert any("not a valid code" in i for i in out)


def test_duplicate_sort_name():
    out = issues("A 01 -> A\nA 01 -> A Remake")
    assert any("repeats" in i for i in out)


def test_prefix_spelling():
    out = issues("Half Life 01 -> Half-Life\nHalf-Life 02 -> Half-Life 2")
    assert any("written differently" in i for i in out)


def test_bare_pillar_with_versions():
    out = issues("A 01 -> A\nA 01-2 -> A Remastered")
    assert any("no suffix" in i for i in out)


def test_demo_needs_numbered_main_game():
    out = issues("A 01-0 -> A Demo\nA 01 -> A")
    assert any("-0 entry" in i for i in out)


def test_saga_split_by_other_game():
    text = "Metro 01 -> Metro 2033\nMetro. Spin -> Metro Spin"
    out = issues(text, ["Metro 2033", "Metro Spin", "Metro Exodus"])
    assert any("split" in i for i in out)


def test_markdown_only_reads_code_blocks():
    md = "Intro a -> b\n```\nA 01 -> A\n```\n"
    assert [m.sort_name for m in registry.parse_text(md)] == ["A 01"]


def test_plan():
    assert validate.plan(["The Forest", "Sons Of The Forest"]).keep_official
    p = validate.plan(["Fallout", "Fallout: New Vegas", "Fallout 4"])
    assert not p.keep_official and p.unreliable


def test_plan_order_decided_by_a_mark():
    assert not validate.plan(["Brand\u2122 2", "Brand Begins"]).keep_official
    assert not validate.plan(["Please, Don\u2019t Touch", "Please, Don't Touch 2"]).keep_official
    assert validate.plan(["Brand\u2122", "Brand\u2122 2"]).keep_official
    assert validate.plan(["Brand", "Brand 2\u2122"]).keep_official


def test_diff():
    reg = registry.parse_text("X 03 -> X Infinite")
    prop = registry.parse_text("X 04 -> X Infinite\nX 03 -> X Other")
    out = [str(i) for i in validate.diff(reg, prop)]
    assert len(out) == 2


def test_name_lists_skip_comments_bullets_and_links():
    text = "# my library\n\n- Fallout 4: https://store.steampowered.com/app/377160\n* The Forest\nPortal 2\n"
    assert registry.names_from_text(text) == ["Fallout 4", "The Forest", "Portal 2"]


def test_sort_command_ignores_comments(tmp_path, capsys):
    from steam_sort.cli import main
    f = tmp_path / "lib.txt"
    f.write_text("# comment\nFallout 4\nThe Forest\nFallout\n", encoding="utf-8")
    assert main(["sort", "--official", str(f)]) == 0
    assert capsys.readouterr().out.split("\n")[:3] == ["Fallout", "Fallout 4", "The Forest"]


def test_pack_next_to_its_games():
    assert issues("A 01 -> A\nA 01-03 -> A Collection\nA 02 -> A 2\nA 03 -> A 3") == []
    out = issues("A 01 -> A\nA 01-03 -> A Collection\nA 01-2 -> A Remastered")
    assert len(out) == 1 and "01-2" in out[0] and "01-03" not in out[0]


BRAND = ["The Brand Online", "The Brand: War"]


def test_brand_without_main_line_only_needs_to_stay_together():
    assert not validate.plan(BRAND, BRAND).keep_official
    p = validate.plan(BRAND, [*BRAND, "Brave", "Bran:d", "Zoo"], main_line=False)
    assert p.keep_official and p.steam_order == BRAND


def test_brand_without_main_line_split_by_another_game():
    p = validate.plan(["Brand A", "Brand C"], ["Brand B"], main_line=False)
    assert p.intruders == ["Brand B"] and not p.keep_official
    p = validate.plan(BRAND, ["Brand; Party"], main_line=False)
    assert p.unreliable and not p.keep_official


def test_plan_no_main_line_option(tmp_path):
    from steam_sort.cli import main
    f = tmp_path / "brand.txt"
    f.write_text("\n".join(BRAND), encoding="utf-8")
    assert main(["plan", str(f)]) == 3
    assert main(["plan", str(f), "--no-main-line"]) == 0
