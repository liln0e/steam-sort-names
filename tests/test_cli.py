import pytest

from steam_sort import validate, wishlist
from steam_sort.cli import main


def test_missing_file_is_a_clean_error(tmp_path, capsys):
    assert main(["check", str(tmp_path / "nope.txt")]) == 1
    err = capsys.readouterr().err
    assert err.startswith("error:") and "Traceback" not in err


def test_bad_code_is_a_clean_error(capsys):
    assert main(["make", "Saga", "5"]) == 1
    assert "not a valid code" in capsys.readouterr().err


def test_group_level_needs_a_group(capsys):
    assert main(["make", "Saga", "--level", "1"]) == 1
    assert "group title" in capsys.readouterr().err


def test_negative_level_is_rejected(capsys):
    with pytest.raises(SystemExit) as e:
        main(["make", "Saga", "--level", "-1", "--group", "X"])
    assert e.value.code == 2


def test_plan_with_no_titles(tmp_path, capsys):
    f = tmp_path / "empty.txt"
    f.write_text("# only a comment\n", encoding="utf-8")
    assert main(["plan", str(f), "--library", str(f)]) == 1
    assert "no titles" in capsys.readouterr().err


def test_plan_of_nothing_keeps_official_names():
    p = validate.plan([], ["Anything"])
    assert p.keep_official and p.steam_order == []


def test_wishlist_fetch_rejects_a_bad_steamid():
    with pytest.raises(ValueError, match="SteamID64"):
        wishlist.fetch("me&key=1")


def test_output_never_crashes_on_a_narrow_code_page(tmp_path):
    import os
    import subprocess
    import sys

    f = tmp_path / "names.txt"
    f.write_text("DARK SOULS™ III\n東方\n", encoding="utf-8")
    env = {**os.environ, "PYTHONIOENCODING": "ascii"}
    r = subprocess.run([sys.executable, "-m", "steam_sort", "sort", str(f)],
                       capture_output=True, text=True, env=env, encoding="ascii", errors="replace")
    assert r.returncode == 0, r.stderr
    assert "SOULS" in r.stdout
