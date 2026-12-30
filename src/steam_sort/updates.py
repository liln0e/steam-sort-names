"""Is there a newer version? Only looks and tells: it never installs anything.

The published version is the ``version`` of the Claude plugin manifest on the
main branch, the same file the skill asks the AI to read (see SKILL.md).
"""

from __future__ import annotations

import json
import re
import urllib.request
from pathlib import Path

from . import skill

LATEST_URL = "https://raw.githubusercontent.com/liln0e/steam-sort-names/main/.claude-plugin/plugin.json"
GUIDE_URL = "https://github.com/liln0e/steam-sort-names/blob/main/docs/install.md#keeping-it-up-to-date"

_NUMBER = re.compile(r"\d+(?:\.\d+){1,3}")
_IN_SKILL = re.compile(r"This is version (\d+(?:\.\d+)+) of the skill")


def parse(version: str) -> tuple[int, ...]:
    if not _NUMBER.fullmatch(version):
        raise ValueError(f"not a version number: {version!r}")
    return tuple(int(n) for n in version.split("."))


def fetch_latest(timeout: int = 10) -> str:
    """Latest published version. A plain download: nothing about the user is sent."""
    req = urllib.request.Request(LATEST_URL, headers={"User-Agent": "steam-sort"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.load(r)
    version = str(data.get("version", "")) if isinstance(data, dict) else ""
    parse(version)
    return version


def skill_version(text: str) -> str | None:
    """Version written in a SKILL.md; None in copies from before 0.8.0, which had none."""
    m = _IN_SKILL.search(text)
    return m.group(1) if m else None


def installed_skills(home: Path | None = None) -> list[tuple[Path, str | None]]:
    """Skill folders in the user's folder, each with its version."""
    out = []
    for dest in skill.destinations("all", home=home):
        f = dest / "SKILL.md"
        if f.is_file():
            out.append((dest, skill_version(f.read_text(encoding="utf-8", errors="replace"))))
    return out
