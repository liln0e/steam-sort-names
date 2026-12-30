"""The repo is also a Claude plugin: its version is what tells users an update exists."""

import json
import re
from pathlib import Path

from steam_sort import __version__, updates
from steam_sort.skill import SKILL_NAME, prompt_text, skill_files

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    return json.loads((ROOT / ".claude-plugin" / name).read_text(encoding="utf-8"))


def test_every_version_number_matches():
    # Claude only updates a plugin when plugin.json changes, and the skill
    # compares its own number with that file: a release must change them all.
    project = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert re.search(r'^version = "(.+)"$', project, re.M).group(1) == __version__
    assert load("plugin.json")["version"] == __version__
    assert updates.skill_version(skill_files()["SKILL.md"].decode("utf-8")) == __version__
    assert updates.skill_version(prompt_text()) == __version__  # other AIs get it too


def test_skill_and_cli_read_the_same_address():
    text = skill_files()["SKILL.md"].decode("utf-8")
    assert updates.LATEST_URL in text and updates.GUIDE_URL in text
    assert updates.LATEST_URL.endswith("/main/.claude-plugin/plugin.json")


def test_marketplace_lists_the_plugin():
    [entry] = load("marketplace.json")["plugins"]
    assert entry["name"] == load("plugin.json")["name"] == SKILL_NAME
    assert "version" not in entry  # one place for the version: plugin.json
    assert (ROOT / entry["source"] / "skills" / SKILL_NAME / "SKILL.md").is_file()
