import io
import json

import pytest

from steam_sort import __version__, skill, updates
from steam_sort.cli import main


def answer(monkeypatch, body):
    monkeypatch.setattr(updates.urllib.request, "urlopen",
                        lambda req, timeout: io.BytesIO(body.encode("utf-8")))


@pytest.fixture
def home(tmp_path, monkeypatch):
    monkeypatch.setattr(skill.Path, "home", lambda: tmp_path)
    return tmp_path


def test_versions_compare_as_numbers():
    assert updates.parse("0.10.0") > updates.parse("0.9.1")
    for bad in ("", "latest", "1.0.0; rm", "1"):
        with pytest.raises(ValueError):
            updates.parse(bad)


def test_up_to_date(home, monkeypatch, capsys):
    skill.install("claude", home=home)
    answer(monkeypatch, json.dumps({"version": __version__}))
    assert main(["update-check"]) == 0
    assert "UPDATE" not in capsys.readouterr().out


def test_update_available_changes_nothing(home, monkeypatch, capsys):
    [dest] = skill.install("claude", home=home)
    before = (dest / "SKILL.md").read_bytes()
    answer(monkeypatch, '{"version": "99.0.0"}')
    assert main(["update-check"]) == 2
    out = capsys.readouterr().out
    assert "99.0.0" in out and out.count("UPDATE") == 2 and updates.GUIDE_URL in out
    assert (dest / "SKILL.md").read_bytes() == before


def test_old_skill_without_a_number(home, monkeypatch, capsys):
    [dest] = skill.install("codex", home=home)
    (dest / "SKILL.md").write_text("# Steam sort names\n", encoding="utf-8")
    answer(monkeypatch, json.dumps({"version": __version__}))
    assert main(["update-check"]) == 2
    assert "older" in capsys.readouterr().out


@pytest.mark.parametrize("body", ["not json", "[]", "{}", '{"version": "soon"}'])
def test_a_strange_answer_is_one_clear_line(home, monkeypatch, capsys, body):
    answer(monkeypatch, body)
    assert main(["update-check"]) == 1
    assert "could not check" in capsys.readouterr().err


def test_no_internet(home, monkeypatch, capsys):
    def fail(req, timeout):
        raise OSError("no network")
    monkeypatch.setattr(updates.urllib.request, "urlopen", fail)
    assert main(["update-check"]) == 1
    assert "could not check" in capsys.readouterr().err
