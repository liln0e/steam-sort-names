"""Read ``sort name -> real name`` mapping files.

Accepted input: plain text or Markdown. If the text has fenced code blocks,
only lines inside them are read (prose can explain the decisions); otherwise
every line containing `` -> `` is a mapping.
Real names are matched ignoring ™ ® © and typographic apostrophes, and
case-insensitively.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .order import clean

ARROW = " -> "


@dataclass(frozen=True)
class Mapping:
    sort_name: str
    real_name: str
    line: int


def match_key(real_name: str) -> str:
    return clean(real_name).casefold()


def parse_text(text: str) -> list[Mapping]:
    out = []
    fenced = any(row.lstrip().startswith("```") for row in text.splitlines())
    inside = False
    for i, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            inside = not inside
            continue
        if (fenced and not inside) or ARROW not in line:
            continue
        line = line.strip().lstrip("-* ").strip()
        sort_name, real = line.split(ARROW, 1)
        if sort_name.strip() and real.strip():
            out.append(Mapping(sort_name.strip(), real.strip(), i))
    return out


def load(path: str | Path) -> list[Mapping]:
    return parse_text(Path(path).read_text(encoding="utf-8"))


def load_names(path: str | Path) -> list[str]:
    """Plain list of titles, one per line (Markdown bullets and links allowed)."""
    return names_from_text(Path(path).read_text(encoding="utf-8"))


def names_from_text(text: str) -> list[str]:
    """Titles from text: skips blank lines, ``#`` comments/headings and fences,
    removes ``-``/``*`` bullets and a trailing ``: https://...`` store link."""
    names = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("```"):
            continue
        line = line.lstrip("-* ").strip()
        # "Title: https://store.steampowered.com/app/123" -> "Title"
        if ": http" in line:
            line = line.rsplit(": http", 1)[0]
        names.append(line.strip())
    return names
