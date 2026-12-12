from steam_sort.order import compare, sort_key, steam_sorted, strip_article


def test_symbol_order():
    names = ["Saga 01", "Saga-X", "Saga.X", "Saga X", "Saga0", "SagaA"]
    assert steam_sorted(names) == ["Saga 01", "Saga X", "Saga-X", "Saga.X", "Saga0", "SagaA"]


def test_case_insensitive_and_trademarks():
    assert sort_key("DARK SOULS™ III") == sort_key("dark souls iii")
    assert sort_key("Marvel’s Spider-Man") == sort_key("Marvel's Spider-Man")


def test_codes_sort_in_intended_order():
    codes = ["X 06", "X 05.5", "X 05-1", "X 05-0", "X 04", "X. Sub 01", "X.. Spin"]
    assert steam_sorted(codes) == ["X 04", "X 05-0", "X 05-1", "X 05.5", "X 06", "X. Sub 01", "X.. Spin"]


def test_reliability():
    assert not compare("Fallout 4", "Fallout: New Vegas").reliable
    assert compare("Metro 2033", "Metro Exodus").reliable
    assert compare("Half-Life", "Half-Life 2").reliable  # prefix of the other


def test_strip_article():
    assert strip_article("The Forest") == "Forest"
    assert strip_article("A Way Out") == "Way Out"
    assert strip_article("Theatre") == "Theatre"
